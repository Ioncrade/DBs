from pydantic import BaseModel,Field ,ConfigDict
from datetime import datetime



class TaskCreate(BaseModel):
    title:str=Field(min_length=1,max_length=300)
    assignee_id: int 
    due_at: datetime | None = None

class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:int 
    project_id:int
    title:str
    created_by_id:int
    assignee_id:int
    status:str
    due_at : datetime | None
    created_at : datetime
