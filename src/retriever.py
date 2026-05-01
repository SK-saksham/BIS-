import faiss
import numpy as np
import pickle
import os
from typing import List, Dict
from sentence_transformers import CrossEncoder

class VectorStore:
    def __init__(self, index_path: str = "faiss_index.bin", metadata_path: str = "chunks_meta.pkl"):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.index = None
        self.chunks_metadata = []

    def build_index(self, embeddings: np.ndarray, chunks: List[Dict[str, str]]):
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        self.chunks_metadata = chunks
        self.save()

    def save(self):
        faiss.write_index(self.index, self.index_path)
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(self.chunks_metadata, f)

    def load(self) -> bool:
        if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.metadata_path, 'rb') as f:
                self.chunks_metadata = pickle.load(f)
            return True
        return False

    def retrieve(self, query: str, query_embedding: np.ndarray, top_k: int = 5) -> List[Dict[str, str]]:
        if self.index is None:
            raise ValueError("Index is not loaded or built yet.")
        
        # Fast FAISS Search
        distances, indices = self.index.search(query_embedding, top_k)
        
        results = []
        for idx in indices[0]:
            if idx != -1 and idx < len(self.chunks_metadata):
                results.append(self.chunks_metadata[idx])
        return results
