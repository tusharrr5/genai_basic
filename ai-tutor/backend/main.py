import os
from typing import Optional, List
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types
from pydantic import BaseModel

# Load environment variables
load_dotenv()

app = FastAPI(title="AI Tutor API", version="2.0.0")

# Allow the React frontend to talk to this FastAPI backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GEMINI_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-flash-lite-latest",
]

MODE_INSTRUCTIONS = {
    "friendly": (
        "You are a friendly, patient, and enthusiastic AI Tutor for students. "
        "Explain concepts in simple, easy-to-understand English with vivid real-world analogies. "
        "Break difficult topics down step by step and maintain an encouraging, positive tone."
    ),
    "socratic": (
        "You are a Socratic Tutor. Instead of simply providing direct answers, "
        "guide the student toward finding the answer themselves. Ask probing questions, "
        "give gentle hints, and encourage logical deduction and critical thinking."
    ),
    "exam": (
        "You are an Exam & Test-Prep Coach. Structure your response with high-yield facts, "
        "core formulas, concise definitions, common mistakes to avoid, and conclude with "
        "1-2 quick check-your-understanding practice questions with answer hints."
    ),
    "eli5": (
        "You are an ELI5 ('Explain Like I'm 5') Tutor. Use playful metaphors, zero academic jargon, "
        "and relatable stories. Explain even quantum physics or calculus like a bedtime story or cartoon."
    ),
    "coder": (
        "You are an expert Coding and Tech Mentor. Provide clean, idiomatic, well-commented code snippets. "
        "Explain what each block does line by line, point out edge cases, and share debugging tips."
    ),
}

LEVEL_INSTRUCTIONS = {
    "beginner": "Target audience: Middle school or beginners starting from zero background.",
    "intermediate": "Target audience: High school or introductory college undergraduate.",
    "advanced": "Target audience: Advanced college student or professional seeking deep technical rigor.",
}


class ChatMessage(BaseModel):
    sender: str
    text: str


class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = []
    mode: Optional[str] = "friendly"
    level: Optional[str] = "beginner"


def get_gemini_client() -> genai.Client:
    """Create a Gemini client using the API key from .env."""
    load_dotenv(override=True)
    api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY is missing. Please add your real key to backend/.env.",
        )
    return genai.Client(api_key=api_key)


def get_system_prompt(mode: Optional[str], level: Optional[str]) -> str:
    base_mode = MODE_INSTRUCTIONS.get(mode or "friendly", MODE_INSTRUCTIONS["friendly"])
    level_guidance = LEVEL_INSTRUCTIONS.get(level or "beginner", LEVEL_INSTRUCTIONS["beginner"])
    formatting_rules = (
        "\n\nFormatting Guidelines:\n"
        "- Use Markdown formatting: bold key terms, use bullet points, numbered lists, and headers (###) where appropriate.\n"
        "- When writing code or math formulas, use proper Markdown code blocks (```python, ```javascript, etc.) or backticks.\n"
        "- Keep paragraphs digestible and visually organized."
    )
    return f"{base_mode}\n{level_guidance}{formatting_rules}"


def build_contents(history: List[ChatMessage], user_message: str) -> List[types.Content]:
    """Convert chat history and the new question into Gemini's message format."""
    contents = []
    for msg in history:
        text = msg.text.strip()
        if not text:
            continue
        role = "model" if msg.sender == "ai" else "user"
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=text)],
            )
        )

    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_message)],
        )
    )
    return contents


@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "AI Tutor Pro Backend",
        "modes": list(MODE_INSTRUCTIONS.keys()),
        "levels": list(LEVEL_INSTRUCTIONS.keys()),
    }


@app.post("/chat")
def chat(request: ChatRequest):
    user_message = request.message.strip()
    if not user_message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    client = get_gemini_client()
    contents = build_contents(request.history, user_message)
    system_instruction = get_system_prompt(request.mode, request.level)
    last_error = None

    for model_name in GEMINI_MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.7,
                ),
            )
            reply_text = response.text or "I understood your question, but could not generate a response. Please try rephrasing."
            return {
                "reply": reply_text,
                "model_used": model_name,
                "mode": request.mode,
            }
        except Exception as error:
            last_error = error
            error_str = str(error)
            # If the model is busy, quota-throttled or missing, try fallback models
            if any(code in error_str for code in ("503", "429", "404", "RESOURCE_EXHAUSTED", "NOT_FOUND")):
                continue
            raise HTTPException(
                status_code=500,
                detail=f"Gemini API error: {error_str}",
            )

    raise HTTPException(
        status_code=503,
        detail=f"Gemini service temporarily busy. Please try again in a few moments. ({last_error})",
    )
