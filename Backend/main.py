from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
import uuid
import json
import re
import os
from dotenv import load_dotenv
from pathlib import Path

#load_dotenv()  # Load variables from .env file
#load_dotenv(r"D:\Aruna\TU Clausthal\Summer Semester 2026\9_From Transformers to LLMs - Foundations of Generative AI\Project - Agent based DSGVO Assistance\Backend\.env")
#print(f"[DEBUG] GROQ_API_KEY loaded: {os.getenv('GROQ_API_KEY')}")

# This automatically finds the folder where main.py lives, and looks for .env right next to it
load_dotenv(Path(__file__).parent / ".env")
app = FastAPI()

# --------------------------------------------------
# PATHS
# --------------------------------------------------
#persist_path = r"D:\Aruna\TU Clausthal\Summer Semester 2026\9_From Transformers to LLMs - Foundations of Generative AI\Project - Agent based DSGVO Assistance\ChromaDB"
# Get the directory where this 'main.py' file is located
base_dir = Path(__file__).parent 

# Construct the path to the ChromaDB folder dynamically
persist_path = str(base_dir / ".." / "ChromaDB")
# --------------------------------------------------
# VECTOR DB
# --------------------------------------------------
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = Chroma(
    persist_directory=persist_path,
    embedding_function=embeddings,
    collection_name="langchain"
)

# --------------------------------------------------
# LLM
# --------------------------------------------------
llm = ChatGroq(
    temperature=0,  # 0 ensures strict, deterministic responses
    groq_api_key=os.getenv("GROQ_API_KEY"),  # <--- Reads from .env
    model_name="llama-3.3-70b-versatile"
)

# --------------------------------------------------
# REQUEST MODEL
# --------------------------------------------------
class DocumentRequest(BaseModel):
    document_name: str
    purpose: str

# --------------------------------------------------
# AGENT 1: INTAKE
# --------------------------------------------------
@app.post("/request/initiate")
async def agent1_intake(request: DocumentRequest):
    if not request.document_name or not request.purpose:
        raise HTTPException(
            status_code=400,
            detail="Document name and purpose are required"
        )
    return {"message": "Purpose received. Checking legality."}

# --------------------------------------------------
# AGENT 2: QUERY REWRITER
# --------------------------------------------------
def rewrite_query(document_name: str, purpose: str):
    prompt = f"""
    You are a GDPR legal retrieval specialist.

    Document:
    {document_name}

    Purpose:
    {purpose}

    Generate ONE semantic search query that will retrieve the most relevant GDPR articles and employment-data rules.
    Return ONLY the query, no extra words.
    """
    response = llm.invoke(prompt)
    return response.content.strip()

# --------------------------------------------------
# AGENT 3: RETRIEVER
# --------------------------------------------------
def retrieve_evidence(document_name: str, purpose: str):
    query = rewrite_query(document_name, purpose)
    print(f"\n[INFO] REWRITTEN QUERY: {query}\n")

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 8}
    )

    docs = retriever.invoke(query)
    evidence = []

    for doc in docs:
        evidence.append({
            "article": doc.metadata.get("article", "unknown"),
            "source": doc.metadata.get("source", "unknown"),
            "text": doc.page_content
        })

    print("\n[INFO] RETRIEVED ARTICLES:")
    for e in evidence:
        print(f"Article {e['article']} | {e['source']}")

    return evidence

# --------------------------------------------------
# AGENT 4: DECISION MAKER (STRICT NORMALIZATION)
# --------------------------------------------------
def make_decision(document_name: str, purpose: str, evidence: list):
    evidence_text = "\n\n".join([f"Article: {e['article']}\nSource: {e['source']}\n\n{e['text']}" for e in evidence])

    # ❗ STRICT PROMPT: Forces EXACT match to the 3 allowed states
    prompt = f"""
    You are a strict GDPR compliance auditor.

    DOCUMENT:
    {document_name}

    PURPOSE:
    {purpose}

    LEGAL EVIDENCE:
    {evidence_text}

    STRICT RULES FOR OUTPUT:
    1. Use ONLY the evidence provided.
    2. Never invent articles. If the evidence doesn't support it, deny it.
    3. The 'decision' key MUST be exactly one of these THREE strings: "Allowed", "Denied", or "Undetermined".
    4. Do NOT use "Permitted", "Allowed with restrictions", or any other variations. Only "Allowed", "Denied", or "Undetermined".
    5. Confidence score must be between 0 and 100.
    6. Return ONLY a valid JSON object. No markdown, no explanation outside the JSON.

    Output JSON Format:
    {{
        "decision": "Allowed" or "Denied" or "Undetermined",
        "legal_basis": "The article number",
        "explanation": "Short German explanation",
        "confidence_score": 0
    }}
    """

    response = llm.invoke(prompt)
    raw_response = response.content
    print(f"\n[DEBUG] RAW LLM RESPONSE:\n{raw_response}\n")

    try:
        match = re.search(r"\{.*\}", raw_response, re.DOTALL)
        if not match:
            raise Exception("No JSON found in LLM response")

        result = json.loads(match.group(0))

        # ✅ NORMALIZATION LAYER: Ensure 100% compliant response
        # If LLM said "Permitted", force to "Allowed"
        # If LLM said "Undetermined", keep it
        if "decision" in result:
            if result["decision"].lower() in ["permitted", "allow", "allowed"]:
                result["decision"] = "Allowed"
            elif result["decision"].lower() in ["denied", "deny", "not allowed"]:
                result["decision"] = "Denied"
            elif result["decision"].lower() in ["undetermined", "undecided", "unknown"]:
                result["decision"] = "Undetermined"
            else:
                result["decision"] = "Undetermined"

        # Ensure confidence is an integer between 0-100
        if "confidence_score" in result:
            try:
                result["confidence_score"] = int(float(result["confidence_score"]))
                if result["confidence_score"] < 0:
                    result["confidence_score"] = 0
                if result["confidence_score"] > 100:
                    result["confidence_score"] = 100
            except:
                result["confidence_score"] = 30

        return result

    except Exception as e:
        print(f"[ERROR] Parsing error: {e}")
        return {
            "decision": "Undetermined",
            "legal_basis": "Parsing Error",
            "explanation": "Unable to parse LLM response.",
            "confidence_score": 10
        }

# --------------------------------------------------
# FULL WORKFLOW
# --------------------------------------------------
@app.post("/request/process")
async def full_workflow(request: DocumentRequest):
    await agent1_intake(request)
    evidence = retrieve_evidence(request.document_name, request.purpose)
    decision = make_decision(request.document_name, request.purpose, evidence)
    
    # Return structured JSON
    return {
        "request_id": str(uuid.uuid4()),
        "decision": decision,
        "evidence": evidence
    }