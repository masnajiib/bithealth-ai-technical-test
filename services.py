import random
import abc
from typing import List, Dict
# Import dibungkus try-except agar tidak error jika library belum terinstall
try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import PointStruct, VectorParams, Distance
    QDRANT_AVAILABLE = True
except ImportError:
    QDRANT_AVAILABLE = False

# --- SERVICE 1: Embedding (Pembuat Vektor) ---


class EmbeddingService:
    """Class ini bertugas mengubah teks menjadi vektor."""

    def embed(self, text: str) -> List[float]:
        # Menggunakan random seed dari hash text agar hasil deterministik
        random.seed(abs(hash(text)) % 10000)
        return [random.random() for _ in range(128)]

# --- SERVICE 2: Abstract Document Store (Template/Interface) ---


class BaseDocumentStore(abc.ABC):
    """
    Blueprint atau kontrak. 
    Semua database harus memiliki fungsi-fungsi ini.
    """

    @abc.abstractmethod
    def add_document(self, text: str, vector: List[float]) -> int:
        pass

    @abc.abstractmethod
    def search(self, query_vector: List[float], query_text: str, limit: int = 2) -> List[str]:
        pass

    @abc.abstractmethod
    def get_status(self) -> Dict:
        pass

# --- IMPLEMENTASI A: Qdrant Database ---


class QdrantDocumentStore(BaseDocumentStore):
    def __init__(self, url: str = "http://localhost:6333"):
        if not QDRANT_AVAILABLE:
            raise ImportError("Library qdrant-client tidak ditemukan.")

        self.client = QdrantClient(url)
        self.collection_name = "demo_collection"

        # Buat koleksi saat inisialisasi class
        self.client.recreate_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=128, distance=Distance.COSINE)
        )

    def add_document(self, text: str, vector: List[float]) -> int:
        # Generate ID random untuk simulasi
        doc_id = random.randint(1, 100000)
        self.client.upsert(
            collection_name=self.collection_name,
            points=[PointStruct(id=doc_id, vector=vector,
                                payload={"text": text})]
        )
        return doc_id

    def search(self, query_vector: List[float], query_text: str, limit: int = 2) -> List[str]:
        # Qdrant mencari berdasarkan kemiripan vektor
        hits = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit
        )
        return [hit.payload["text"] for hit in hits]

    def get_status(self) -> Dict:
        return {"backend": "qdrant", "ready": True}

# --- IMPLEMENTASI B: In-Memory (Fallback) ---


class MemoryDocumentStore(BaseDocumentStore):
    """Penyimpanan sederhana menggunakan List Python biasa."""

    def __init__(self):
        self.docs = []

    def add_document(self, text: str, vector: List[float]) -> int:
        # Pada memory biasa, hanya menyimpan teks tanpa vektor
        self.docs.append(text)
        return len(self.docs) - 1

    def search(self, query_vector: List[float], query_text: str, limit: int = 2) -> List[str]:
        # Logika pencarian sederhana: cek keberadaan kata kunci dalam kalimat
        results = []
        for doc in self.docs:
            if query_text.lower() in doc.lower():
                results.append(doc)

        # Jika tidak ada hasil namun data tersedia, ambil data pertama
        if not results and self.docs:
            return [self.docs[0]]

        return results[:limit]

    def get_status(self) -> Dict:
        return {"backend": "memory", "count": len(self.docs)}
