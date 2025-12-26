import time
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager

# Import modul yang telah dipisahkan
from models import QuestionRequest, DocumentRequest
from services import EmbeddingService, QdrantDocumentStore, MemoryDocumentStore
from workflow import RagWorkflow

# Dictionary global untuk menyimpan state workflow sementara
rag_system = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Fungsi ini berjalan saat server dimulai.
    Digunakan untuk setup database dan injeksi dependensi.
    """
    print("System Starting Up...")
    
    # 1. Siapkan Embedding Service
    embedder = EmbeddingService()
    
    # 2. Coba koneksi ke Qdrant, jika gagal gunakan Memory (Fallback)
    try:
        store = QdrantDocumentStore("http://localhost:6333")
        print("Terhubung ke Qdrant.")
    except Exception as e:
        print(f"Gagal konek Qdrant ({e}). Menggunakan In-Memory Storage.")
        store = MemoryDocumentStore()
    
    # 3. Masukkan Store dan Embedder ke Workflow
    workflow = RagWorkflow(store=store, embedder=embedder)
    
    # 4. Simpan ke global state agar dapat diakses endpoint lain
    rag_system["workflow"] = workflow
    rag_system["store"] = store
    rag_system["embedder"] = embedder
    
    yield # Server berjalan di sini...
    
    # (Opsional) Bagian ini berjalan saat server berhenti
    rag_system.clear()
    print("👋 System Shutting Down...")

# Inisialisasi FastAPI dengan lifespan
app = FastAPI(title="Refactored RAG Demo", lifespan=lifespan)

@app.post("/ask")
def ask_question(req: QuestionRequest):
    start = time.time()
    try:
        # Ambil workflow dari global state
        workflow: RagWorkflow = rag_system["workflow"]
        
        # Jalankan proses RAG
        result = workflow.invoke(req.question)
        
        return {
            "question": req.question,
            "answer": result["answer"],
            "context_used": result.get("context", []),
            "latency_sec": round(time.time() - start, 3)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/add")
def add_document(req: DocumentRequest):
    try:
        store = rag_system["store"]
        embedder = rag_system["embedder"]
        
        # Buat vektor dan simpan
        vector = embedder.embed(req.text)
        doc_id = store.add_document(req.text, vector)
        
        return {"id": doc_id, "status": "added"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/status")
def status():
    # Cek status storage yang sedang aktif
    store = rag_system["store"]
    return store.get_status()