import os
from itertools import count

from authlib.integrations.starlette_client import OAuth
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request
from starlette.middleware.sessions import SessionMiddleware

load_dotenv()

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=os.environ["SESSION_SECRET"])

oauth = OAuth()
oauth.register(
    name="github",
    client_id=os.environ["GITHUB_CLIENT_ID"],
    client_secret=os.environ["GITHUB_CLIENT_SECRET"],
    authorize_url="https://github.com/login/oauth/authorize",
    access_token_url="https://github.com/login/oauth/access_token",
    api_base_url="https://api.github.com/",
    client_kwargs={"scope": "read:user"},
)

tasks = []
ids = count(1)

def current_user(request: Request):
    user = request.session.get("user")
    if not user:
        raise HTTPException(401, "Please sign in at /login")
    return user

@app.get("/login")
async def login(request: Request):
    redirect_uri = request.url_for("auth_callback")
    return await oauth.github.authorize_redirect(request, redirect_uri)

@app.get("/auth/callback")
async def auth_callback(request: Request):
    token = await oauth.github.authorize_access_token(request)
    response = await oauth.github.get("user", token=token)
    response.raise_for_status()
    request.session["user"] = response.json()["login"]
    return {"signed_in_as": request.session["user"]}

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return {"status": "signed out"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/tasks")
def list_tasks():
    return tasks

@app.post("/tasks", status_code=201)
def add_task(title: str, user: str = Depends(current_user)):
    task = {"id": next(ids), "title": title, "owner": user}
    tasks.append(task)
    return task

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, user: str = Depends(current_user)):
    for task in tasks:
        if task["id"] == task_id and task["owner"] == user:
            tasks.remove(task)
            return
    raise HTTPException(404, "Task not found")