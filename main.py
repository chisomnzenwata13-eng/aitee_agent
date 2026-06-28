import os
import json
import re
from pathlib import Path
from dotenv import load_dotenv

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from langchain_core.chat_history import InMemoryChatMessageHistory

import chromadb
from sentence_transformers import SentenceTransformer


# =========================
# ENV
# =========================
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("Missing GOOGLE_API_KEY")


# =========================
# APP
# =========================
app = FastAPI(title="DeepAgent Lite", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# LLM (USE CHEAPER MODEL)
# =========================
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    google_api_key=GOOGLE_API_KEY,
    temperature=0
)


# =========================
# MEMORY
# =========================
store = {}

def get_history(session_id: str):
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]


# =========================
# EMBEDDINGS + CHROMA
# =========================
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection("skills")


# =========================
# LOAD SKILLS (RAG)
# =========================
def load_skills(folder="skills"):
    path = Path(folder)
    if not path.exists():
        return

    doc_id = 0

    for file in path.glob("*.md"):
        text = file.read_text(encoding="utf-8")
        chunks = text.split("\n\n")

        for chunk in chunks:
            chunk = chunk.strip()

            if len(chunk) > 30:
                vec = embedding_model.encode(chunk).tolist()

                collection.add(
                    ids=[f"doc_{doc_id}"],
                    embeddings=[vec],
                    documents=[chunk]
                )
                doc_id += 1


load_skills()


# =========================
# RAG SEARCH
# =========================
def rag_search(query: str, k=3):
    q_vec = embedding_model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[q_vec],
        n_results=k
    )

    return results.get("documents", [[]])[0]


# =========================
# TOOLS
# =========================
from tools.websearch import websearch
from tools.email import email_writer
from tools.funding import grant_search
from tools.save import save_file
from tools.scholar import scholar_search


def execute_tool(tool: str, args: dict, query: str):
    try:
        if tool == "rag":
            return rag_search(query)

        elif tool == "websearch":
            return websearch(**args)

        elif tool == "email_writer":
            return email_writer(**args)

        elif tool == "grant_search":
            return grant_search(**args)

        elif tool == "save_file":
            return save_file(**args)

        elif tool == "scholar_search":
            return scholar_search(**args)

        return None

    except Exception as e:
        return {"error": str(e)}


# =========================
# SAFE JSON PARSER
# =========================
def safe_json_parse(text: str):
    try:
        return json.loads(text)
    except Exception:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                pass

    return {
        "tool": "none",
        "args": {},
        "answer": ""
    }


# =========================
# REQUEST MODEL
# =========================
class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


# =========================
# MAIN CHAT ENDPOINT (OPTIMIZED)
# =========================
@app.post("/chat")
def chat(req: ChatRequest):
    try:
        history = get_history(req.session_id)

        # =========================
        # SINGLE LLM CALL (ROUTER + ANSWER)
        # =========================
        prompt = f"""
You are a smart AI agent.

Return ONLY valid JSON.

You may choose a tool OR answer directly.

TOOLS:
- websearch
- email_writer
- grant_search
- save_file
- scholar_search
- rag
- none

FORMAT:
{{
  "tool": "tool_name",
  "args": {{}},
  "answer": "final answer if no tool needed"
}}

User:
{req.message}
"""

        raw = llm.invoke([HumanMessage(content=prompt)]).content
        decision = safe_json_parse(raw)

        tool = decision.get("tool", "none")
        args = decision.get("args", {})
        answer = decision.get("answer", "")

        context = []

        # =========================
        # TOOL EXECUTION (ONLY IF NEEDED)
        # =========================
        if tool != "none":
            print(f"[TOOL] {tool}")

            result = execute_tool(tool, args, req.message)
            context.append({tool: result})

            # SECOND LLM CALL ONLY WHEN TOOL USED
            final_prompt = f"""
You are a helpful assistant.

Question:
{req.message}

Tool output:
{context}

Give a clear final answer.
"""

            final = llm.invoke([HumanMessage(content=final_prompt)]).content

        else:
            final = answer or "I couldn't understand your request."

        # =========================
        # MEMORY
        # =========================
        history.add_user_message(req.message)
        history.add_ai_message(final)

        return {
            "success": True,
            "response": final,
            "context_used": context
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# =========================
# HEALTH CHECK
# =========================
@app.get("/")
def home():
    return {
        "status": "DeepAgent Lite Running",
        "llm_calls": "1-2 per request",
        "features": [
            "Tool routing",
            "RAG (ChromaDB)",
            "Memory",
            "Low-cost agent design"
        ]
    }