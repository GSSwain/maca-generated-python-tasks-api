from typing import List, Optional
from sqlalchemy.orm import Session
from .models import Task
from .schemas import TaskCreate, TaskUpdate

def get_tasks(db: Session) -> List[Task]:
    """
    Retrieve all tasks from the database.
    """
    return db.query(Task).all()

def get_task(db: Session, id: int) -> Optional[Task]:
    """
    Retrieve a specific task by its ID.
    """
    return db.query(Task).filter(Task.id == id).first()

def create_task(db: Session, task_in: TaskCreate) -> Task:
    """
    Create a new task and flush the changes to the database.
    Does not commit the transaction.
    """
    db_task = Task(
        title=task_in.title,
        description=task_in.description,
        completed=False
    )
    db.add(db_task)
    db.flush()
    return db_task

def update_task(db: Session, id: int, task_in: TaskUpdate) -> Optional[Task]:
    """
    Update an existing task and flush the changes to the database.
    Does not commit the transaction.
    Only updates fields provided in the request (partial update).
    """
    db_task = get_task(db, id)
    if not db_task:
        return None

    # Use model_dump with exclude_unset=True to only update fields 
    # explicitly provided in the request body.
    update_data = task_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        # Explicitly skip 'id' to prevent primary key modification
        if key != "id" and hasattr(db_task, key):
            setattr(db_task, key, value)
    
    db.flush()
    return db_task

def delete_task(db: Session, id: int) -> bool:
    """
    Delete a task and flush the changes to the database.
    Does not commit the transaction.
    """
    db_task = get_task(db, id)
    if not db_task:
        return False
    
    db.delete(db_task)
    db.flush()
    return True