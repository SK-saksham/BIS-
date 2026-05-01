import re
import ollama
from typing import Dict, List, Optional
from thefuzz import process, fuzz

class QueryProcessor:
    def __init__(self):
        # Domain dictionary for expansion and intent detection
        self.materials = ["cement", "steel", "concrete", "aggregate", "bricks", "timber", "glass", "paints"]
        self.material_map = {
            "cement": ["OPC", "PPC", "Portland", "Pozzolana", "Slag", "grade 43", "grade 53"],
            "steel": ["TMT", "Deformed", "Bars", "Reinforcement", "Wire", "HYSD"],
            "concrete": ["Mix", "Ready-mix", "Strength", "M25", "M30", "M40", "Curing"],
            "aggregate": ["Coarse", "Fine", "Sand", "Crushed", "Gravel", "Silt"]
        }
        
        self.synonyms = {
            "construction": ["building", "infrastructure", "structural", "general construction", "civil works"],
            "marine": ["coastal", "saltwater", "corrosion", "piling"],
            "earthquake": ["seismic", "zone IV", "zone V", "ductile", "resistant"],
            "strength": ["compressive", "grade", "MPa", "load-bearing", "high strength"]
        }

    def autocorrect(self, query: str) -> str:
        """
        Uses fuzzy matching for domain terms and LLM for general spelling.
        """
        words = query.split()
        corrected_words = []
        
        for word in words:
            # Only autocorrect words longer than 3 chars
            if len(word) > 3:
                # Check against main material list
                match, score = process.extractOne(word.lower(), self.materials, scorer=fuzz.ratio)
                if score > 80: # High confidence match
                    corrected_words.append(match)
                else:
                    corrected_words.append(word)
            else:
                corrected_words.append(word)
        
        pre_corrected = " ".join(corrected_words)
        return pre_corrected

    def process_query(self, query: str) -> Dict:
        """
        Corrects, detects intent and expands the query.
        """
        # 0. Autocorrect
        corrected_query = self.autocorrect(query)
        query_lower = corrected_query.lower()
        
        # 1. Detect Material Intent
        detected_materials = []
        for material, keywords in self.material_map.items():
            if material in query_lower or any(kw.lower() in query_lower for kw in keywords):
                detected_materials.append(material)
        
        # 2. Query Expansion
        expanded_terms = []
        for term, syns in self.synonyms.items():
            if term in query_lower:
                expanded_terms.extend(syns)
        
        # If a specific material is detected, add all its subtypes to expansion
        for material in detected_materials:
            expanded_terms.extend(self.material_map[material])
            
        # 3. Clean and Structure
        structured_query = {
            "original_query": query,
            "materials": detected_materials,
            "expanded_query": f"{query} {' '.join(list(set(expanded_terms))[:10])}",
            "is_specific": len(re.findall(r"IS\s*\d+", query, re.I)) > 0
        }
        
        return structured_query
