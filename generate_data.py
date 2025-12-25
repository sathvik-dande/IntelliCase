import os
import csv
from fpdf import FPDF

# Ensure directories exist
os.makedirs("data/sample_firs", exist_ok=True)
os.makedirs("data/sample_calls", exist_ok=True)

# --- THE STORY ---
# FIR 1: Robbery involving "Ravi Kumar" & "White Swift" (TS09 EH 5555)
# FIR 2: Hit-and-run witnessed with SAME "White Swift"
# FIR 3: Drug bust of "Suresh Reddy"
# CALL LOGS: Ravi (FIR 1) called Suresh (FIR 3) multiple times

firs = [
    {
        "filename": "FIR_2024_001_Robbery.pdf",
        "content": """
        FIRST INFORMATION REPORT
        ------------------------
        FIR No: 2024/001
        Date: 2024-01-15
        Station: Banjara Hills PS
        
        Complainant: Mr. Rajesh Koothrappali
        Incident: Robbery at Electronics Store.
        
        Details:
        On the night of Jan 14th, two individuals entered the store. 
        One suspect was identified as Ravi Kumar (Ph: +91-9848022338).
        They were seen escaping in a White Swift car, bearing license plate TS09 EH 5555.
        The suspect threatened the staff and looted cash worth Rs. 50,000.
        """
    },
    {
        "filename": "FIR_2024_002_HitRun.pdf",
        "content": """
        FIRST INFORMATION REPORT
        ------------------------
        FIR No: 2024/002
        Date: 2024-01-16
        Station: Jubilee Hills PS
        
        Incident: Hit and Run Case.
        
        Details:
        A pedestrian was hit by a speeding vehicle near the checkpost.
        Witnesses describe the vehicle as a White Swift with partial plate "5555".
        The driver fled the scene immediately towards Hi-Tech City.
        Local CCTV footage is being analyzed.
        """
    },
    {
        "filename": "FIR_2024_003_DrugBust.pdf",
        "content": """
        FIRST INFORMATION REPORT
        ------------------------
        FIR No: 2024/003
        Date: 2024-01-18
        Station: Madhapur PS
        
        Incident: Illegal Substance Seizure.
        
        Details:
        During a routine check, Police apprehended one Suresh Reddy (Ph: 9988776655).
        He was found in possession of 50g of unidentified substance.
        Suspect claims he was just delivering a package for a friend.
        Phone seized for analysis.
        """
    }
]

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'POLICE DEPARTMENT - OFFICIAL REPORT', 0, 1, 'C')
        self.ln(10)

print("Generating FIR PDFs...")
for fir in firs:
    pdf = PDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, fir["content"])
    output_path = f"data/sample_firs/{fir['filename']}"
    pdf.output(output_path)
    print(f"Created: {output_path}")

# --- GENERATE CALL LOGS ---
# Ravi (FIR 1) calls Suresh (FIR 3)
call_data = [
    ["caller", "receiver", "timestamp", "duration"],
    ["9848022338", "9988776655", "2024-01-14 23:30:00", "120"], 
    ["9988776655", "9848022338", "2024-01-15 09:00:00", "45"],
    ["9848022338", "9988776655", "2024-01-15 14:15:00", "300"],
    ["7777777777", "9848022338", "2024-01-16 10:00:00", "60"], 
    ["9988776655", "8888888888", "2024-01-18 08:30:00", "10"],
]

print("\nGenerating Call Logs...")
csv_path = "data/sample_calls/suspect_logs.csv"
with open(csv_path, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerows(call_data)
print(f"Created: {csv_path}")
