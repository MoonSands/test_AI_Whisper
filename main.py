from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder 
from transcribe_file import transcribe_file
import asyncQ


app = FastAPI()
 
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

@app.post("/api/v1/create_task")
async def create_task(file_path):
    task_id = await task_queue.add_task(transcribe_file, file_path)
    data = {"task_id": task_id}
    json_data = jsonable_encoder(data)
    return JSONResponse(content=json_data)

@app.get("/api/v1/status/{task_id}")
def get_status(task_id):
    status = task_queue.get_task_status(task_id)
    if not status:
        data = {"error": "Task not found"}
    else:
        data = {"status":status}
    json_data = jsonable_encoder(data)
    return JSONResponse(content=json_data)