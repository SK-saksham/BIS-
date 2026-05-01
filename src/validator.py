import re
from typing import List, Dict

class ResponseValidator:
    def __init__(self):
        self.is_pattern = re.compile(r"IS\s*(\d+(?:[\s:-]+\d+)?)")

    def _normalize(self, text: str) -> str:
        # Extract only digits to compare standards robustly (e.g. IS 456:2000 == IS 456)
        digits = "".join(re.findall(r"\d+", text))
        return digits

    def validate_response(self, response: Dict, context_chunks: List[Dict[str, str]]) -> Dict:
        """
        Ensures that all recommended standards are actually present in the context.
        """
        # 1. Extract all valid standards from context
        valid_normalized = set()
        for chunk in context_chunks:
            # Add metadata standards
            for std in chunk.get("referenced_standards", []):
                valid_normalized.add(self._normalize(std))
            if chunk.get("standard_id") != "Unknown":
                valid_normalized.add(self._normalize(chunk["standard_id"]))
            
            # Extract from text
            matches = self.is_pattern.findall(chunk["text"])
            for m in matches:
                valid_normalized.add(self._normalize(m))

        # 2. Filter LLM recommendations
        original_recommendations = response.get("recommendations", [])
        verified_recommendations = []
        
        for rec in original_recommendations:
            std = rec.get("standard_id", "")
            if self._normalize(std) in valid_normalized:
                verified_recommendations.append(rec)
            else:
                # Try to find if any valid standard contains this standard ID
                found = False
                for v in valid_normalized:
                    if self._normalize(std) in v and len(self._normalize(std)) > 2:
                        verified_recommendations.append(rec)
                        found = True
                        break
                if not found:
                    print(f"Validator: Dropping hallucinated standard {std}")

        # 3. Final cleanup
        response["recommendations"] = verified_recommendations
        if not verified_recommendations:
            response["global_error"] = "No valid standards could be verified from the retrieved context."
            
        return response
