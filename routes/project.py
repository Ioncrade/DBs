
from fastapi import APIRouter, Depends, HTTPException,status
from sqlalchemy.orm import Session

from database.connection import get_db
from models.project import Project
from models.user import User
from schemas.project import ProjectCreate,ProjectResponse
from dependencies.auth import get_current_user

router = APIRouter()


@router.post("",response_model=ProjectResponse,status_code=status.HTTP_201_CREATED)
def create_project(payload:ProjectCreate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    project = Project(
        name = payload.name,
        owner_id = current_user.id,
    )

    db.add(project)
    db.commit()
    db.refresh(project)


    return project



    