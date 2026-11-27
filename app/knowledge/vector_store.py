import os
import glob
from typing import List, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class KnowledgeBaseRAG:
    """
    RAG Retrieval Engine for Enterprise Business Policies & SOPs.
    Uses TF-IDF semantic matching over chunked policy documents.
    Provides fast, deterministic, offline-capable retrieval with citations.
    """

    def __init__(self, docs_dir: str = None):
        if docs_dir is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.docs_dir = os.path.join(current_dir, "documents")
        else:
            self.docs_dir = docs_dir

        self.documents: List[Dict[str, Any]] = []
        self.vectorizer: TfidfVectorizer = None
        self.tfidf_matrix = None
        self._load_and_index_documents()

    def _load_and_index_documents(self):
        doc_files = glob.glob(os.path.join(self.docs_dir, "*.md"))
        chunks = []

        for file_path in doc_files:
            file_name = os.path.basename(file_path)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Split document into sections by markdown headers
            sections = content.split("## ")
            title = sections[0].strip("# \n")

            for sec in sections[1:]:
                lines = sec.split("\n", 1)
                sec_header = lines[0].strip()
                sec_body = lines[1].strip() if len(lines) > 1 else ""
                chunk_text = f"{title} - {sec_header}\n{sec_body}"

                chunks.append({
                    "file_name": file_name,
                    "title": title,
                    "section": sec_header,
                    "content": chunk_text,
                    "source": f"{file_name} § {sec_header}"
                })

        if not chunks:
            # Fallback default chunk if directory empty
            chunks.append({
                "file_name": "general_policy.md",
                "title": "General Operating Policy",
                "section": "Standard Procedures",
                "content": "Standard refund window is 14 days. VIP refund window is 30 days. Maximum automated refund limit is $200.00.",
                "source": "general_policy.md"
            })

        self.documents = chunks
        corpus = [doc["content"] for doc in self.documents]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)

    def retrieve(self, query: str, top_k: int = 2) -> List[Dict[str, Any]]:
        """Retrieve the top-k most relevant policy sections for a query."""
        if not self.documents or self.tfidf_matrix is None:
            return []

        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.tfidf_matrix).flatten()

        # Rank indices by score descending
        ranked_indices = scores.argsort()[::-1][:top_k]

        results = []
        for idx in ranked_indices:
            score = float(scores[idx])
            doc = self.documents[idx].copy()
            doc["relevance_score"] = round(score, 4)
            results.append(doc)

        return results


# Global singleton instance
rag_engine = KnowledgeBaseRAG()
