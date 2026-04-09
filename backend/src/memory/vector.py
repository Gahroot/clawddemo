"""LanceDB-backed vector store with SentenceTransformer embeddings."""

from __future__ import annotations

import asyncio
from uuid import uuid4

import lancedb
import pyarrow as pa

from .models import SearchResult


class VectorStore:
    """Async vector store using LanceDB for persistence and
    SentenceTransformers for embedding generation."""

    def __init__(
        self,
        db_path: str,
        embedding_model: str = "all-MiniLM-L6-v2",
    ) -> None:
        self.db_path = db_path
        self.embedding_model = embedding_model
        self._model = None
        self._db = None
        self._table = None

    def _get_model(self):
        """Lazy-load and cache the SentenceTransformer model."""
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.embedding_model)
        return self._model

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Encode texts into normalized embeddings."""
        model = self._get_model()
        embeddings = model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()

    async def initialize(self) -> None:
        """Connect to LanceDB and create the memories table if needed."""
        self._db = lancedb.connect(self.db_path)

        if "memories" not in self._db.table_names():
            # Infer vector dimension from the model
            sample = self.embed(["hello"])
            dim = len(sample[0])

            schema = pa.schema(
                [
                    pa.field("id", pa.string()),
                    pa.field("content", pa.string()),
                    pa.field("metadata", pa.string()),
                    pa.field(
                        "vector",
                        pa.list_(pa.float32(), list_size=dim),
                    ),
                ]
            )
            self._table = self._db.create_table("memories", schema=schema)
        else:
            self._table = self._db.open_table("memories")

    async def add(
        self, content: str, metadata: dict | None = None
    ) -> None:
        """Embed content and insert into the vector store."""
        import json

        record_id = str(uuid4())
        vector = self.embed([content])[0]
        meta_str = json.dumps(metadata or {})

        data = [
            {
                "id": record_id,
                "content": content,
                "metadata": meta_str,
                "vector": vector,
            }
        ]

        await asyncio.to_thread(self._table.add, data)

    async def search(
        self, query: str, limit: int = 5
    ) -> list[SearchResult]:
        """Embed query and search for similar memories."""
        import json

        vector = self.embed([query])[0]

        def _search():
            return (
                self._table.search(vector)
                .limit(limit)
                .to_pandas()
            )

        df = await asyncio.to_thread(_search)

        results = []
        for _, row in df.iterrows():
            meta = row.get("metadata", "{}")
            if isinstance(meta, str):
                meta = json.loads(meta)
            results.append(
                SearchResult(
                    content=row["content"],
                    score=float(row.get("_distance", 0.0)),
                    metadata=meta,
                )
            )

        return results
