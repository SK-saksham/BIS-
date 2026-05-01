import sys
import os
import time

# Add current directory to path
sys.path.append(os.getcwd())

from src.pipeline import RAGPipeline

def build_offline_index():
    print("--- Starting Offline Index Build ---")
    start = time.time()
    
    # Use the same parameters as app.py
    pipeline = RAGPipeline(pdf_path="dataset.pdf")
    
    # This will trigger ingestion, chunking, and indexing
    pipeline.initialize(max_pages=100)
    
    end = time.time()
    print(f"--- Index Build Complete in {round(end - start, 2)} seconds ---")
    
    # Check if files exist
    pdf_name = os.path.basename("dataset.pdf").replace(".", "_")
    faiss_path = f"faiss_{pdf_name}.bin"
    meta_path = f"meta_{pdf_name}.pkl"
    
    if os.path.exists(faiss_path) and os.path.exists(meta_path):
        print(f"SUCCESS: Index files created: {faiss_path}, {meta_path}")
    else:
        print("ERROR: Index files NOT found after build.")

if __name__ == "__main__":
    build_offline_index()
