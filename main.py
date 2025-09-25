from fastapi import FastAPI, Response
from transcribe_file import transcribe_file
import asyncQ
from pydantic import BaseModel
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    await task_queue.start()
    yield
    await task_queue.stop()

app = FastAPI(lifespan = lifespan)

task_queue = asyncQ.AsyncTaskQueue()

class TaskRequest(BaseModel):
    file_path: str

@app.post("/api/v1/create_task",status_code=201)
async def create_task(request: TaskRequest):
    task_id = await task_queue.add_task(transcribe_file, request.file_path)
    return {"task_id": task_id}

@app.get("/api/v1/status/{task_id}", status_code=200)
def get_status(response: Response, task_id):
    status = task_queue.get_task_status(task_id)
    if not status:
        response.status_code = 400
        data = {"error": "Task not found"}
    else:
        data = status
    return data