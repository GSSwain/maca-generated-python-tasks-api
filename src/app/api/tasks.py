from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Task
from ..schemas import TaskCreate, TaskRead, TaskUpdate
from ..crud import get_tasks, get_task, create_task, update_task, delete_task

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"]
)

@router.get("/", response_model=List[TaskRead])
def read_tasks(db: Session = Depends(get_db)) -> List[Task]:
    """
    Retrieve all tasks from the database.
    """
    return get_tasks(db)

@router.post("/", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task_api(task_in: TaskCreate, db: Session = Depends(get_db)) -> Task:
    """
    Create a new task and persist it to the database.
    """
    task = create_task(db, task_in)
    db.commit()
    db.refresh(task)
    return task

@router.get("/{id}", response_model=TaskRead)
def read_task(id: int, db: Session = Depends(get_db)) -> Task:
    """
    Retrieve a specific task by its unique ID.
    """
    db_task = get_task(db, id)
    if db_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {id} not found"
        )
    return db_task

@router.put("/{id}", response_model=TaskRead)
def update_task_api(id: int, task_in: TaskUpdate, db: Session = Depends(get_db)) -> Task:
    """
    Update an existing task's fields. Only provided fields will be updated.
    """
    db_task = update_task(db, id, task_in)
    if db_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {id} not found"
        )
    db.commit()
    db.refresh(db_task)
    return db_task

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task_api(id: int, db: Session = Depends(get_db)) -> None:
    """
    Delete a task from the database by its ID.
    """
    success = delete_task(db, id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {id} not found"
        )
    db.commit()
    return None