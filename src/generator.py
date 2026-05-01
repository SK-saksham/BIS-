import json
import re
from typing import List, Dict

class Generator:
    def __init__(self, model_name: str = "heuristic"):
        self.model_name = model_name

    def generate_response(self, query_id: str, query: str, context_chunks: List[Dict[str, str]]) -> dict:
        """
        Ultra-fast heuristic synthesis engine.
        Optimized for zero-hang performance on all hardware.
        """
        # Simple pattern for IS standards
        is_pattern = re.compile(r"IS\s*(\d+(?::\d+)?)")
        seen_stds = set()
        recommendations = []

        for chunk in context_chunks:
            text = chunk.get("text", "")
            page = chunk.get("page_num", "N/A")
            clause = chunk.get("clause", "N/A")
            
            # 1. Direct standard identification
            matches = is_pattern.findall(text)
            for std_num in matches:
                std_id = f"IS {std_num}"
                if std_id not in seen_stds:
                    # 2. Simple context extraction (find the snippet around the match)
                    match_obj = is_pattern.search(text)
                    if match_obj:
                        start = max(0, match_obj.start() - 150)
                        end = min(len(text), match_obj.end() + 150)
                        snippet = text[start:end].strip()
                        if start > 0: snippet = "..." + snippet
                        if end < len(text): snippet = snippet + "..."
                        rationale = f"Referenced in relation to building requirements: {snippet}"
                    else:
                        rationale = f"Identified as a relevant standard in NBC Clause {clause}."

                    recommendations.append({
                        "standard_id": std_id,
                        "title": "National Building Code Standard",
                        "detailed_rationale": f"{rationale} [Source: NBC Page {page}, Clause {clause}]"
                    })
                    seen_stds.add(std_id)
                    
                    if len(recommendations) >= 5:
                        break
            if len(recommendations) >= 5:
                break
        
        return {
            "id": query_id,
            "recommendations": recommendations
        }
