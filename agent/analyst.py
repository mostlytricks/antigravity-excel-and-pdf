import asyncio
import os
from typing import List, Dict
from agent.tools import load_excel, query_data, export_to_excel, generate_pdf_report, list_loaded_data

# NOTE: Using proper ADK imports. 
# In this demo environment, we assume the user has installed or will install google-adk.
try:
    from google.adk.agents import LlmAgent
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types
except ImportError:
    # Minimal mocks for demonstration if ADK is missing
    print("WARNING: google-adk not found. Providing Reference Implementation Logic.")
    class LlmAgent:
        def __init__(self, **kwargs): pass
    class Runner:
        def __init__(self, **kwargs): pass
        async def run_async(self, **kwargs): yield type('obj', (object,), {'text': 'Mock Output', 'function_calls': []})()
    class InMemorySessionService: pass
    class types:
        class Content:
            def __init__(self, role, parts): pass
        class Part:
            def __init__(self, text): pass

# --- Configuration ---
MODEL_NAME = "gemini-1.5-pro"
APP_NAME = "adk_data_analyst"

# --- Agent Definition ---
data_analyst_agent = LlmAgent(
    name="data_analyst",
    model=MODEL_NAME,
    description="An AI Data Analyst that manages Excel files and generates PDF reports.",
    instruction="""
    You are a Senior Data Analyst. Your goal is to help users understand their datasets.
    
    ### Workflow:
    1.  **Data Ingestion**: Use `load_excel` to read a file. Always summarize what you found.
    2.  **Exploration**: Use `query_data` to filter, summarize, or analyze the data.
    3.  **Memory Layer**: Use `list_loaded_data` to remember which files are in memory.
    4.  **Reporting**: 
        - If asked to export, use `export_to_excel`.
        - If asked for a "report" or "summary PDF", use `generate_pdf_report`.
    
    ### Guidelines:
    - Never hallucinate data. If you haven't loaded a file, ask the user to provide the path.
    - When generating a PDF, provide a clear filename and inform the user of the path.
    - Maintain extreme accuracy with numbers.
    """,
    tools=[load_excel, query_data, export_to_excel, generate_pdf_report, list_loaded_data]
)

# --- Execution ---
async def main():
    session_service = InMemorySessionService()
    runner = Runner(
        agent=data_analyst_agent,
        app_name=APP_NAME,
        session_service=session_service
    )
    
    print(f"--- {APP_NAME} Agent Started ---")
    
    # Example conversation flow
    user_prompts = [
        "Load the sample data from data/sales_sample.xlsx",
        "Give me a summary of the sales data.",
        "Generate a PDF report of our session called 'sales_analysis_report.pdf'"
    ]
    
    current_history = []
    
    for prompt in user_prompts:
        print(f"\nUser: {prompt}")
        current_history.append({"role": "user", "text": prompt})
        
        # In a real ADK app, the history is managed by the SessionService.
        # For the PDF tool in this demo, we'll simulate passing the history.
        # Note: If the agent calls generate_pdf_report, we'd ideally inject history there.
        
        user_content = types.Content(role='user', parts=[types.Part(text=prompt)])
        
        async for event in runner.run_async(user_id="user_123", session_id="session_456", new_message=user_content):
            if hasattr(event, 'text') and event.text:
                print(f"Agent: {event.text}")
                current_history.append({"role": "assistant", "text": event.text})

if __name__ == "__main__":
    asyncio.run(main())
