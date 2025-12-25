import spacy
from services.entity_extractor import EntityExtractor

def test_extraction():
    print("Loading spaCy model...")
    try:
        nlp = spacy.load("en_core_web_lg")
    except OSError:
        print("Model not found. Downloading...")
        from spacy.cli import download
        download("en_core_web_lg")
        nlp = spacy.load("en_core_web_lg")

    print("Initializing EntityExtractor...")
    extractor = EntityExtractor(nlp)
    
    text = "Amit Shah drove his white Toyota SUV with license plate DL 01 AB 1234 to Rajasthan and called 9876543210"
    source_id = "test_source"
    
    print(f"Extracting entities from: '{text}'")
    entities = extractor.extract_from_text(text, source_id)
    
    print("\nExtracted Entities:")
    print(entities)

if __name__ == "__main__":
    test_extraction()
