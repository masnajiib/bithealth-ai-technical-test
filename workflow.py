from langgraph.graph import StateGraph, END
from services import BaseDocumentStore, EmbeddingService


class RagWorkflow:
    """
    Class ini mengatur alur kerja AI:
    Terima Pertanyaan -> Cari Dokumen (Retrieve) -> Buat Jawaban (Answer)
    """

    def __init__(self, store: BaseDocumentStore, embedder: EmbeddingService):
        self.store = store
        self.embedder = embedder
        # Compile graph saat inisialisasi
        self.app = self._build_graph()

    def _retrieve(self, state):
        """Langkah 1: Cari konteks yang relevan"""
        query = state["question"]

        # Buat embedding dari pertanyaan
        emb = self.embedder.embed(query)

        # Cari di database (Store otomatis memilih metode pencarian)
        results = self.store.search(query_vector=emb, query_text=query)

        state["context"] = results
        return state

    def _answer(self, state):
        """Langkah 2: Menjawab berdasarkan konteks"""
        ctx = state["context"]
        if ctx:
            answer = f"I found this: '{ctx[0][:100]}...'"
        else:
            answer = "Sorry, I don't know."
        state["answer"] = answer
        return state

    def _build_graph(self):
        """Merakit node LangGraph"""
        workflow = StateGraph(dict)
        workflow.add_node("retrieve", self._retrieve)
        workflow.add_node("answer", self._answer)

        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "answer")
        workflow.add_edge("answer", END)

        return workflow.compile()

    def invoke(self, question: str):
        """Fungsi publik untuk menjalankan workflow"""
        return self.app.invoke({"question": question})
