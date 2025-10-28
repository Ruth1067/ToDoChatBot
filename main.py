#
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from starlette.middleware.cors import CORSMiddleware
import traceback

from agent_service import agent

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

class Message(BaseModel):
    message: str

@app.post("/api/chat")
async def chat(message: Message):
    try:
        print(f"Received message: {message.message}")  # לוג קלט
        response = agent(message.message)
        print(f"Agent response: {response}")  # לוג פלט
        return {"response": response}
    except Exception as e:
        print("Error in /api/chat:")
        traceback.print_exc()  # מדפיס את ה־stacktrace המלא לטרמינל
        raise HTTPException(status_code=500, detail=str(e))
