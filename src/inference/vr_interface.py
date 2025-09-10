#!/usr/bin/env python3
"""
Government of India VR Medical Training Initiative
VR Interface for Medical Education
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Government of India VR Medical Training")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Government of India VR Medical Training",
        "version": "1.0.0"
    }

@app.post("/chat")
async def chat_with_patient(message: dict):
    """Basic chat endpoint for demo."""
    doctor_input = message.get("text", "")
    
    # Simple demo responses
    if "anxious" in message.get("persona", "").lower():
        response = f"डॉक्टर साहब, I'm very worried about what you asked: '{doctor_input}'. Is it serious?"
    elif "shy" in message.get("persona", "").lower():
        response = f"Um... about '{doctor_input}'... I'm not sure, Doctor."
    else:
        response = f"Thank you for asking about '{doctor_input}', Doctor. I'm happy to help."
    
    return {"response": response, "persona": message.get("persona", "Patient")}

if __name__ == "__main__":
    import uvicorn
    print("🎮 Starting VR Interface at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
