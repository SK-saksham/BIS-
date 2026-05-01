import fitz  # PyMuPDF
import re
from typing import List, Dict

class DocumentIngestor:
    def __init__(self, filepath: str):
        self.filepath = filepath

    def extract_text(self, max_pages: int = None) -> List[Dict[str, str]]:
        """
        Extracts text and uses Rust for concurrent metadata extraction.
        """
        document = fitz.open(self.filepath)
        raw_pages = []
        
        limit = max_pages if max_pages is not None else len(document)
        for page_num in range(min(limit, len(document))):
            page = document.load_page(page_num)
            raw_pages.append((page_num + 1, page.get_text()))

        try:
            import bis_engine
            import json
            print(f"[RUST] Using Rust Core for concurrent processing of {len(raw_pages)} pages...")
            json_res = bis_engine.process_pages_parallel(raw_pages)
            return json.loads(json_res)
        except Exception as e:
            print(f"[WARN] Rust Engine not available, falling back to Python: {e}")
            # Fallback logic (already robust)
            pages = []
            is_pattern = re.compile(r"IS\s*(\d+(?:[\s:-]+\d+)?)")
            for page_num, text in raw_pages:
                standards = list(set(is_pattern.findall(text)))
                pages.append({
                    "page_num": page_num,
                    "text": text,
                    "standards_found": standards
                })
            return pages
