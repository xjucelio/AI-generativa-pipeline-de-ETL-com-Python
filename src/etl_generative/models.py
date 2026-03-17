from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(slots=True)
class Account:
    number: str
    agency: str
    balance: float
    limit: float


@dataclass(slots=True)
class Card:
    number: str
    limit: float


@dataclass(slots=True)
class NewsItem:
    icon: str
    description: str


@dataclass(slots=True)
class Customer:
    id: int
    name: str
    account: Account
    card: Card
    features: list[NewsItem] = field(default_factory=list)
    news: list[NewsItem] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)
