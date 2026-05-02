import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EMBEDDING_MODEL = "models/embedding-001"
DEFAULT_COLLECTION_NAME = "pdf_documents"


def get_required_env(name):
    value = os.getenv(name)
    if not value or not value.strip():
        raise ValueError(f"Variavel de ambiente obrigatoria ausente: {name}")
    return value.strip()


def resolve_pdf_path(pdf_path):
    path = Path(pdf_path).expanduser()
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path.resolve()


def ingest_pdf():
    google_api_key = get_required_env("GOOGLE_API_KEY")
    database_url = get_required_env("DATABASE_URL")
    pdf_path = resolve_pdf_path(get_required_env("PDF_PATH"))
    embedding_model = os.getenv("GOOGLE_EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL).strip()
    collection_name = os.getenv(
        "PG_VECTOR_COLLECTION_NAME", DEFAULT_COLLECTION_NAME
    ).strip()

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF nao encontrado: {pdf_path}")

    os.environ["GOOGLE_API_KEY"] = google_api_key

    loader = PyPDFLoader(str(pdf_path))
    pages = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_documents(pages)

    if not chunks:
        raise ValueError("Nenhum chunk foi gerado a partir do PDF.")

    embeddings = GoogleGenerativeAIEmbeddings(model=embedding_model)
    PGVector.from_documents(
        documents=chunks,
        embedding=embeddings,
        connection=database_url,
        collection_name=collection_name,
        pre_delete_collection=True,
        use_jsonb=True,
    )

    return len(pages), len(chunks)


if __name__ == "__main__":
    try:
        page_count, chunk_count = ingest_pdf()
    except Exception as exc:
        print(f"Erro na ingestao: {exc}")
        raise SystemExit(1)

    print(
        "Ingestao concluida: "
        f"{page_count} pagina(s) processada(s) em {chunk_count} chunk(s)."
    )
