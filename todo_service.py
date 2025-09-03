from typing import List, Optional
from datetime import date

# מחסן המשימות (במקום מסד נתונים)
tasks = []
task_id_counter = 1


class Task:
    def __init__(self, title: str, description: str, task_type: str,
                 start_date: str, end_date: str, status: str):
        global task_id_counter
        self.id = task_id_counter
        task_id_counter += 1

        self.title = title
        self.description = description
        self.task_type = task_type
        self.start_date = start_date
        self.end_date = end_date
        self.status = status

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "task_type": self.task_type,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "status": self.status
        }


def get_tasks(status: Optional[str] = None) -> List[dict]:
    if status:
        return [task.to_dict() for task in tasks if task.status == status]
    return [task.to_dict() for task in tasks]


def add_task(title: str, description: str, task_type: str,
             start_date: str, end_date: str, status: str) -> dict:
    task = Task(title, description, task_type, start_date, end_date, status)
    tasks.append(task)
    return task.to_dict()


def update_task(task_id: int, **kwargs) -> Optional[dict]:
    for task in tasks:
        if task.id == task_id:
            for key, value in kwargs.items():
                if hasattr(task, key):
                    setattr(task, key, value)
            return task.to_dict()
    return None


def delete_task(task_id: int) -> bool:
    global tasks
    for task in tasks:
        if task.id == task_id:
            tasks = [t for t in tasks if t.id != task_id]
            return True
    return False
