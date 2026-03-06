"""
🧠 Умный планировщик задач — учебная версия (исправленная)
Запуск: uvicorn main:app --reload
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from typing import Optional, List
import sqlite3
from datetime import datetime
from contextlib import contextmanager
import json

from ai_service import classify_task, estimate_time, breakdown_task

app = FastAPI(title="🧠 Умный планировщик задач", version="1.0")

# 📋 Модели
class TaskCreate(BaseModel):
    description: str = Field(..., min_length=1, max_length=500)
    category: Optional[str] = Field(None)
    estimated_time: Optional[int] = Field(None, ge=5, le=480)
    complexity: str = Field(default="low")

class TaskOut(BaseModel):
    id: int
    description: str
    category: str
    estimated_time: int
    complexity: str
    created_at: str
    subtasks: Optional[List[str]] = None

# 💾 БД
@contextmanager
def get_db():
    conn = sqlite3.connect("tasks.db")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                estimated_time INTEGER NOT NULL,
                complexity TEXT DEFAULT 'low',
                created_at TEXT NOT NULL,
                subtasks TEXT
            )
        """)
init_db()

# 🔁 Хелпер: строка БД → Pydantic модель
def _row_to_task(row: sqlite3.Row) -> TaskOut:
    row_dict = dict(row)
    subtasks_raw = row_dict.pop("subtasks", None)
    subtasks = json.loads(subtasks_raw) if subtasks_raw else None
    return TaskOut(**row_dict, subtasks=subtasks)

# 🔌 API
@app.post("/tasks/", response_model=TaskOut)
async def create_task(task: TaskCreate):
    category = task.category or await classify_task(task.description)
    estimated_time = task.estimated_time or await estimate_time(task.description)
    subtasks = await breakdown_task(task.description, task.complexity)
    
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (description, category, estimated_time, complexity, created_at, subtasks) VALUES (?, ?, ?, ?, ?, ?)",
            (task.description, category, estimated_time, task.complexity, datetime.now().isoformat(), 
             json.dumps(subtasks) if subtasks else None)
        )
        task_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    
    return _row_to_task(row)

@app.get("/tasks/", response_model=List[TaskOut])
async def list_tasks():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM tasks ORDER BY created_at DESC").fetchall()
    return [_row_to_task(row) for row in rows]

@app.delete("/tasks/{task_id}")
async def delete_task(task_id: int):
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        if cursor.rowcount == 0:
            raise HTTPException(404, "Задача не найдена")
    return {"ok": True, "message": "✅ Удалено"}

# 🌐 Фронтенд (упрощённый)
@app.get("/", response_class=HTMLResponse)
async def frontend():
    return """<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>🧠 Планировщик</title>
<style>
  body{font-family:system-ui,sans-serif;max-width:800px;margin:40px auto;padding:20px;background:#f8f9fa}
  .card{background:white;border-radius:16px;padding:24px;box-shadow:0 4px 20px rgba(0,0,0,0.08);margin-bottom:20px}
  input,select,button{padding:12px;margin:5px 0;border-radius:8px;border:1px solid #ddd;font-size:16px;width:100%}
  button{background:#667eea;color:white;border:none;cursor:pointer}
  .task{border-left:4px solid #667eea;padding:15px;background:#fff;margin:10px 0;border-radius:0 8px 8px 0}
  .badge{display:inline-block;padding:4px 10px;border-radius:12px;font-size:12px;color:white;margin-right:5px}
  .cat-работа{background:#ff6b6b}.cat-личное{background:#4ecdc4}.cat-здоровье{background:#45b7d1}.cat-обучение{background:#f9ca24}.cat-другое{background:#95a5a6}
</style></head><body>
<h1>🧠 Умный планировщик</h1>
<div class="card">
  <input type="text" id="desc" placeholder="Что сделать?">
  <select id="cat"><option value="">🤖 Авто</option>
    <option value="работа">💼 Работа</option><option value="личное">👨‍👩‍👧 Личное</option>
    <option value="здоровье">💪 Здоровье</option><option value="обучение">📚 Обучение</option>
    <option value="другое">❓ Другое</option></select>
  <input type="number" id="time" placeholder="⏱️ Мин (или авто)" min="5" max="480">
  <select id="complex"><option value="low">Лёгкая</option><option value="medium">Средняя</option><option value="high">⚡ Сложная</option></select>
  <button onclick="add()">➕ Добавить</button>
</div>
<div id="status" style="padding:10px;border-radius:8px;margin:10px 0;display:none"></div>
<div id="list"></div>
<script>
async function add(){
  const desc=document.getElementById('desc').value.trim();if(!desc)return alert('Введите описание');
  const data={description:desc,category:document.getElementById('cat').value||null,
    estimated_time:document.getElementById('time').value||null,complexity:document.getElementById('complex').value};
  try{
    const r=await fetch('/tasks/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
    if(!r.ok)throw new Error(await r.text());
    document.getElementById('desc').value='';load();show('✅ Создано!','success');
  }catch(e){show('❌ '+e.message,'error')}
}
async function load(){
  const r=await fetch('/tasks/');const tasks=await r.json();
  const list=document.getElementById('list');
  if(!tasks.length){list.innerHTML='<p style="text-align:center;color:#999">📭 Нет задач</p>';return}
  list.innerHTML=tasks.map(t=>`
    <div class="task">
      <strong>${t.description}</strong><br>
      <span class="badge cat-${t.category}">${t.category}</span>
      <span class="badge" style="background:#27ae60">${t.estimated_time} мин</span>
      ${t.subtasks?`<br><small>🤖 ${t.subtasks.join(' | ')}</small>`:''}
      <button onclick="del(${t.id})" style="float:right;background:#e74c3c;padding:6px 12px;font-size:14px">🗑️</button>
    </div>`).join('');
}
async function del(id){if(confirm('Удалить?')){await fetch(`/tasks/${id}`,{method:'DELETE'});load();show('🗑️ Удалено','success')}}
function show(msg,type){const s=document.getElementById('status');s.textContent=msg;s.style.background=type==='success'?'#d4edda':'#f8d7da';s.style.color=type==='success'?'#155724':'#721c24';s.style.display='block';setTimeout(()=>s.style.display='none',3000)}
document.getElementById('desc').addEventListener('keypress',e=>{if(e.key==='Enter')add()});
load();
</script></body></html>"""

if __name__ == "__main__":
    import uvicorn
    print("🚀 Запуск: http://127.0.0.1:8000")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)