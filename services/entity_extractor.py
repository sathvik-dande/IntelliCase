import spacy
import re
from typing import Dict, List

class EntityExtractor:
    def __init__(self, nlp_model):
        self.nlp = nlp_model
        # Regex for vehicles and phones
        self.vehicle_patterns = [
            r'\b(car|bike|motorcycle|truck|van|auto|swift|honda|toyota|suv)\b',
            r'\b([A-Z]{2}\s?\d{2}\s?[A-Z]{1,2}\s?\d{4})\b'
        ]
        self.phone_pattern = r'\b(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'

    def extract_from_text(self, text: str, source_id: str) -> Dict[str, List]:
        doc = self.nlp(text)
        entities = {
            "persons": [],
            "locations": [],
            "vehicles": [],
            "phones": []
        }
        
        # Extract Persons (normalized) and Locations
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                entities["persons"].append({
                    "name": self.normalize_name(ent.text),
                    "original_name": ent.text,
                    "source": source_id
                })
            elif ent.label_ in ["GPE", "LOC"]:
                entities["locations"].append({
                    "name": self.normalize_location(ent.text),
                    "original_name": ent.text,
                    "source": source_id
                })

        # Extract Vehicles
        for pattern in self.vehicle_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities["vehicles"].append({
                    "description": match.group(0),
                    "source": source_id
                })
        
        # Extract Phones
        phone_matches = re.finditer(self.phone_pattern, text)
        for match in phone_matches:
            entities["phones"].append({
                "number": self.normalize_phone(match.group(0)),
                "source": source_id
            })
        
        return entities

    def normalize_name(self, name: str) -> str:
        """Convert to UPPERCASE for consistent matching"""
        return " ".join(name.upper().split())

    def normalize_phone(self, phone: str) -> str:
        """Strip non-digits, keep last 10"""
        digits = re.sub(r'\D', '', phone)
        if len(digits) > 10:
            return digits[-10:]
        return digits
    
    def normalize_location(self, loc: str) -> str:
        return loc.strip().title()
