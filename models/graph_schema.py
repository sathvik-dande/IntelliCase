SETUP_QUERIES = [
    "CREATE CONSTRAINT person_name IF NOT EXISTS FOR (p:Person) REQUIRE p.name IS UNIQUE",
    "CREATE CONSTRAINT phone_number IF NOT EXISTS FOR (p:PhoneNumber) REQUIRE p.number IS UNIQUE",
    "CREATE CONSTRAINT fir_id IF NOT EXISTS FOR (f:FIR) REQUIRE f.fir_id IS UNIQUE",
    "CREATE INDEX location_name IF NOT EXISTS FOR (l:Location) ON (l.normalized_name)"
]
