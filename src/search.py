import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector

load_dotenv()

DEFAULT_EMBEDDING_MODEL = "models/embedding-001"
DEFAULT_LLM_MODEL = "gemini-2.5-flash-lite"
DEFAULT_COLLECTION_NAME = "pdf_documents"
NO_INFO_RESPONSE = "Não tenho informações necessárias para responder sua pergunta."

PROMPT_TEMPLATE = """
CONTEXTO:
{contexto}

REGRAS:
- Responda somente com base no CONTEXTO.
- Se a informação não estiver explicitamente no CONTEXTO, responda:
  "Não tenho informações necessárias para responder sua pergunta."
- Nunca invente ou use conhecimento externo.
- Nunca produza opiniões ou interpretações além do que está escrito.

EXEMPLOS DE PERGUNTAS FORA DO CONTEXTO:
Pergunta: "Qual é a capital da França?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Quantos clientes temos em 2024?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

Pergunta: "Você acha isso bom ou ruim?"
Resposta: "Não tenho informações necessárias para responder sua pergunta."

PERGUNTA DO USUÁRIO:
{pergunta}

RESPONDA A "PERGUNTA DO USUÁRIO"
"""


def get_required_env(name):
    value = os.getenv(name)
    if not value or not value.strip():
        raise ValueError(f"Variavel de ambiente obrigatoria ausente: {name}")
    return value.strip()


def get_optional_env(name, default):
    value = os.getenv(name)
    if not value or not value.strip():
        return default
    return value.strip()


def build_vector_store():
    google_api_key = get_required_env("GOOGLE_API_KEY")
    database_url = get_required_env("DATABASE_URL")
    embedding_model = get_optional_env("GOOGLE_EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL)
    collection_name = get_optional_env(
        "PG_VECTOR_COLLECTION_NAME", DEFAULT_COLLECTION_NAME
    )

    os.environ["GOOGLE_API_KEY"] = google_api_key

    embeddings = GoogleGenerativeAIEmbeddings(model=embedding_model)
    return PGVector(
        embeddings=embeddings,
        connection=database_url,
        collection_name=collection_name,
        use_jsonb=True,
    )


def format_context(results):
    chunks = []
    for index, (document, _score) in enumerate(results, start=1):
        content = document.page_content.strip()
        if not content:
            continue
        chunks.append(f"TRECHO {index}:\n{content}")
    return "\n\n---\n\n".join(chunks)


def get_response_content(response):
    content = response.content
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        texts = []
        for item in content:
            if isinstance(item, str):
                texts.append(item)
            elif isinstance(item, dict) and "text" in item:
                texts.append(item["text"])
        return "\n".join(texts).strip()
    return str(content).strip()


def search_prompt(question):
    if not question or not question.strip():
        return NO_INFO_RESPONSE

    vector_store = build_vector_store()
    results = vector_store.similarity_search_with_score(question, k=10)

    if not results:
        return NO_INFO_RESPONSE

    context = format_context(results)
    if not context:
        return NO_INFO_RESPONSE

    llm_model = get_optional_env("GOOGLE_LLM_MODEL", DEFAULT_LLM_MODEL)
    llm = ChatGoogleGenerativeAI(model=llm_model, temperature=0)
    prompt = PROMPT_TEMPLATE.format(contexto=context, pergunta=question)
    response = llm.invoke(prompt)
    answer = get_response_content(response)

    if not answer:
        return NO_INFO_RESPONSE
    return answer
