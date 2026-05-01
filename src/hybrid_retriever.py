import numpy as np
import re
from typing import List, Dict
from rank_bm25 import BM25Okapi
from .retriever import VectorStore

class HybridRetriever:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.bm25 = None
        self.corpus = []
        self.is_id_pattern = re.compile(r"IS\s*(\d+)")

    def build_bm25(self, chunks: List[Dict[str, str]]):
        """
        Initializes BM25 with tokenized corpus.
        """
        self.corpus = chunks
        tokenized_corpus = [doc["text"].lower().split() for doc in chunks]
        self.bm25 = BM25Okapi(tokenized_corpus)

    def retrieve(self, query: str, query_embedding: np.ndarray, top_k: int = 5) -> List[Dict[str, str]]:
        """
        Implements proper RRF (Reciprocal Rank Fusion) for dense + sparse retrieval.
        """
        broad_k = 50
        dense_results = self.vector_store.retrieve(query, query_embedding, top_k=broad_k)
        
        tokenized_query = query.lower().split()
        sparse_scores = self.bm25.get_scores(tokenized_query)
        top_sparse_indices = np.argsort(sparse_scores)[::-1][:broad_k]
        sparse_results = [self.corpus[i] for i in top_sparse_indices if sparse_scores[i] > 0]
        
        # 2. Reciprocal Rank Fusion
        # Create candidate map: text_hash -> (cand, rrf_score)
        rrf_map = {}
        
        # Add dense ranks
        for rank, cand in enumerate(dense_results):
            text_hash = hash(cand["text"])
            if text_hash not in rrf_map:
                rrf_map[text_hash] = {"cand": cand, "score": 0.0}
            rrf_map[text_hash]["score"] += 1.0 / (rank + 60)
            
        # Add sparse ranks
        for rank, cand in enumerate(sparse_results):
            text_hash = hash(cand["text"])
            if text_hash not in rrf_map:
                rrf_map[text_hash] = {"cand": cand, "score": 0.0}
            rrf_map[text_hash]["score"] += 1.0 / (rank + 60)

        # 3. Aggressive Keyword Boosting
        query_is_ids = set(self.is_id_pattern.findall(query))
        final_candidates = []
        for text_hash, data in rrf_map.items():
            cand = data["cand"]
            score = data["score"]
            
            # Boost exact standard matches
            if cand.get("standard_id") in [f"IS {sid}" for sid in query_is_ids]:
                score *= 2.0 # Double the RRF score
                
            final_candidates.append((score, cand))
            
        # 4. Sort and Return
        final_candidates.sort(key=lambda x: x[0], reverse=True)
        return [cand for score, cand in final_candidates[:top_k]]
