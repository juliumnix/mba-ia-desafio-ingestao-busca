# Desafio MBA Engenharia de Software com IA - Full Cycle

Software de ingestão e busca semântica em PDF usando Python, LangChain,
OpenAI, PostgreSQL e pgVector.

## Requisitos

- Python 3.10 ou superior
- Docker e Docker Compose
- Uma API key da OpenAI configurada em `OPENAI_API_KEY`

## Configuração

Crie e ative o ambiente virtual:

```bash
python -m venv venv
```

No Windows:

```powershell
.\venv\Scripts\activate
```

No Linux/macOS:

```bash
source venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Crie o arquivo `.env` a partir do template:

```bash
cp .env.example .env
```

No Windows PowerShell, se preferir:

```powershell
Copy-Item .env.example .env
```

Preencha `OPENAI_API_KEY` no `.env`. Os demais valores já estão prontos para o
`docker-compose.yml` deste projeto:

```env
OPENAI_API_KEY=sua-chave-aqui
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
OPENAI_LLM_MODEL=gpt-5-nano
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/rag
PG_VECTOR_COLLECTION_NAME=pdf_documents
PDF_PATH=document.pdf
```

## Execução

Suba o banco de dados:

```bash
docker compose up -d
```

Execute a ingestão do PDF:

```bash
python src/ingest.py
```

Rode o chat no terminal:

```bash
python src/chat.py
```

Exemplo:

```text
Faça sua pergunta:

PERGUNTA: Qual o faturamento da Empresa SuperTechIABrazil?
RESPOSTA: O faturamento foi de 10 milhões de reais.
```

Para sair do chat, pressione Enter em uma pergunta vazia ou digite `sair`,
`exit` ou `quit`.
