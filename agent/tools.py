import pandas as pd
import os
from fpdf import FPDF
from typing import Dict, Any, List
import json

# --- Simple In-Memory Layer ---
# In a production ADK app, this would be managed via session.state or a database.
_DATA_MEMORY: Dict[str, pd.DataFrame] = {}

def load_excel(file_path: str) -> str:
    """
    Loads an Excel file into the memory layer.
    Returns a summary of columns and row count.
    """
    print(f"\n[TOOL] Loading Excel: {file_path}...")
    if not os.path.exists(file_path):
        return f"Error: File {file_path} not found."
    
    try:
        df = pd.read_excel(file_path)
        file_name = os.path.basename(file_path).replace(".", "_")
        _DATA_MEMORY[file_name] = df
        
        summary = {
            "file_id": file_name,
            "rows": len(df),
            "columns": list(df.columns),
            "sample": df.head(3).to_dict(orient="records")
        }
        return f"Successfully loaded '{file_name}'. Data Summary:\n{json.dumps(summary, indent=2)}"
    except Exception as e:
        return f"Error loading Excel: {str(e)}"

def list_loaded_data() -> str:
    """
    Lists all datasets currently in memory.
    """
    if not _DATA_MEMORY:
        return "No data loaded in memory."
    return f"Datasets in memory: {list(_DATA_MEMORY.keys())}"

def query_data(dataset_id: str, natural_language_query: str) -> str:
    """
    Performs data analysis on a loaded dataset.
    This tool simulates an LLM-powered query by running basic descriptive stats 
    or filtered views based on the query.
    """
    print(f"\n[TOOL] Querying dataset '{dataset_id}' for: '{natural_language_query}'...")
    if dataset_id not in _DATA_MEMORY:
        return f"Error: Dataset '{dataset_id}' not found in memory."
    
    df = _DATA_MEMORY[dataset_id]
    
    # Simple logic for common queries (In real app, use LLM to generate pandas code)
    query_lower = natural_language_query.lower()
    
    try:
        if "summary" in query_lower or "stats" in query_lower:
            return df.describe().to_string()
        elif "top" in query_lower:
            return df.head(5).to_string()
        elif "columns" in query_lower:
            return f"Columns: {list(df.columns)}"
        else:
            # Fallback to a preview
            return f"Result for '{natural_language_query}':\n{df.head(10).to_string()}"
    except Exception as e:
        return f"Error executing query: {str(e)}"

def export_to_excel(dataset_id: str, filename: str) -> str:
    """
    Exports a modified dataset back to an Excel file in the 'data' directory.
    """
    print(f"\n[TOOL] Exporting '{dataset_id}' to {filename}...")
    if dataset_id not in _DATA_MEMORY:
        return f"Error: Dataset '{dataset_id}' not found."
    
    os.makedirs("data", exist_ok=True)
    output_path = os.path.join("data", filename)
    
    try:
        _DATA_MEMORY[dataset_id].to_excel(output_path, index=False)
        return f"Dataset saved successfully to {output_path}"
    except Exception as e:
        return f"Error saving file: {str(e)}"

def generate_pdf_report(convo_history: List[Dict[str, str]], report_name: str) -> str:
    """
    Generates a PDF report containing the conversation history and memory status.
    """
    print(f"\n[TOOL] Generating PDF Report: {report_name}...")
    os.makedirs("exports", exist_ok=True)
    if not report_name.endswith(".pdf"):
        report_name += ".pdf"
    
    output_path = os.path.join("exports", report_name)
    
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="ADK Data Analyst Report", ln=True, align='C')
        pdf.ln(10)
        
        # Data Status
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="Data Memory Status:", ln=True)
        pdf.set_font("Arial", size=10)
        if _DATA_MEMORY:
            for key in _DATA_MEMORY:
                pdf.cell(200, 10, txt=f"- {key}: {_DATA_MEMORY[key].shape[0]} rows", ln=True)
        else:
            pdf.cell(200, 10, txt="No data loaded during this session.", ln=True)
        
        pdf.ln(10)
        
        # Convo History
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="Conversation History:", ln=True)
        pdf.set_font("Arial", size=10)
        
        for msg in convo_history:
            role = msg.get("role", "unknown").upper()
            text = msg.get("text", "")
            # Clean text for PDF (fpdf2 likes latin-1 or specific fonts, keeping it simple here)
            text = text.encode('ascii', 'ignore').decode('ascii')
            pdf.multi_cell(0, 10, txt=f"[{role}]: {text}")
            pdf.ln(2)
            
        pdf.output(output_path)
        return f"PDF Report successfully generated at: {output_path}"
    except Exception as e:
        return f"Error generating PDF: {str(e)}"
