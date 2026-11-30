from fastapi import FastAPI

from database.connection import Base, engine
from models.job import Job
from models.project import Project
from models.tasks import Task
from models.user import User
from routes.auth import router as auth_router
from routes.project import router as project_router
from routes.task import router as task_router
from routes.health import router as health_router
from routes.urgent import router as urgent_router
app = FastAPI()

# Create database tables
Base.metadata.create_all(bind=engine)
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(project_router, prefix="/projects", tags=["projects"])
app.include_router(task_router, prefix="/projects", tags=["tasks"])
app.include_router(health_router, tags=["health"])
app.include_router(urgent_router, tags=["urgent"])


@app.get("/")
def home():
    return {"message": "API running"}



