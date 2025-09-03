import httpx
from openai import OpenAI
import os
import json
from todo_service import get_tasks, add_task, update_task, delete_task
from dotenv import load_dotenv

load_dotenv()

# יצירת אובייקט client עם המפתח מה־ENV
#client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    http_client=httpx.Client(verify=False)
)


def agent(query: str):
    # הגדרת הפונקציות לממשק GPT
    functions = [
        {
            "name": "get_tasks",
            "description": "שליפת משימות קיימות, ניתן לסנן לפי סטטוס",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {"type": "string", "description": "סטטוס המשימות הרצוי"}
                },
                "required": []
            }
        },
        {
            "name": "add_task",
            "description": "הוספת משימה חדשה למערכת",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "task_type": {"type": "string"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"},
                    "status": {"type": "string"}
                },
                "required": ["title", "description", "task_type", "start_date", "end_date", "status"]
            }
        },
        {
            "name": "update_task",
            "description": "עדכון שדות במשימה קיימת",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer"},
                    "fields": {"type": "object"}
                },
                "required": ["task_id", "fields"]
            }
        },
        {
            "name": "delete_task",
            "description": "מחיקת משימה לפי ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer"}
                },
                "required": ["task_id"]
            }
        }
    ]

    # קריאה ראשונה ל־GPT כדי לקבל החלטה איזו פונקציה להפעיל
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": query}],
        functions=functions,
        function_call="auto",
    )

    message = response.choices[0].message

    if message.function_call:
        func_name = message.function_call.name
        args = json.loads(message.function_call.arguments)

        # הפעלת הפונקציה הרלוונטית
        if func_name == "get_tasks":
            result = get_tasks(status=args.get("status"))
        elif func_name == "add_task":
            result = add_task(**args)
        elif func_name == "update_task":
            result = update_task(args["task_id"], **args["fields"])
        elif func_name == "delete_task":
            result = delete_task(args["task_id"])
        else:
            result = "❌ פונקציה לא מוכרת"

        # קריאה חוזרת ל‑GPT כדי להחזיר תגובה אנושית
        followup = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "אתה עוזר אישי לניהול משימות"},
                {"role": "user", "content": query},
                {"role": "assistant", "content": f"פלט מהפונקציה: {json.dumps(result, ensure_ascii=False)}"},
            ],
        )
        return followup.choices[0].message.content

    # אם GPT לא ביקש להפעיל פונקציה, מחזירים את התגובה הישירה
    return message.content
