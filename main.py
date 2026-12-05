from fastapi import FastAPI, HTTPException

app = FastAPI()
tasks = []

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/tasks")
def list_tasks():
    return tasks

@app.post("/tasks", status_code=201)
def add_task(title: str):
    task = {"id": len(tasks) + 1, "title": title}
    tasks.append(task)
    return task

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return
    raise HTTPException(status_code=404, detail="Task not found")