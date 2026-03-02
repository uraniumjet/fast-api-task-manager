from pydantic import BaseModel, EmailStr

# what we need when creating task 

class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    
# what we need when updating task 

class Task(BaseModel):
    id:int 
    title : str
    description : str | None = None
    is_completed: bool
    owner_id: int

class Config:
    from_attributes = True # this allows pyndatic to readSQLALchemy models

class UserCreate(BaseModel):
    email: EmailStr # this validate that its a real email 
    password: str

