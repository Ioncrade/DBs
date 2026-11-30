from datetime import datetime,timezone
from typing import Any
from uuid import uuid4

from database.connection import SessionLocal
from models.tasks import Task


inbound_job: list[dict[str, Any]] = []


def accept_task(task_id: int,project_id: int,title: str,assignee_id: int,created_by_id: int,due_at: datetime | None = None,) -> dict[str, Any]:
    job = {
        "job_id": str(uuid4()),
        "task_id": task_id,
        "project_id": project_id,
        "title": title,
        "assignee_id": assignee_id,
        "created_by_id": created_by_id,
        "due_at": due_at.isoformat() if due_at else None,
        "status": "queued",
        "message": "Job is in queue",
        "queued_at": datetime.now(timezone.utc).isoformat(),
    }
    inbound_job.append(job)

    return job


def get_job(job_id: str) -> dict[str, Any] | None:
    return next(
        (job for job in inbound_job if job["job_id"] == job_id),
        None,
    )


def process_task(job_id: str) -> None:
    job = get_job(job_id)
    if job is None:
        return

    job["status"] = "processing"
    job["message"] = "Job is processing"

    db = SessionLocal()
    try:
        task = db.get(Task, job["task_id"])
        if task is None:
            job["status"] = "failed"
            job["message"] = "Task not found"
            return

        task.status = "Done"
        db.commit()
    except Exception:
        db.rollback()
        job["status"] = "failed"
        job["message"] = "Job failed"
        return
    finally:
        db.close()

    job["status"] = "done"
    job["message"] = "Job done"
    job["completed_at"] = datetime.now(timezone.utc).isoformat()
