import pytest
from fastapi import status
from src.app.models import Task
from src.app.crud import get_tasks, get_task, create_task, update_task, delete_task
from src.app.schemas import TaskCreate, TaskUpdate
from src.app.main import app
from fastapi.testclient import TestClient

# --- Unit Tests for CRUD ---

def test_create_task(db_session):
    task_in = TaskCreate(title="Test Task", description="Test Description")
    created_task = create_task(db_session, task_in)
    
    assert created_task.id is not None
    assert created_task.title == "Test Task"
    assert created_task.description == "Test Description"
    assert created_task.completed is False

def test_get_tasks(db_session):
    create_task(db_session, TaskCreate(title="Task 1"))
    create_task(db_session, TaskCreate(title="Task 2"))
    
    tasks = get_tasks(db_session)
    assert len(tasks) == 2

def test_get_task_by_id(db_session):
    created_task = create_task(db_session, TaskCreate(title="Find Me"))
    retrieved_task = get_task(db_session, created_task.id)
    
    assert retrieved_task is not None
    assert retrieved_task.id == created_task.id
    assert retrieved_task.title == "Find Me"

def test_get_task_not_found(db_session):
    task = get_task(db_session, 999)
    assert task is None

def test_update_task(db_session):
    created_task = create_task(db_session, TaskCreate(title="Original", description="Old"))
    
    update_data = TaskUpdate(title="Updated", completed=True)
    updated_task = update_task(db_session, created_task.id, update_data)
    
    assert updated_task is not None
    assert updated_task.title == "Updated"
    assert updated_task.completed is True
    assert updated_task.description == "Old"

def test_update_task_not_found(db_session):
    update_data = TaskUpdate(title="Ghost")
    updated_task = update_task(db_session, 999, update_data)
    assert updated_task is None

def test_delete_task(db_session):
    created_task = create_task(db_session, TaskCreate(title="To Delete"))
    
    success = delete_task(db_session, created_task.id)
    assert success is True
    
    assert get_task(db_session, created_task.id) is None

def test_delete_task_not_found(db_session):
    success = delete_task(db_session, 999)
    assert success is False

# --- Integration Tests ---

def test_create_task_api(client):
    response = client.post("/tasks", json={"title": "API Task", "description": "API Desc"})
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["title"] == "API Task"
    assert "id" in data

def test_get_tasks_api(client):
    client.post("/tasks", json={"title": "Task 1"})
    response = client.get("/tasks")
    assert response.status_code == status.HTTP_200_OK
    
    data = response.json()
    assert any(item["title"] == "Task 1" for item in data)

def test_get_task_by_id_api(client):
    create_res = client.post("/tasks", json={"title": "Find Me"})
    task_id = create_res.json()["id"]
    
    res_ok = client.get(f"/tasks/{task_id}")
    assert res_ok.status_code == status.HTTP_200_OK
    
    res_404 = client.get("/tasks/9999")
    assert res_404.status_code == status.HTTP_404_NOT_FOUND

def test_update_task_api(client):
    create_res = client.post("/tasks", json={"title": "Old Title"})
    task_id = create_res.json()["id"]
    
    update_res = client.put(f"/tasks/{task_id}", json={"title": "New Title", "completed": True})
    assert update_res.status_code == status.HTTP_200_OK
    data = update_res.json()
    assert data["title"] == "New Title"
    assert data["completed"] is True

def test_delete_task_api(client):
    create_res = client.post("/tasks", json={"title": "To Delete"})
    task_id = create_res.json()["id"]
    
    delete_res = client.delete(f"/tasks/{task_id}")
    assert delete_res.status_code == status.HTTP_204_NO_CONTENT
    
    get_res = client.get(f"/tasks/{task_id}")
    assert get_res.status_code == status.HTTP_404_NOT_FOUND

def test_health_check_api(client):
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}

def test_validation_error(client):
    # Missing 'title' which is required
    response = client.post("/tasks", json={"description": "No title here"})
    # Using HTTP_422_UNPROCESSABLE_CONTENT to avoid deprecation warning
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT