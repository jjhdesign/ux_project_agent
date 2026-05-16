import os
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

CHROMA_PATH = os.path.join(os.path.dirname(__file__), "../../data/chromadb")

CATEGORIES = {
    "competition": "공모전 요강",
    "job": "채용공고",
    "guidelines": "방법론 가이드",
    "personal": "개인 프로젝트",
    "project_docs": "내 프로젝트 자료",
}


def _embeddings():
    return OpenAIEmbeddings(model="text-embedding-3-small")


def get_vectorstore() -> Chroma:
    return Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=_embeddings(),
        collection_name="ux_reference_docs",
    )


def _build_where(categories: list[str]) -> dict | None:
    if not categories:
        return None
    if len(categories) == 1:
        return {"category": {"$eq": categories[0]}}
    return {"$or": [{"category": {"$eq": c}} for c in categories]}


def search_reference_docs(
    query: str,
    k: int = 3,
    category: str | None = None,
    categories: list[str] | None = None,
) -> str:
    vs = get_vectorstore()

    # build category list — always append "guidelines" unless searching all
    if categories is not None:
        cats = list(dict.fromkeys(categories + ["guidelines"]))
    elif category is not None:
        cats = list(dict.fromkeys([category, "guidelines"]))
    else:
        cats = []

    where = _build_where(cats)
    try:
        results = vs.similarity_search(query, k=k, filter=where)
    except Exception:
        results = vs.similarity_search(query, k=k)

    if not results:
        label = " + ".join(CATEGORIES.get(c, c) for c in cats) if cats else "전체"
        return f"참조 문서 없음 ({label}) — 일반 UX 업계 기준 적용"

    parts = [
        f"[출처: {doc.metadata.get('source', '알 수 없음')} "
        f"| 카테고리: {CATEGORIES.get(doc.metadata.get('category', ''), '미분류')}]\n"
        f"{doc.page_content}"
        for doc in results
    ]
    return "\n\n---\n\n".join(parts)


def add_documents(
    texts: list[str],
    metadatas: list[dict] | None = None,
) -> int:
    vs = get_vectorstore()
    docs = [
        Document(page_content=t, metadata=m or {})
        for t, m in zip(texts, metadatas or [{}] * len(texts))
    ]
    vs.add_documents(docs)
    return len(docs)


def collection_count() -> int:
    vs = get_vectorstore()
    return vs._collection.count()
