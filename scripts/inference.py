import argparse
import json
import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from pydantic import BaseModel, Field
from typing import List
from src.pipeline import RAGPipeline

class InferenceResult(BaseModel):
    id: str
    recommendations: List[dict] = Field(default_factory=list)
    retrieved_standards: List[str] = Field(default_factory=list)
    rationale: str = ""
    latency_seconds: float

def main():
    parser = argparse.ArgumentParser(description="Run RAG Inference for BIS Standards Recommendation")
    parser.add_argument("--input", type=str, required=True, help="Input JSON file path")
    parser.add_argument("--output", type=str, required=True, help="Output JSON file path")
    parser.add_argument("--pdf", type=str, default="dataset.pdf", help="Path to the BIS Standards PDF")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"Error: Input file {args.input} not found.")
        sys.exit(1)
        
    if not os.path.exists(args.pdf):
        print(f"Error: PDF dataset {args.pdf} not found.")
        sys.exit(1)
        
    print(f"Initializing RAG Pipeline with {args.pdf}...")
    pipeline = RAGPipeline(pdf_path=args.pdf)
    pipeline.initialize()
    
    with open(args.input, 'r') as f:
        data = json.load(f)
        
    if isinstance(data, dict):
        queries = [data]
    else:
        queries = data
        
    results = []
    print(f"Running inference on {len(queries)} queries...")
    
    for query_item in queries:
        query_id = query_item.get("id", "unknown_id")
        description = query_item.get("description", "")
        
        if not description:
            print(f"Skipping query {query_id}: No description provided.")
            continue
            
        print(f"Processing ID: {query_id}")
        try:
            raw_result = pipeline.run_query(query_id, description)
            
            # Bridge the new format to legacy evaluation fields
            if "recommendations" in raw_result and not raw_result.get("retrieved_standards"):
                raw_result["retrieved_standards"] = [r["standard_id"] for r in raw_result["recommendations"]]
                raw_result["rationale"] = "\n".join([r["detailed_rationale"] for r in raw_result["recommendations"]])
            
            # Validate with Pydantic
            validated_result = InferenceResult(**raw_result)
            results.append(validated_result.dict())
        except Exception as e:
            print(f"Error processing {query_id}: {e}")
            # Fallback error record
            results.append({
                "id": query_id,
                "recommendations": [],
                "retrieved_standards": [],
                "rationale": f"Internal Error: {str(e)}",
                "latency_seconds": 0.0
            })
        
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=4)
        
    print(f"Inference complete. Results saved to {args.output}")

if __name__ == "__main__":
    main()
