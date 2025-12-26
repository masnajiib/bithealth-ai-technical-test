# Catatan Refactoring

## Keputusan Desain

Refactoring dilakukan pada `main.py` yang sebelumnya monolitik menjadi struktur modular. Tujuannya untuk meningkatkan kemudahan pemeliharaan dan pemisahan tanggung jawab (_separation of concerns_).

- **`models.py`**: Menyimpan semua model Pydantic untuk validasi data dan kontrak API yang jelas.
- **`services.py`**: Mengenkapsulasi logika bisnis dan akses data. Penggunaan _abstract base class_ `BaseDocumentStore` memastikan antarmuka yang konsisten untuk penyimpanan Qdrant maupun In-Memory. `EmbeddingService` menangani pembuatan vektor secara terpisah dari logika penyimpanan.
- **`workflow.py`**: Mengelola alur kerja LangGraph. Class `RagWorkflow` digunakan untuk mempermudah _dependency injection_ (store dan embedder) serta pengelolaan state tanpa bergantung pada variabel global.
- **`main.py`**: Berfungsi sebagai titik masuk (_entry point_) aplikasi. Menggunakan _context manager_ `lifespan` dari FastAPI untuk _dependency injection_, memastikan service diinisialisasi dengan benar sebelum aplikasi berjalan.

## Trade-offs

Kompleksitas abstraksi `BaseDocumentStore` dipilih dibandingkan penggunaan blok if-else sederhana. Meskipun menambah kode awal (_boilerplate_), pendekatan ini meningkatkan fleksibilitas secara signifikan. Jika di masa depan diperlukan penggantian database vektor (misalnya ke Pinecone atau Milvus), cukup dengan mengimplementasikan class baru tanpa mengubah alur kerja inti atau logika API.

## Peningkatan Maintainability

Struktur baru ini menghapus penggunaan _global state_ yang sering menjadi sumber bug dan menyulitkan pengujian. Penerapan _dependency injection_ memungkinkan setiap komponen (Service, Workflow, API) diuji secara terisolasi. Misalnya, unit test untuk `RagWorkflow` dapat dibuat menggunakan _mock_ DocumentStore tanpa memerlukan instance Qdrant yang aktif. Kode menjadi lebih mudah dibaca dengan pembagian tanggung jawab yang jelas pada setiap file dan class.
