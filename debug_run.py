import os
import sys
sys.path.append(".")
from src.pipeline import RAGPipeline

try:
    print("Testing Pipeline Initialization...")
    pipeline = RAGPipeline(pdf_path="dataset.pdf")
    print("Created pipeline object.")
    pipeline.initialize()
    print("Initialization Success.")
    
    print("Testing Query...")
    res = pipeline.run_query("test_id", "Ordinary Portland Cement")
    print("Result:", res)
except Exception as e:
    import traceback
    traceback.print_exc()
