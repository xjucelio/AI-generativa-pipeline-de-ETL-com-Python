from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol
from urllib import error, request

from etl_generative.models import Account, Card, Customer, NewsItem


class CustomerProvider(Protocol):
    def get_customer(self, customer_id: int) -> Customer: ...


class MessageGenerator(Protocol):
    def generate_message(self, customer: Customer) -> str: ...


class Loader(Protocol):
    def publish(self, customer: Customer) -> None: ...


class MockCustomerAPIClient:
    def __init__(self, fixtures_path: Path) -> None:
        raw = json.loads(fixtures_path.read_text(encoding="utf-8"))
        self._customers = {item["id"]: item for item in raw["customers"]}

    def get_customer(self, customer_id: int) -> Customer:
        try:
            payload = self._customers[customer_id]
        except KeyError as exc:
            raise ValueError(f"Cliente {customer_id} não encontrado na massa mock.") from exc
        return _parse_customer(payload)


class SantanderDevWeekAPIClient:
    def __init__(self, base_url: str, timeout: int) -> None:
        self.base_url = base_url
        self.timeout = timeout

    def get_customer(self, customer_id: int) -> Customer:
        endpoint = f"{self.base_url}/users/{customer_id}"
        with request.urlopen(endpoint, timeout=self.timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return _parse_customer(payload)


class OpenAIMessageGenerator:
    def __init__(self, api_key: str, model: str) -> None:
        from openai import OpenAI

        self.client = OpenAI(api_key=api_key)
        self.model = model

    def generate_message(self, customer: Customer) -> str:
        prompt = (
            "Você é um especialista em CRM bancário. Gere uma mensagem curta, "
            "personalizada, em português do Brasil, com no máximo 200 caracteres. "
            "A mensagem deve ser útil, cordial e mencionar oportunidades coerentes "
            "com o perfil do cliente.\n\n"
            f"Cliente: {customer.name}\n"
            f"Saldo: {customer.account.balance:.2f}\n"
            f"Limite da conta: {customer.account.limit:.2f}\n"
            f"Limite do cartão: {customer.card.limit:.2f}\n"
        )

        response = self.client.responses.create(
            model=self.model,
            input=prompt,
        )
        return response.output_text.strip()


class MockMessageGenerator:
    def generate_message(self, customer: Customer) -> str:
        balance = customer.account.balance
        if balance >= 10000:
            return (
                f"{customer.name}, seu bom saldo abre espaço para investimentos e "
                "benefícios exclusivos. Vamos evoluir sua estratégia financeira?"
            )
        if balance >= 1000:
            return (
                f"{customer.name}, você já tem uma boa reserva. Que tal organizar "
                "metas e aproveitar soluções para fazer seu dinheiro render mais?"
            )
        return (
            f"{customer.name}, acompanhe seu fluxo financeiro e conte com soluções "
            "digitais para ganhar controle e construir sua próxima reserva."
        )


class ApiNewsLoader:
    def __init__(self, base_url: str, timeout: int) -> None:
        self.base_url = base_url
        self.timeout = timeout

    def publish(self, customer: Customer) -> None:
        endpoint = f"{self.base_url}/users/{customer.id}/news"
        payload = json.dumps(customer.news[-1].__dict__).encode("utf-8")
        req = request.Request(
            endpoint,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=self.timeout):
                return
        except error.HTTPError as exc:
            raise RuntimeError(
                f"Falha ao enviar notícia do cliente {customer.id}: HTTP {exc.code}"
            ) from exc


class NoOpLoader:
    def publish(self, customer: Customer) -> None:
        return


def _parse_customer(payload: dict) -> Customer:
    return Customer(
        id=payload["id"],
        name=payload["name"],
        account=Account(
            number=payload["account"]["number"],
            agency=payload["account"]["agency"],
            balance=float(payload["account"]["balance"]),
            limit=float(payload["account"]["limit"]),
        ),
        card=Card(
            number=payload["card"]["number"],
            limit=float(payload["card"]["limit"]),
        ),
        features=[
            NewsItem(icon=item["icon"], description=item["description"])
            for item in payload.get("features", [])
        ],
        news=[
            NewsItem(icon=item["icon"], description=item["description"])
            for item in payload.get("news", [])
        ],
    )
