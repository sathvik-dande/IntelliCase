from services.neo4j_service import Neo4jService
from services.entity_extractor import EntityExtractor
from typing import Dict, List

class GraphBuilder:
    def __init__(self, neo4j_service: Neo4jService, entity_extractor: EntityExtractor):
        self.neo4j = neo4j_service
        self.extractor = entity_extractor
    
    def create_fir_and_entities(self, fir_id: str, text: str, file_path: str) -> Dict:
        # Create FIR Node
        fir_node = self.neo4j.execute_query("""
            CREATE (f:FIR {fir_id: $fir_id, text: $text, file_path: $file_path, created_at: datetime()})
            RETURN id(f) as node_id
        """, {"fir_id": fir_id, "text": text, "file_path": file_path})[0]
        fir_node_id = fir_node['node_id']
        
        entities = self.extractor.extract_from_text(text, fir_id)
        
        # Link Persons
        for person in entities['persons']:
            pid = self._create_or_get_person(person['name'], person['original_name'])
            self.neo4j.execute_query("MATCH (p:Person), (f:FIR) WHERE id(p)=$pid AND id(f)=$fid MERGE (p)-[:MENTIONED_IN]->(f)", {"pid": pid, "fid": fir_node_id})
        
        # Link Phones
        for phone in entities['phones']:
            pid = self._create_or_get_phone(phone['number'])
            self.neo4j.execute_query("MATCH (p:PhoneNumber), (f:FIR) WHERE id(p)=$pid AND id(f)=$fid MERGE (p)-[:REFERENCED_IN]->(f)", {"pid": pid, "fid": fir_node_id})

        return {"status": "success", "counts": len(entities['persons'])}

    def _create_or_get_person(self, clean_name: str, original: str) -> int:
        res = self.neo4j.execute_query("""
            MERGE (p:Person {name: $name}) 
            ON CREATE SET p.original_name = $orig 
            RETURN id(p) as id
        """, {"name": clean_name, "orig": original})
        return res[0]['id']

    def _create_or_get_phone(self, number: str) -> int:
        res = self.neo4j.execute_query("""
            MERGE (p:PhoneNumber {number: $num}) 
            RETURN id(p) as id
        """, {"num": number})
        return res[0]['id']

    def create_call_log_relationships(self, calls: List[Dict]) -> int:
        count = 0
        for call in calls:
            # Create nodes if they don't exist
            cid = self._create_or_get_phone(self.extractor.normalize_phone(str(call['caller'])))
            rid = self._create_or_get_phone(self.extractor.normalize_phone(str(call['receiver'])))
            
            self.neo4j.execute_query("""
                MATCH (c:PhoneNumber), (r:PhoneNumber) 
                WHERE id(c)=$cid AND id(r)=$rid
                MERGE (c)-[:CALLED {timestamp: $ts}]->(r)
            """, {"cid": cid, "rid": rid, "ts": call.get('timestamp','')})
            count += 1
        return count

    def get_full_graph(self) -> Dict:
        query = """
        MATCH (n) OPTIONAL MATCH (n)-[r]->(m)
        RETURN collect(DISTINCT {id: id(n), label: labels(n)[0], properties: properties(n)}) as nodes,
               collect(DISTINCT {source: id(n), target: id(m), type: type(r)}) as edges
        """
        res = self.neo4j.execute_query(query)
        if not res: return {"nodes": [], "edges": []}
        return {"nodes": res[0]['nodes'], "edges": [e for e in res[0]['edges'] if e['target'] is not None]}
