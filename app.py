import streamlit as st
from streamlit_agraph import agraph, Node, Edge, Config
from services.neo4j_service import Neo4jService
from services.entity_extractor import EntityExtractor
from services.file_processor import FileProcessor
from services.graph_builder import GraphBuilder
import spacy

st.set_page_config(page_title="IntelliCase", layout="wide")

# Cached Resource Loading
@st.cache_resource
def load_nlp():
    try:
        return spacy.load("en_core_web_lg")
    except:
        spacy.cli.download("en_core_web_lg")
        return spacy.load("en_core_web_lg")

@st.cache_resource
def init_services():
    nlp = load_nlp()
    neo = Neo4jService()
    neo.setup_database()
    return neo, EntityExtractor(nlp), FileProcessor(), GraphBuilder(neo, EntityExtractor(nlp))

# Initialize
try:
    neo, extractor, processor, builder = init_services()
except Exception as e:
    st.error(f"Initialization Error: {e}")
    st.stop()

st.title("IntelliCase: Investigation Graph")

# Sidebar
with st.sidebar:
    st.header("1. Upload FIRs")
    firs = st.file_uploader("Upload PDFs/TXT", accept_multiple_files=True)
    if firs and st.button("Process FIRs"):
        with st.spinner("Analyzing..."):
            for f in firs:
                content = processor.process_fir(f, f.name)
                if "error" in content:
                    st.error(f"Error in {f.name}: {content['error']}")
                else:
                    builder.create_fir_and_entities(f"FIR_{f.name}", content['text'], f.name)
            st.success("FIRs Processed!")

    st.header("2. Upload Call Logs")
    logs = st.file_uploader("Upload CSV")
    if logs and st.button("Process Logs"):
         with st.spinner("Mapping calls..."):
            data = processor.process_call_logs(logs)
            if data:
                count = builder.create_call_log_relationships(data)
                st.success(f"Linked {count} calls")
            else:
                st.error("Invalid CSV format")

    if st.button("Clear Database"):
        neo.execute_query("MATCH (n) DETACH DELETE n")
        st.rerun()

# Graph Visualization
col1, col2 = st.columns([3, 1])

with col1:
    graph = builder.get_full_graph()
    if graph['nodes']:
        # Nodes
        nodes = []
        for n in graph['nodes']:
            label = n['label']
            name = n['properties'].get('name', n['properties'].get('number', label))
            nodes.append(Node(id=n['id'], label=name, size=25))
        
        # Edges
        edges = []
        for e in graph['edges']:
            edges.append(Edge(source=e['source'], target=e['target'], label=e['type']))
            
        config = Config(width="100%", height=600, directed=True, physics=True, gravity=-200)
        agraph(nodes=nodes, edges=edges, config=config)
    else:
        st.info("Upload data to see the graph.")

with col2:
    st.subheader("Stats")
    st.write(f"Nodes: {len(graph['nodes'])}")
    st.write(f"Edges: {len(graph['edges'])}")
