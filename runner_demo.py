import asyncio
import os
from typing import List, Dict
from agent.tools import load_excel, query_data, export_to_excel, generate_pdf_report, list_loaded_data

# Google ADK Imports
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

# --- Configuration ---
# You can change the model to any supported Gemini model.
# Ensure your GOOGLE_API_KEY is set in your environment variables.
MODEL_NAME = "gemini-2.0-flash" 
APP_NAME = "python_runner_demo"

# --- Define the Agent ---
# The Agent represents the "Brain" of our application.
# It has a persona (instruction) and a set of tools it can call.
data_analyst_agent = LlmAgent(
    name="data_analyst_pro",
    model=MODEL_NAME,
    description="A professional AI Data Analyst that can load, query, and report on Excel data.",
    instruction="""
    You are a Senior Data Analyst. You help users analyze their datasets efficiently.
    
    ### Available Tools:
    1. `load_excel(file_path)`: Loads an Excel file into memory. Use this first!
    2. `query_data(dataset_id, query)`: Analyzes a specific dataset using natural language.
    3. `list_loaded_data()`: Shows what data is currently available in memory.
    4. `export_to_excel(dataset_id, filename)`: Saves a dataset to a new file.
    5. `generate_pdf_report(convo_history, report_name)`: Creates a PDF report of the session.
    
    ### Workflow Rules:
    - If the user asks about a file, try to load it first.
    - Summarize your findings after every tool call.
    - If you need a report, collect the conversation history and use `generate_pdf_report`.
    """,
    tools=[load_excel, query_data, export_to_excel, generate_pdf_report, list_loaded_data]
)

# --- The Execution Loop ---
async def run_demo():
    # 1. Initialize Services
    # The SessionService handles persistence of conversation and state.
    session_service = InMemorySessionService()
    
    # 2. Setup the Runner
    # The Runner is the "Engine" that executes the agent loop, 
    # handles tool-calling automatically, and manages the conversation flow.
    runner = Runner(
        agent=data_analyst_agent,
        app_name=APP_NAME,
        session_service=session_service
    )
    
    print(f"\n{'='*50}")
    print(f"   WELCOME TO THE ADK PYTHON RUNNER DEMO")
    print(f"{'='*50}\n")
    print(f"Model: {MODEL_NAME}")
    print(f"App: {APP_NAME}")
    print("\nType 'exit' or 'quit' to stop.")
    
    user_id = "demo_user"
    session_id = "demo_session_001"
    
    # We keep track of history for the PDF tool in this simple demo.
    # In a full ADK app, this can also be retrieved from the session state.
    local_history = []

    while True:
        user_input = input("\nUser > ").strip()
        if user_input.lower() in ["exit", "quit"]:
            break
            
        if not user_input:
            continue
            
        local_history.append({"role": "user", "text": user_input})
        
        # Wrap user input into a Content object
        # The PDF tool might need the full history, so we can inject it here if needed,
        # but the Runner handles the core conversation.
        user_content = types.Content(role='user', parts=[types.Part(text=user_input)])
        
        print("\nAgent Thinking...", end="", flush=True)
        
        # runner.run_async yields events (text chunks, tool calls, etc.)
        # It automatically loops if the agent calls a tool!
        async for event in runner.run_async(
            user_id=user_id, 
            session_id=session_id, 
            new_message=user_content
        ):
            # Check if event has text content
            if hasattr(event, 'text') and event.text:
                # We overwrite the "Thinking..." or just append
                print(f"\rAgent: {event.text}", end="\n", flush=True)
                local_history.append({"role": "assistant", "text": event.text})
            
            # You can also handle tool_call events here for custom logging
            elif hasattr(event, 'function_calls') and event.function_calls:
                for fc in event.function_calls:
                    print(f"\n[INTERNAL] Agent is calling tool: {fc.name} ...")

    print("\nDemo finished. Goodbye!")

if __name__ == "__main__":
    try:
        asyncio.run(run_demo())
    except KeyboardInterrupt:
        print("\nDemo stopped by user.")
