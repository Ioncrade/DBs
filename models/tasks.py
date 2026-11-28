from sqlalchemy import DateTime, ForeignKey, String, func
from datetime import datetime
from sqlalchemy.orm import Mapped,mapped_column
from database.connection import Base


class Task(Base):
    __tablename__= "tasks"

    id:Mapped[int] = mapped_column(primary_key=True)
    project_id:Mapped[int]=mapped_column(ForeignKey("projects.id"),nullable=False)
    title:Mapped[str]= mapped_column(String(300),nullable=False)
    created_by_id:Mapped[int]=mapped_column(ForeignKey("users.id"),nullable=False)

    assignee_id:Mapped[int]= mapped_column(ForeignKey("users.id"),nullable=False)

    status:Mapped[str]= mapped_column(String(30),default="Pending",nullable=False)
    due_at:Mapped[datetime | None]=mapped_column(DateTime(timezone=True),nullable=True)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())

    
