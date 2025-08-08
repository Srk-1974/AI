import queue
import threading
import time
import requests

# MODEL SETTINGS
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"  # Try qwen, llama3, phi, gemma etc.

class BaseAgent:
    def __init__(self, name):
        self.name = name
        self.inbox = queue.Queue()

    def send_message(self, recipient, message):
        recipient.inbox.put(message)

    def receive_message(self):
        if not self.inbox.empty():
            return self.inbox.get()
        return None

    def __str__(self):
        return self.name


class ManagerAgent(BaseAgent):
    def __init__(self, name, workers):
        super().__init__(name)
        self.workers = workers
        self.tasks = []
        self.task_id_counter = 0

    def create_task(self, description):
        task = {"id": self.task_id_counter, "description": description, "status": "pending"}
        self.tasks.append(task)
        self.task_id_counter += 1
        return task

    def assign_task(self, task, worker):
        print(f"[{self.name}] Assigning task {task['id']} to {worker.name}")
        self.send_message(worker, {"type": "task", "task": task})

    def run(self):
        # Create some tasks
        tasks_to_create = ["transcribe_audio", "summarize_text", "translate_text", "analyze_image", "generate_report"]
        for task_desc in tasks_to_create:
            self.create_task(task_desc)

        # Assign tasks to workers
        for i, task in enumerate(self.tasks):
            worker = self.workers[i % len(self.workers)]
            self.assign_task(task, worker)

        # Wait for results
        completed_tasks = 0
        while completed_tasks < len(self.tasks):
            message = self.receive_message()
            if message and message["type"] == "update":
                task = message["task"]
                print(f"[{self.name}] Received update for task {task['id']} from {message['from']}: {task['status']}")
                if task["status"] == "completed":
                    completed_tasks += 1
            time.sleep(1)


class WorkerAgent(BaseAgent):
    def __init__(self, name, manager):
        super().__init__(name)
        self.manager = manager

    def run(self):
        while True:
            message = self.receive_message()
            if message and message["type"] == "task":
                task = message["task"]
                print(f"[{self.name}] Received task {task['id']}: {task['description']}")

                # Simulate task processing
                time.sleep(2)

                # Call Ollama for a response
                prompt = f"Perform the following task: {task['description']}"
                try:
                    response = requests.post(
                        OLLAMA_URL,
                        json={"model": MODEL_NAME, "prompt": prompt},
                    )
                    response.raise_for_status()  # Raise an exception for bad status codes
                    task["status"] = "completed"
                    task["result"] = response.json()
                except requests.exceptions.RequestException as e:
                    task["status"] = "failed"
                    task["result"] = str(e)

                self.send_message(self.manager, {"type": "update", "from": self.name, "task": task})
            time.sleep(1)


if __name__ == "__main__":
    # Create agents
    worker1 = WorkerAgent("Worker1", None)
    worker2 = WorkerAgent("Worker2", None)
    worker3 = WorkerAgent("Worker3", None)

    workers = [worker1, worker2, worker3]
    manager = ManagerAgent("Manager", workers)

    # Set manager for workers
    worker1.manager = manager
    worker2.manager = manager
    worker3.manager = manager

    # Start worker threads
    for worker in workers:
        threading.Thread(target=worker.run, daemon=True).start()

    # Start manager
    manager.run()
