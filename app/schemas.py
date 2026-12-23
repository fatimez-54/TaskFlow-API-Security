from pydantic import BaseModel, ConfigDict, Field

class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)

class LoginIn(BaseModel):
    username: str
    password: str

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str = ""

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None
    completed: bool | None = None

class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    completed: bool
    user_id: int

class UserOut(BaseModel):
    id: int
    username: str
    email: str
