import spacy
from services.neo4j_service import Neo4jService
from services.entity_extractor import EntityExtractor
from services.graph_builder import GraphBuilder

def test_graph_creation():
    print("Initializing services...")
    # Load NLP model
    try:
        nlp = spacy.load("en_core_web_lg")
    except OSError:
        from spacy.cli import download
        download("en_core_web_lg")
        nlp = spacy.load("en_core_web_lg")

    neo4j_service = Neo4jService()
    # Ensure DB is set up
    neo4j_service.setup_database()
    
    extractor = EntityExtractor(nlp)
    builder = GraphBuilder(neo4j_service, extractor)
    
    # Test Data
    fir_id = "FIR-TEST-001"
    text = "Amit Shah drove his white Toyota SUV with license plate DL 01 AB 1234 to Rajasthan and called 9876543210"
    file_path = "/tmp/test_fir.pdf"
    
    print(f"\nCreating FIR node and entities for FIR ID: {fir_id}")
    print(f"Text: '{text}'")
    
    try:
        # Clear previous test data to avoid duplicates affecting the count check (though MERGE handles it)
        print("Cleaning up previous test data if any...")
        neo4j_service.execute_query("MATCH (f:FIR {fir_id: $fir_id}) DETACH DELETE f", {"fir_id": fir_id})
        
        # Run graph creation
        result = builder.create_fir_and_entities(fir_id, text, file_path)
        print(f"Graph creation status: {result}")
        
        # Verify in Database
        print("\nVerifying Graph Content:")
        
        # Check FIR Node
        fir_res = neo4j_service.execute_query("MATCH (f:FIR {fir_id: $fir_id}) RETURN f", {"fir_id": fir_id})
        if fir_res:
            print(f"[OK] FIR Node found: {fir_res[0]['f']['fir_id']}")
        else:
            print("[FAIL] FIR Node not found")
            
        # Check Person -> FIR relationship
        person_res = neo4j_service.execute_query("""
            MATCH (p:Person)-[:MENTIONED_IN]->(f:FIR {fir_id: $fir_id}) 
            RETURN p.name, p.original_name
        """, {"fir_id": fir_id})
        print(f"Persons linked to FIR: {[p['p.name'] for p in person_res]}")
        
        # Check Phone -> FIR relationship
        phone_res = neo4j_service.execute_query("""
            MATCH (p:PhoneNumber)-[:REFERENCED_IN]->(f:FIR {fir_id: $fir_id}) 
            RETURN p.number
        """, {"fir_id": fir_id})
        print(f"Phones linked to FIR: {[p['p.number'] for p in phone_res]}")

    except Exception as e:
        print(f"Test failed with error: {e}")
    finally:
        neo4j_service.close()

if __name__ == "__main__":
    test_graph_creation()
