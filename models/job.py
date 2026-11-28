
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database.connection import Base


class Job(Base):
    __tablename__ = "jobs"

    id:Mapped[int]= mapped_column(primary_key=True)
    job_type:Mapped[str]= mapped_column(String(100),nullable=False)
    payload:Mapped[dict[str,Any]]= mapped_column(JSONB,nullable=False)
    status:Mapped[str] = mapped_column(String(30),default="Pending",nullable=False)

    run_at:Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now())

    create_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())

    