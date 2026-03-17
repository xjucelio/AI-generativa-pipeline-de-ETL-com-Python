# Explorando IA Generativa em um Pipeline de ETL com Python (Criado com aux de AI)

Projeto completo em Python que reproduz a proposta do laboratório da DIO: extrair IDs de clientes, consultar dados detalhados, enriquecer os registros com IA generativa e carregar o resultado final em arquivos locais ou de volta para uma API.

## Objetivo

Demonstrar um pipeline ETL simples e didático com foco em:

- **Extract**: leitura de IDs em CSV e coleta de perfis de clientes.
- **Transform**: geração de mensagens personalizadas com IA generativa.
- **Load**: persistência em arquivos estruturados e opção de envio para API.

O projeto foi preparado para funcionar em dois modos:

- **Mock/local**: roda sem dependências externas de rede.
- **Integração real**: usa a API do Santander Dev Week e a API da OpenAI.

## Arquitetura

```text
data/raw/clientes_ids.csv
        |
        v
[Extract] -> busca clientes por ID
        |
        v
[Transform] -> gera mensagem personalizada com IA
        |
        v
[Load] -> grava JSON/JSONL e opcionalmente publica notícia na API
```

## Estrutura do projeto

```text
.
|-- .env.example
|-- README.md
|-- pyproject.toml
|-- data
|   |-- mock
|   |   `-- customers.json
|   `-- raw
|       `-- clientes_ids.csv
|-- src
|   `-- etl_generative
|       |-- __init__.py
|       |-- clients.py
|       |-- config.py
|       |-- io_utils.py
|       |-- main.py
|       |-- models.py
|       `-- pipeline.py
`-- tests
    `-- test_pipeline.py
```

## Tecnologias

- Python 3.11+
- OpenAI Python SDK
- `urllib` e biblioteca padrão para integração HTTP
- `pytest` para teste automatizado

## Como o pipeline funciona

### 1. Extract

O arquivo [`data/raw/clientes_ids.csv`](/workspace/data/raw/clientes_ids.csv) contém os IDs dos clientes que serão processados.  
No modo real, cada ID é consultado na API configurada em `SDW_API_BASE_URL`.  
No modo mock, os dados vêm de [`data/mock/customers.json`](/workspace/data/mock/customers.json).

### 2. Transform

A etapa de transformação recebe o perfil do cliente e produz uma mensagem curta e personalizada.

Regras principais:

- texto em português do Brasil;
- mensagem objetiva;
- foco em relacionamento e oportunidade de negócio;
- coerência com saldo e limites do cliente.

No modo mock, isso é simulado por regras simples para permitir execução offline.  
No modo real, a classe `OpenAIMessageGenerator` usa o modelo configurado em `OPENAI_MODEL`.

### 3. Load

Ao fim do processamento, o projeto gera:

- `data/processed/enriched_customers.json`
- `data/processed/enriched_customers.jsonl`
- `data/processed/run_summary.json`

Se `LOAD_TO_API=true`, o pipeline também tenta publicar a mensagem gerada na API externa na etapa de carga.

## Configuração do ambiente

### 1. Criar ambiente virtual

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Instalar dependências

```powershell
pip install -e .[dev]
```

### 3. Configurar variáveis

Copie o `.env.example` para `.env` se quiser manter os valores organizados manualmente.

Variáveis disponíveis:

| Variável | Descrição | Exemplo |
|---|---|---|
| `OPENAI_API_KEY` | Chave da OpenAI para modo real | `sk-...` |
| `OPENAI_MODEL` | Modelo usado na geração de texto | `gpt-4o-mini` |
| `SDW_API_BASE_URL` | URL base da API de clientes | `https://sdw-2023-prd.up.railway.app` |
| `SDW_API_TIMEOUT` | Timeout HTTP em segundos | `30` |
| `MOCK_MODE` | Liga massa local e desliga dependência externa | `true` |
| `INPUT_CSV` | Caminho do CSV com IDs | `data/raw/clientes_ids.csv` |
| `OUTPUT_DIR` | Diretório dos artefatos do pipeline | `data/processed` |
| `LOAD_TO_API` | Envia a notícia gerada para API | `false` |

## Execução

### Execução local/offline

```powershell
python main.py --mock
```

### Execução pelo modo padrão do ambiente

```powershell
python main.py
```

### Execução com carga na API

```powershell
python main.py --load
```

## Exemplo de saída

```json
{
  "processed_customers": 3,
  "customer_ids": [1, 2, 3],
  "mock_mode": true,
  "output_files": [
    "data/processed/enriched_customers.json",
    "data/processed/enriched_customers.jsonl"
  ]
}
```

## Testes

```powershell
python -m unittest discover -s tests -v
```

O teste atual valida o fluxo principal em modo mock, garantindo que:

- os 3 clientes do CSV sejam processados;
- os arquivos de saída sejam criados;
- o resumo da execução seja persistido.

## Decisões de implementação

- O projeto usa **modo mock por padrão** para permitir execução mesmo sem internet.
- A separação entre `clients.py`, `pipeline.py` e `config.py` facilita evolução futura.
- A etapa de transformação foi desacoplada do restante para permitir troca de modelo ou provedor.
- O output em **JSON** e **JSONL** facilita integração posterior com analytics, lakehouse ou banco documental.

## Possíveis evoluções

- adicionar leitura automática de `.env` com `python-dotenv`;
- persistir os resultados em banco relacional;
- incluir logging estruturado;
- criar métricas de observabilidade;
- executar o pipeline por agendamento;
- trocar prompt fixo por templates versionados.

## Mapeamento para o laboratório da DIO

Este repositório implementa a mesma linha conceitual do desafio:

1. ler uma planilha simples com IDs;
2. consultar dados detalhados por API;
3. enriquecer os registros com IA generativa;
4. devolver a informação transformada ao sistema.

Com isso, o projeto serve tanto como entrega prática quanto como base para expansão profissional.
