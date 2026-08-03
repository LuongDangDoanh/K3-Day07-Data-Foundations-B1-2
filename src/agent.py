from typing import Callable

from .store import EmbeddingStore


class KnowledgeBaseAgent:
    """
    An agent that answers questions using a vector knowledge base.

    Retrieval-augmented generation (RAG) pattern:
        1. Retrieve top-k relevant chunks from the store.
        2. Build a prompt with the chunks as context.
        3. Call the LLM to generate an answer.
    """

    def __init__(self, store: EmbeddingStore, llm_fn: Callable[[str], str]) -> None:
        self._store = store
        self._llm_fn = llm_fn

    def answer(self, question: str, top_k: int = 3) -> str:
        retrieved = self._store.search(question, top_k=top_k)
        if not retrieved:
            return "I could not find relevant context in the knowledge base."

        context_blocks = []
        for index, result in enumerate(retrieved, start=1):
            content = result.get("content", "").strip()
            metadata = result.get("metadata", {})
            source = metadata.get("source") or metadata.get("doc_id") or "unknown"
            context_blocks.append(f"[{index}] Source: {source}\n{content}")

        prompt = (
            "You are a helpful assistant answering a question using the provided context.\n"
            f"Question: {question}\n\n"
            "Relevant context:\n"
            + "\n\n".join(context_blocks)
            + "\n\nAnswer concisely and base your response on the context above."
        )
        return self._llm_fn(prompt)
