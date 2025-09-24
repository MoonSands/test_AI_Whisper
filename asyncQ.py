import asyncio
import uuid
from enum import Enum
from typing import Dict, Any

class TaskStatus(Enum):
    PENDING     = "pending"
    IN_PROGRESS = "in progress"
    COMPLETED   = "completed"


class AsyncTaskQueue:
    def __init__(self):
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self.queue = asyncio.Queue()
        self.is_running = False
        self._worker_task = None

    async def add_task(self, task_func, *args):
        task_id = str(uuid.uuid4())
        
        self.tasks[task_id] = {
            'id': task_id,
            'status': TaskStatus.PENDING,
            'function': task_func,
            'args': args,
            'result': None,
            'error': None
        }
        
        await self.queue.put(task_id)
        return task_id

    def get_task_status(self, task_id):
        if task_id not in self.tasks:
            return None
        
        task = self.tasks[task_id].copy()
        task.pop('function', None)
        task.pop('args', None)
        
        return task

    async def _worker(self):
        while self.is_running or not self.queue.empty():
            try:
                task_id = await asyncio.wait_for(self.queue.get(),timeout=60)
                
                task = self.tasks[task_id]
                task['status'] = TaskStatus.IN_PROGRESS
                
                try:
                    result = await task['function'](*task['args'])
                    
                    task['status'] = TaskStatus.COMPLETED
                    task['result'] = result
                    
                except Exception as e:
                    task['error'] = str(e)
                
                finally:
                    self.queue.task_done()       
            except asyncio.TimeoutError:
                continue

    async def start(self):
        if not self.is_running:
            self.is_running = True
            self._worker_task = asyncio.create_task(self._worker())

    async def stop(self):
        self.is_running = False
        if self._worker_task:
            await self._worker_task
            self._worker_task = None

