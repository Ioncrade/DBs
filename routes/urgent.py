from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends, status
from sqlalchemy.orm import Session

from database.connection import get_db
from dependencies.auth import get_current_user
from models.project import Project
from models.tasks import Task
from models.user import User
from schemas.task import TaskCreate
from worker.jobqueue import accept_task, get_job, process_task

router = APIRouter()

@router.post("/urgent",status_code=status.HTTP_202_ACCEPTED)
def workercall(
    project_id: int,
    payload: TaskCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.get(Project,project_id)
    
    if project is None:
        raise HTTPException(status_code=404,detail="Project does not exist ")
    
    if project.owner_id != current_user.id:
        raise HTTPException(status_code= 403 , detail="You cannot add tasks to this project")
    
    assignee =db.get(User , payload.assignee_id)
    
    if assignee is None:
        raise HTTPException(status_code=404,detail="Assignee Not Found")
    
    task = Task(
        project_id= project.id,
        title = payload.title,
        created_by_id=current_user.id,
        assignee_id=assignee.id,
        status="Queued",
        due_at = payload.due_at,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    queued_job = accept_task(
        task_id=task.id,
        project_id=project.id,
        title=task.title,
        assignee_id=assignee.id,
        created_by_id=current_user.id,
        due_at=task.due_at,
    )

    background_tasks.add_task(process_task, queued_job["job_id"])

    return {
        "message": "Job is in queue",
        "job": queued_job,
    }


@router.get("/urgent/jobs/{job_id}")
def job_status(
    job_id: str,
    current_user: User = Depends(get_current_user),
):
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    if current_user.id not in (job["created_by_id"], job["assignee_id"]):
        raise HTTPException(status_code=403, detail="Not allowed to view this job")

    return {
        "message": job["message"],
        "job": job,
    }

