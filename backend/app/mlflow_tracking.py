import mlflow

from app.config import settings

mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)
mlflow.set_experiment("rag-doc-qa")


def log_query_run(question: str, answer: str, num_sources: int, latency_ms: float, top_k: int):
    with mlflow.start_run(run_name="query"):
        mlflow.log_param("question", question[:250])
        mlflow.log_param("top_k", top_k)
        mlflow.log_metric("latency_ms", latency_ms)
        mlflow.log_metric("num_sources_retrieved", num_sources)
        mlflow.log_metric("answer_length_chars", len(answer))


def log_ingestion_run(filename: str, num_chunks: int, chunk_size: int, chunk_overlap: int):
    with mlflow.start_run(run_name="ingestion"):
        mlflow.log_param("filename", filename)
        mlflow.log_param("chunk_size", chunk_size)
        mlflow.log_param("chunk_overlap", chunk_overlap)
        mlflow.log_metric("num_chunks", num_chunks)
