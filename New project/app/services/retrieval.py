from __future__ import annotations

import re
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def chunk_text(text: str, max_words: int = 120) -> list[str]:
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", clean)
    chunks: list[str] = []
    current: list[str] = []
    word_count = 0

    for sentence in sentences:
        words = sentence.split()
        if current and word_count + len(words) > max_words:
            chunks.append(" ".join(current))
            current = []
            word_count = 0
        current.append(sentence)
        word_count += len(words)

    if current:
        chunks.append(" ".join(current))

    return chunks


@dataclass
class RetrievedChunk:
    text: str
    score: float


class Retriever:
    def __init__(self, documents: list[str]):
        self.documents = [doc for doc in documents if doc.strip()]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = None
        if self.documents:
            self.matrix = self.vectorizer.fit_transform(self.documents)

    def search(self, query: str, limit: int = 4) -> list[RetrievedChunk]:
        if not self.documents or self.matrix is None or not query.strip():
            return []

        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix).flatten()
        ranked_indexes = scores.argsort()[::-1][:limit]

        return [
            RetrievedChunk(text=self.documents[index], score=float(scores[index]))
            for index in ranked_indexes
            if scores[index] > 0
        ]
