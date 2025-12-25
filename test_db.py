from services.neo4j_service import Neo4jService

def test_connection():
    print("Initializing Neo4j Service...")
    try:
        neo4j_service = Neo4jService()
        print("Connected to Neo4j.")
    except Exception as e:
        print(f"Failed to connect: {e}")
        return

    print("Running setup_database()...")
    try:
        neo4j_service.setup_database()
        print("Database setup queries executed successfully.")
    except Exception as e:
        print(f"Database setup failed: {e}")
    finally:
        neo4j_service.close()

if __name__ == "__main__":
    test_connection()
