
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from sqlalchemy import select

from ..database import get_db
from ..models import Task, User
from ..schemas import TaskCreate, TaskUpdate, TaskOut
from ..dependencies import get_current_user
from ..security import APP_ENV

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def get_task_for_user(task_id: int, current_user: User, db: Session) -> Task:
    if APP_ENV == "secure":
        # Retrieve only a task belonging to the authenticated user.
        task = db.scalar(
            select(Task).where(
                Task.id == task_id,
                Task.user_id == current_user.id
            )
        )
    else:
        # Deliberately vulnerable behavior for the local lab.
        task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


@router.get("", response_model=list[TaskOut])
def list_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.scalars(
        select(Task).where(Task.user_id == current_user.id)
    ).all()


@router.post("", response_model=TaskOut, status_code=201)
def create_task(
    data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = Task(**data.model_dump(), user_id=current_user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/{task_id}", response_model=TaskOut)
def read_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_task_for_user(task_id, current_user, db)


@router.put("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = get_task_for_user(task_id, current_user, db)

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = get_task_for_user(task_id, current_user, db)
    db.delete(task)
    db.commit()
    return Response(status_code=204)

