import time
import pickle
import os
from .ingestion import DocumentIngestor
from .chunking import Chunker
from .embeddings import EmbeddingGenerator
from .retriever import VectorStore
from .hybrid_retriever import HybridRetriever
from .processor import QueryProcessor
from .generator import Generator
from .validator import ResponseValidator

class RAGPipeline:
    def __init__(self, pdf_path: str, db_dir: str = "."):
        self.pdf_path = pdf_path
        self.db_dir = db_dir
        self.ingestor = DocumentIngestor(pdf_path)
        self.chunker = Chunker()
        self.embedder = EmbeddingGenerator()
        self.processor = QueryProcessor()
        # Create unique index names based on PDF filename to avoid cache collision
        pdf_name = os.path.basename(pdf_path).replace(".", "_")
        self.vector_store = VectorStore(
            index_path=f"{db_dir}/faiss_{pdf_name}.bin",
            metadata_path=f"{db_dir}/meta_{pdf_name}.pkl"
        )
        self.hybrid_retriever = HybridRetriever(self.vector_store)
        self.generator = Generator(model_name="llama3.2")
        self.validator = ResponseValidator()

    def initialize(self, max_pages: int = 500):
        """Initializes both FAISS and BM25."""
        if not self.vector_store.load():
            print(f"Building index (First {max_pages} pages) from PDF...")
            pages = self.ingestor.extract_text(max_pages=max_pages)
            chunks = self.chunker.chunk_document(pages)
            texts = [c["text"] for c in chunks]
            embeddings = self.embedder.generate_embeddings(texts)
            self.vector_store.build_index(embeddings, chunks)
            print("FAISS Index built.")
        
        # Always build BM25 from loaded metadata
        self.hybrid_retriever.build_bm25(self.vector_store.chunks_metadata)
        print("Hybrid (BM25) Index ready.")

    def run_query(self, query_id: str, query: str) -> dict:
        start_time = time.time()
        
        # 1. Query Understanding & Expansion
        processed = self.processor.process_query(query)
        expanded_query = processed["expanded_query"]
        
        # 2. Embed Expanded Query
        query_emb = self.embedder.generate_embeddings([expanded_query])
        
        # 3. Hybrid Retrieval (FAISS + BM25)
        top_chunks = self.hybrid_retriever.retrieve(expanded_query, query_emb, top_k=5)
        
        # 4. Controlled Generation
        raw_result = self.generator.generate_response(query_id, query, top_chunks)
        
        # 5. Validation Layer (Anti-Hallucination)
        final_result = self.validator.validate_response(raw_result, top_chunks)
        
        # 6. Add latency
        end_time = time.time()
        final_result["latency_seconds"] = round(end_time - start_time, 2)
        final_result["id"] = query_id
        
        return final_result
