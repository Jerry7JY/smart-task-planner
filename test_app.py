"""
Тесты для учебного планировщика
Запуск: pytest test_app.py -v
"""
import pytest
from httpx import AsyncClient
from main import app, init_db
import sqlite3

@pytest.fixture(scope="module")
def setup_db():
    init_db()
    yield
    # Очистка после тестов
    with sqlite3.connect("tasks.db") as conn:
        conn.execute("DELETE FROM tasks")

@pytest.mark.asyncio
async def test_create_task_auto(setup_db):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.post("/tasks/", json={"description": "Позвонить маме"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["category"] == "личное"  # по ключевому слову
        assert 5 <= data["estimated_time"] <= 200

@pytest.mark.asyncio
async def test_create_task_manual(setup_db):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.post("/tasks/", json={
            "description": "Тест",
            "category": "работа",
            "estimated_time": 45,
            "complexity": "high"
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["category"] == "работа"
        assert data["subtasks"] is not None  # сложные задачи → подзадачи

@pytest.mark.asyncio
async def test_list_and_delete(setup_db):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # Создаём
        r1 = await ac.post("/tasks/", json={"description": "Удалить меня"})
        task_id = r1.json()["id"]
        # Получаем список
        r2 = await ac.get("/tasks/")
        assert any(t["id"] == task_id for t in r2.json())
        # Удаляем
        r3 = await ac.delete(f"/tasks/{task_id}")
        assert r3.status_code == 200
        # Проверяем удаление
        r4 = await ac.get("/tasks/")
        assert not any(t["id"] == task_id for t in r4.json())