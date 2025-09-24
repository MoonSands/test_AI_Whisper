from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder 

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

@app.post("/api/v1/create_task")
def create_task():
    #Сделать добавление в очередь
    data = {"task_id": "1"}
    json_data = jsonable_encoder(data)
    return JSONResponse(content=json_data)

@app.get("/api/v1/status/{task_id}")
def get_status(task_id):
    data = {"status":"IN_PROGRESS"}
    json_data = jsonable_encoder(data)
    return JSONResponse(content=json_data)