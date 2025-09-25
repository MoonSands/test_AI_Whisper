import asyncio
import uuid
from enum import Enum

class TaskStatus(Enum):
    PENDING     = "pending"
    IN_PROGRESS = "in progress"
    COMPLETED   = "completed"


class AsyncTaskQueue:
    def __init__(self):
        self.tasks = []
        self.queue = asyncio.Queue()
        self.is_running = False
        self._worker_task = None

    async def add_task(self, task_func, *args):
        task_id = str(uuid.uuid4())
        
        new_task = {
            'id': task_id,
            'status': TaskStatus.PENDING,
            'function': task_func,
            'args': args,
            'result': None,
            'error': None
        }
        
        self.tasks.append(new_task)
        await self.queue.put(task_id)
        return task_id

    def get_task_status(self, task_id):
        task = self._find_task_by_id(task_id)
        if not task:
            return None
        
        task_copy = task.copy()
        task_copy.pop('function', None)
        task_copy.pop('args', None)

        task_copy['position'] = self._get_queue_position(task_id)
        
        return task_copy

    async def _worker(self):
        while self.is_running or not self.queue.empty():
            try:
                task_id = await asyncio.wait_for(self.queue.get(),timeout=60)
                
                task = self._find_task_by_id(task_id)
                if not task:
                    self.queue.task_done()
                    continue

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

    def _find_task_by_id(self, task_id):
        for task in self.tasks:
            if task['id'] == task_id:
                return task
        return None
    
    def _get_queue_position(self, task_id):
        queue_tasks = []
        for task in self.tasks:
            if task['status'] in [TaskStatus.PENDING, TaskStatus.IN_PROGRESS]:
                queue_tasks.append(task['id'])
        
        if task_id in queue_tasks:
            return queue_tasks.index(task_id) + 1
                
        return 0
