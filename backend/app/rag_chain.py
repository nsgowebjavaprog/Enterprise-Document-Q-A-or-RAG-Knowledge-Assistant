import time

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from app.vector_store import get_vector_store
from app.config import settings
from app.mlflow_tracking import log_query_run

PROMPT_TEMPLATE = """You are an internal knowledge assistant. Answer the question ONLY using
the context below. If the answer is not contained in the context, say
"I don't have enough information in the documents to answer that."
Be concise and cite the source filename in brackets like [source.pdf] after facts you use.

Context:
{context}

Question: {question}

Answer:"""


def format_docs(docs) -> str:
    return "\n\n".join(
        f"[{d.metadata.get('source', 'unknown')}] {d.page_content}" for d in docs
    )


def answer_question(question: str) -> dict:
    start = time.time()

    vector_store = get_vector_store()
    retriever = vector_store.as_retriever(search_kwargs={"k": settings.TOP_K})
    docs = retriever.invoke(question)

    if not docs:
        latency_ms = (time.time() - start) * 1000
        return {
            "answer": "I don't have any documents to search yet. Please upload some first.",
            "sources": [],
            "latency_ms": latency_ms,
        }

    llm = ChatOpenAI(model=settings.LLM_MODEL, api_key=settings.OPENAI_API_KEY, temperature=0)
    prompt = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)

    chain = (
        {"context": lambda x: format_docs(docs), "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    answer = chain.invoke(question)
    latency_ms = (time.time() - start) * 1000

    sources = [
        {
            "content": d.page_content[:300],
            "source": d.metadata.get("source", "unknown"),
            "page": d.metadata.get("page"),
        }
        for d in docs
    ]

    log_query_run(question, answer, len(docs), latency_ms, settings.TOP_K)

    return {"answer": answer, "sources": sources, "latency_ms": latency_ms}
