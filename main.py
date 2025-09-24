from fastapi import FastAPI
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
 
# 1. Создание задачи транскрибации
# POST /api/v1/create_task
# Content-Type: application/json
#	Принимает путь к файлу (в рамках тестового задания допускается передавать абсолютный путь к файлу записи)
#	Создает задачу и добавляет её в очередь
#	Возвращает идентификатор созданной задачи - как проверить уникальность идентификатора?

# 2.Проверка статуса задачи
# GET /api/v1/status/<task_id>
#	Возвращает текущий статус задачи (PENDING, IN_PROGRESS, COMPLETED)
#	Обработку ошибок реализуем по желанию

#def __init__(self, task_queue: AsyncTaskQueue):
#        self.task_queue = task_queue
#    
#    async def create_task(self, task_func, *args):
#        task_id = await self.task_queue.add_task(task_func, *args)
#        return {"task_id": task_id}
#    
#    def get_task_status(self, task_id: str):
#        status = self.task_queue.get_task_status(task_id)
#        if not status:
#            return {"error": "Task not found"}, 404
#        return status

task_queue = asyncQ.AsyncTaskQueue()

class TaskRequest(BaseModel):
    file_path: str

@app.post("/api/v1/create_task")
async def create_task(request: TaskRequest):
    task_id = await task_queue.add_task(transcribe_file, request.file_path)
    return {"task_id": task_id}

@app.get("/api/v1/status/{task_id}")
def get_status(task_id):
    status = task_queue.get_task_status(task_id)
    if not status:
        data = {"error": "Task not found"}
    else:
        data = {"status":status}
    return data