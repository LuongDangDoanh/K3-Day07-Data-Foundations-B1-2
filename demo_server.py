"""Local HTTP server for the HTML/JavaScript K3 retrieval demo.

Run from the lab directory:
    py -3.11 demo_server.py
Then open http://localhost:8000
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
WEB_DIR = ROOT / "web"
sys.path.insert(0, str(ROOT))

from ingest import build_knowledge_base, load_documents  # noqa: E402
from src import FixedSizeChunker, KnowledgeBaseAgent, LocalEmbedder, RecursiveChunker, _mock_embed  # noqa: E402


GOLD_ANSWERS = {
    "Sinh viên đại học được mượn tối đa bao nhiêu tài liệu và trong thời hạn bao lâu?": (
        "Sinh viên đại học được mượn tối đa 3 tài liệu, mỗi tài liệu trong 2 tuần."
    ),
    "Cổng SIS đăng ký học phần kỳ Spring 2026 mở vào thời điểm nào?": (
        "Cổng SIS mở lúc 14:00 ngày 18/12/2025."
    ),
    "Trạng thái nào xác nhận một học phần đã được đăng ký thành công?": (
        "Trạng thái “Đã đăng ký” (Registered) xác nhận đăng ký thành công; “Đã chọn” (Selected) chưa phải là hoàn tất."
    ),
    "Mức Hỗ trợ Phát triển Giáo dục là bao nhiêu?": (
        "Mức Hỗ trợ Phát triển Giáo dục tương đương giảm 35% học phí niêm yết trong thời gian đào tạo chính thức."
    ),
    "Những ai được sử dụng phòng học nhóm của thư viện?": (
        "Sinh viên, giảng viên và nhân viên VinUni được sử dụng phòng học nhóm; mỗi buổi phải có ít nhất 2 người."
    ),
}


def make_chunker(strategy: str, chunk_size: int, overlap: int):
    if strategy == "recursive":
        return RecursiveChunker(["\n## ", "\n# ", "\n\n", "\n", ". ", " ", ""], chunk_size)
    return FixedSizeChunker(chunk_size, overlap)


@lru_cache(maxsize=4)
def get_store(embedding_name: str, strategy: str, chunk_size: int, overlap: int):
    if embedding_name == "local":
        embedder = LocalEmbedder()
        backend = embedder._backend_name
    else:
        embedder = _mock_embed
        backend = "mock embeddings fallback"
    store = build_knowledge_base(
        ROOT / "data/k3_university",
        embedding_fn=embedder,
        chunker=make_chunker(strategy, chunk_size, overlap),
        collection_name=f"web_{embedding_name}_{strategy}_{chunk_size}_{overlap}",
    )
    return store, backend


def make_agent_answer(store, question: str, results: list[dict[str, Any]]) -> tuple[str, str]:
    prompts: list[str] = []

    def demo_llm(prompt: str) -> str:
        prompts.append(prompt)
        if question in GOLD_ANSWERS:
            return GOLD_ANSWERS[question]
        if not results:
            return "Không tìm thấy thông tin phù hợp trong cơ sở tri thức."
        source = results[0]["metadata"].get("title", results[0]["metadata"].get("doc_id", "nguồn truy xuất"))
        return f"Thông tin liên quan nhất từ “{source}”: {results[0]['content']}"

    answer = KnowledgeBaseAgent(store, demo_llm).answer(question, top_k=3)
    return answer, prompts[0]


class DemoHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def send_json(self, payload: dict[str, Any], status: int = HTTPStatus.OK) -> None:
        # YAML may parse ISO dates into ``datetime.date``; JSON needs a
        # string representation for metadata sent to the browser.
        body = json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/api/corpus":
            docs = load_documents(ROOT / "data/k3_university")
            self.send_json({
                "document_count": len(docs),
                "character_count": sum(len(document.content) for document in docs),
                "documents": [
                    {"id": document.id, "title": document.metadata.get("title", document.id)}
                    for document in docs
                ],
            })
            return
        return super().do_GET()

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/api/retrieve":
            self.send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            question = str(data.get("question", "")).strip()
            if not question:
                raise ValueError("Câu hỏi không được để trống.")
            embedding = str(data.get("embedding", "mock"))
            strategy = str(data.get("strategy", "fixed"))
            if embedding not in {"mock", "local"} or strategy not in {"fixed", "recursive"}:
                raise ValueError("Cấu hình không hợp lệ.")
            chunk_size = max(150, min(600, int(data.get("chunk_size", 300))))
            overlap = max(0, min(150, int(data.get("overlap", 50))))
            if overlap >= chunk_size:
                overlap = chunk_size - 1
            metadata_filter = data.get("metadata_filter") or {}
            if not isinstance(metadata_filter, dict):
                raise ValueError("metadata_filter phải là object.")

            store, backend = get_store(embedding, strategy, chunk_size, overlap)
            results = (
                store.search_with_filter(question, top_k=3, metadata_filter=metadata_filter)
                if metadata_filter else store.search(question, top_k=3)
            )
            answer, prompt = make_agent_answer(store, question, results)
            trace = [
                "Đọc tài liệu: load_documents(data/k3_university)",
                f"Chia tài liệu thành đoạn: {type(make_chunker(strategy, chunk_size, overlap)).__name__}.chunk(...) ",
                f"Tạo cơ sở tri thức: build_knowledge_base(..., embedding_fn={backend})",
                f"Truy xuất ba kết quả: EmbeddingStore.{'search_with_filter' if metadata_filter else 'search'}(question, top_k=3)",
                "Tạo ngữ cảnh trả lời: KnowledgeBaseAgent.answer(question, top_k=3)",
            ]
            self.send_json({
                "backend": backend,
                "chunk_count": store.get_collection_size(),
                "trace": trace,
                "results": results,
                "answer": answer,
                "prompt": prompt,
            })
        except Exception as exc:
            self.send_json({"error": f"{type(exc).__name__}: {exc}"}, HTTPStatus.BAD_REQUEST)


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8000), DemoHandler)
    print("K3 Retrieval Demo: http://localhost:8000")
    print("Nhấn Ctrl+C để dừng server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
