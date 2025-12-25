import PyPDF2
import pandas as pd
from typing import Dict, List

class FileProcessor:
    def process_fir(self, file_content, filename: str) -> Dict:
        if filename.endswith('.pdf'): 
            return self._read_pdf(file_content)
        elif filename.endswith('.txt'): 
            return self._read_text(file_content)
        return {"text": "", "error": "Unsupported format"}

    def _read_pdf(self, file_content) -> Dict:
        try:
            reader = PyPDF2.PdfReader(file_content)
            text = ""
            for page in reader.pages:
                t = page.extract_text()
                if t: text += t + "\n"
            return {"text": text, "type": "pdf"}
        except Exception as e:
            return {"text": "", "error": str(e)}

    def _read_text(self, file_content) -> Dict:
        return {"text": file_content.read().decode('utf-8'), "type": "txt"}

    def process_call_logs(self, file_content) -> List[Dict]:
        try:
            df = pd.read_csv(file_content)
            # Ensure columns exist, roughly
            if 'caller' not in df.columns or 'receiver' not in df.columns:
                 raise ValueError("CSV missing caller/receiver columns")
            return df.to_dict('records')
        except Exception as e:
            return []
