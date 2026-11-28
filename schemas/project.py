from pydantic import BaseModel,Field ,ConfigDict
from datetime import datetime


class ProjectCreate(BaseModel):
    name:str = Field(min_length=1 , max_length=200)

class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id:int
    name:str
    owner_id:int
    created_at:datetime