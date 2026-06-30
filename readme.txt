# DSGVO Purpose-Based Document Access Agent (Master's Project)

## Project Overview
An AI-driven multi-agent system that automates DSGVO compliance checks. 
It accepts a document name and a processing purpose, searches a local 
knowledge base of DSGVO articles, and returns a legal decision 
(`Allowed`, `Denied`, or `Undetermined`) with evidence and a confidence score.

## System Architecture (4 Agents)
- **Agent 1 (Intake):** Validates the user's request.
- **Agent 2 (Query Rewriter):** Uses Groq LLM to transform user input into a precise legal search query.
- **Agent 3 (Retriever):** Queries a ChromaDB vector database to find relevant DSGVO articles.
- **Agent 4 (Decision Maker):** Uses Groq LLM to analyze the law text and return a strict JSON decision.

## Tech Stack
- **Backend:** FastAPI, Python, LangChain, ChromaDB
- **LLM:** Groq (Llama 3.3 70B)
- **Frontend:** Streamlit

## Installation & Setup
1. Clone this repository.
2. Create a Python virtual environment: 
   ```bash
   python -m venv venv
   venv\Scripts\activate
3. Install dependencies
    ```bash
    pip install -r requirements.txt
4. Add a groq_api_key to Backend/main.py.
5. Build the ChromaDB vector store:
    ```bash
    cd Backend
    python embeddings.py
6. Run the Backend
    ```bash
    uvicorn main:app --reload
7. Run the frontend (in a separate terminal):
    ```bash
    streamlit run dashboard.py


Test Cases
Salary Request: "Employee Salary Report" -> "Calculate bonuses" -> Allowed
Medical Request: "Patient Records" -> "Research study" -> Denied
Unsupported Request: "Internal Memo" -> "Planning" -> Undetermined
