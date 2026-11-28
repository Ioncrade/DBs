
from fastapi import HTTPException
from sqlalchemy.orm import Session

from models.job import Job
from models.project import Project
from models.tasks import Task
from models.user import User
from schemas.task import TaskCreate


def create_task(db:Session,project_id:int,payload:TaskCreate,current_user:User)->Task:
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
        due_at = payload.due_at,
    )

    try:
        db.add(task)
        db.flush()

        email_job = Job(
            job_type = "email.task_assigned",
            payload={
                "task_id":task.id,
                "assignee_id":assignee.id,
                "assigned_id":current_user.id,
            },
        )

        realtime_job = Job(
            job_type="realtime.task_created",
            payload={
                "task_id": task.id,
                "project_id": project.id,
                "assignee_id": assignee.id,
            },
        )

        db.add_all([email_job,realtime_job])
        db.commit()
        db.refresh(task)
        return task
    except Exception:
        db.rollback()
        raise
        

