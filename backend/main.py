import os
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="MBTI API", description="API for MBTI Questionnaire")

# Allow CORS for local development (Frontend access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
RESULTS_FILE = os.path.join(os.path.dirname(__file__), "..", "mbti_results.json")

def load_json(filename):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        return None
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

# Models
class TestType(BaseModel):
    question_count: int
    filename: str
    description: dict

class Question(BaseModel):
    id: int
    text: str
    options: List[str]
    dimension: str

class Answer(BaseModel):
    question_id: int
    choice: int # 0 or 1

class Submission(BaseModel):
    test_type: str # e.g., 'questions_28.json'
    answers: List[Answer]

class Result(BaseModel):
    mbti_type: str
    name: str
    description: str

# Endpoints
@app.get("/api/tests", response_model=List[TestType])
async def get_tests():
    registry = load_json("question_registry.json")
    if not registry:
        raise HTTPException(status_code=404, detail="Registry not found")
    return registry["available_tests"]

@app.get("/api/questions/{filename}", response_model=List[Question])
async def get_questions(filename: str, lang: str = "zh"):
    data = load_json(filename)
    if not data:
        raise HTTPException(status_code=404, detail="Test not found")
    
    questions = []
    for q in data["MBTI_questions"]:
        questions.append({
            "id": q["id"],
            "text": q["question"].get(lang, q["question"]["en"]),
            "options": q["options"].get(lang, q["options"]["en"]),
            "dimension": q["dimension"]
        })
    return questions

@app.post("/api/submit", response_model=Result)
async def submit_answers(submission: Submission):
    test_data = load_json(submission.test_type)
    if not test_data:
        raise HTTPException(status_code=404, detail="Test type not found")
    
    # Initialize scores
    scores = {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0}
    
    # Simple scoring logic: 
    # Option 0 -> First letter of dimension
    # Option 1 -> Second letter of dimension
    for ans in submission.answers:
        # Find the question dimension
        question = next((q for q in test_data["MBTI_questions"] if q["id"] == ans.question_id), None)
        if not question:
            continue
        
        dim = question["dimension"] # e.g., "EI"
        if ans.choice == 0:
            scores[dim[0]] += 1
        elif ans.choice == 1:
            scores[dim[1]] += 1

    # Determine MBTI type
    mbti = ""
    mbti += "E" if scores["E"] >= scores["I"] else "I"
    mbti += "S" if scores["S"] >= scores["N"] else "N"
    mbti += "T" if scores["T"] >= scores["F"] else "F"
    mbti += "J" if scores["J"] >= scores["P"] else "P"

    # Get description (fallback if mbti_results.json is incomplete)
    results_data = {}
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
            try:
                results_data = json.load(f)
            except:
                pass
    
    res = results_data.get(mbti, {
        "name": mbti,
        "desc": f"You are an {mbti}. Detailed descriptions coming soon."
    })

    return {
        "mbti_type": mbti,
        "name": res.get("name", mbti),
        "description": res.get("desc", res.get("description", ""))
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)