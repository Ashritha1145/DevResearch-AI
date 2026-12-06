from functools import lru_cache
from sentence_transformers import SentenceTransformer


@lru_cache(maxsize=1)
def get_embedding_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        device="cpu", trust_remote_code=False
    )


def semantic_code_search(query, source_files, top_k=5):
    query = query.strip()
    if not query:
        raise ValueError("Search query cannot be empty")
    chunks = []
    for file in source_files:
        lines = file["content"].splitlines()
        for start in range(0, len(lines), 8):
            end = min(start + 12, len(lines))
            content = "\n".join(lines[start:end])
            if content.strip():
                chunks.append({"file_path": file["file_path"],
                               "start_line": start + 1, "end_line": end,
                               "content": content})
            if end == len(lines):
                break
    if not chunks:
        return {"query": query, "total_chunks": 0, "total_results": 0, "results": []}
    model = get_embedding_model()
    texts = [c["file_path"] + "\n" + c["content"].replace("_", " ") for c in chunks]
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    q = model.encode([query], normalize_embeddings=True, show_progress_bar=False)[0]
    scores = vectors @ q
    results = [{**chunks[int(i)], "score": round(float(scores[i]), 4)}
               for i in scores.argsort()[::-1][:top_k]]
    return {"query": query, "total_chunks": len(chunks),
            "total_results": len(results), "results": results}
