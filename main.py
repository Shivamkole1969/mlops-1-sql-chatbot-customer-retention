from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import pandas as pd
import pickle
import json
import requests
import os

app = FastAPI(title="SQL Chatbot & Customer Retention ML", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

# Supplied API Keys for fallback (Read from Env to avoid GitHub Secrets Block)
FALLBACK_KEYS = [
    os.environ.get("GROQ_API_KEY_1", ""),
    os.environ.get("GROQ_API_KEY_2", "")
]
FALLBACK_KEYS = [k for k in FALLBACK_KEYS if k]

class PredictRequest(BaseModel):
    age: int
    tenure_months: int
    balance: float
    support_calls: int

class QueryRequest(BaseModel):
    query: str
    api_key: str = None

def get_schema():
    try:
        conn = sqlite3.connect('telecom.db')
        cur = conn.cursor()
        cur.execute("PRAGMA table_info(customers);")
        rows = cur.fetchall()
        schema = ", ".join([f"{row[1]} ({row[2]})" for row in rows])
        conn.close()
        return f"Table: customers. Columns: {schema}"
    except:
        return "Schema unavailable"

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    with open("static/index.html", "r") as f:
        return f.read()

@app.post("/api/predict")
async def predict_churn(req: PredictRequest):
    try:
        with open("xgboost_retention_model.pkl", "rb") as f:
            model = pickle.load(f)
        input_df = pd.DataFrame([req.dict()])
        prob = model.predict_proba(input_df)[0][1]
        
        return {
            "churn_probability": round(prob, 4),
            "is_high_risk": bool(prob > 0.5)
        }
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Model file not found. Run data_setup.py first.")

@app.post("/api/query")
async def run_query(req: QueryRequest):
    api_key = req.api_key if req.api_key else (FALLBACK_KEYS[0] if FALLBACK_KEYS else "")
    if not api_key:
        return {"error": "Missing API Key. Provide one or set GROQ_API_KEY environment variables."}
    
    schema = get_schema()
    
    # We simulate LangChain SQL Agent behavior via direct LLM call
    system_prompt = f"""You are a brilliant SQL data analyst. You have access to a SQLite database.
    Your job is to read the user's natural language question and write EXACTLY a JSON response containing 'sql_query' and a friendly 'explanation'. Do not include markdown ticks.
    {schema}
    """
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": req.query}
    ]

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": "llama3-8b-8192", "messages": messages, "temperature": 0.1}
        )
        
        if response.status_code != 200:
            return {"error": response.text}

        llm_reply = response.json()['choices'][0]['message']['content']
        # Extract JSON
        clean_reply = llm_reply.replace('```json', '').replace('```', '')
        parsed = json.loads(clean_reply)
        sql = parsed.get("sql_query", "")
        
        # Execute query formatting
        results = []
        try:
            conn = sqlite3.connect('telecom.db')
            df = pd.read_sql(sql, conn)
            # Limit results for the UI
            df = df.head(10)
            results = df.to_dict(orient="records")
            conn.close()
        except Exception as e:
            results = [{"Error executing SQL": str(e)}]

        return {
            "generated_sql": sql,
            "explanation": parsed.get("explanation", ""),
            "data": results
        }
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
