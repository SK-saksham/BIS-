import re
from typing import List, Dict

class Chunker:
    def __init__(self, chunk_size: int = 500, overlap: int = 100):
        self.chunk_size = chunk_size
        self.overlap = overlap
        # Patterns for BIS document structure
        self.clause_pattern = re.compile(r"(?:Clause\s+)?(\d+\.\d+)\s+([A-Z\s]+)")
        self.is_id_pattern = re.compile(r"IS\s*(\d+(?:[\s:-]+\d+)?)")

    def chunk_document(self, pages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Chunks text while identifying Clauses and Standard IDs as metadata.
        """
        chunks = []
        current_standard = "Unknown"
        
        # First pass to find the primary Standard ID of the document if possible
        for page in pages:
            matches = self.is_id_pattern.findall(page["text"])
            if matches:
                current_standard = f"IS {matches[0]}"
                break

        for page in pages:
            text = page["text"]
            # basic cleanup
            text = re.sub(r'\s+', ' ', text).strip()
            if not text:
                continue
            
            # Identify current clause if present on this page
            clauses = self.clause_pattern.findall(text)
            current_clause = clauses[0][0] if clauses else "General"
            
            words = text.split()
            start = 0
            while start < len(words):
                end = start + self.chunk_size
                chunk_words = words[start:end]
                chunk_text = " ".join(chunk_words)
                
                # Metadata extraction for this chunk
                standards_in_chunk = [f"IS {s}" for s in self.is_id_pattern.findall(chunk_text)]
                
                chunks.append({
                    "page_num": page["page_num"],
                    "text": chunk_text,
                    "standard_id": current_standard,
                    "clause": current_clause,
                    "referenced_standards": list(set(standards_in_chunk))
                })
                
                start += (self.chunk_size - self.overlap)
                
        return chunks
