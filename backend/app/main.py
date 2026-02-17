"""FastAPI сервер — главный файл приложения."""
import asyncio
import json
import os
import re
import shutil
from contextlib import asynccontextmanager
import html as html_module
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, field_validator

from .agents import engine
from .services.llm_service import llm

# Папка для аватаров
AVATARS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "avatars")
os.makedirs(AVATARS_DIR, exist_ok=True)


# --- Simulation loop ---
simulation_task: asyncio.Task | None = None


async def simulation_loop():
    # Даём серверу время полностью стартовать и принять WebSocket до первого LLM-вызова
    await asyncio.sleep(3)
    print("🚀 Симуляция запущена, агенты начинают думать...")
    while engine.running:
        try:
            await engine.tick()
        except Exception as e:
            print(f"[Simulation error] {e}")
        interval = engine.tick_interval / engine.time_speed
        await asyncio.sleep(max(1.5, interval))


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine.initialize()
    engine.running = True
    global simulation_task
    simulation_task = asyncio.create_task(simulation_loop())
    print("🌍 Мир запущен!")
    yield
    engine.running = False
    if simulation_task:
        simulation_task.cancel()
    print("🌍 Мир остановлен.")


app = FastAPI(title="NeuroGenesis — AI Agent Simulator", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Статические файлы — аватары
app.mount("/avatars", StaticFiles(directory=AVATARS_DIR), name="avatars")


# --- WebSocket ---
class ConnectionManager:
    def __init__(self):
        self.active: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.active:
            self.active.remove(ws)

    async def broadcast(self, data: dict):
        dead = []
        for ws in self.active:
            try:
                await ws.send_json(data)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)


ws_manager = ConnectionManager()


def on_new_event(event):
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(_broadcast_state())
    except RuntimeError:
        pass


async def _broadcast_state():
    if ws_manager.active:
        state = engine.get_state()
        await ws_manager.broadcast({"type": "state_update", "data": state})


engine.on_event(on_new_event)


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws_manager.connect(ws)
    state = engine.get_state()
    await ws.send_json({"type": "state_update", "data": state})
    try:
        while True:
            data = await ws.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "send_message":
                agent_id = msg.get("agent_id", "")
                text = msg.get("text", "")
                if agent_id and text:
                    response = await engine.send_message_to_agent(agent_id, text)
                    await ws.send_json({
                        "type": "agent_response",
                        "agent_id": agent_id,
                        "response": response,
                    })
            elif msg.get("type") == "world_event":
                text = msg.get("text", "")
                if text:
                    await engine.add_world_event(text)
            elif msg.get("type") == "set_speed":
                speed = float(msg.get("speed", 1.0))
                engine.time_speed = max(0.1, min(5.0, speed))
            await _broadcast_state()
    except WebSocketDisconnect:
        ws_manager.disconnect(ws)


# --- REST API ---
@app.get("/api/state")
async def get_state():
    return engine.get_state()


def _sanitize(value: str, max_len: int = 2000) -> str:
    """Sanitize user input: strip, truncate, escape HTML to prevent XSS/SSTI."""
    return html_module.escape(value.strip()[:max_len])


class MessageRequest(BaseModel):
    agent_id: str
    text: str

    @field_validator("text")
    @classmethod
    def sanitize_text(cls, v: str) -> str:
        return _sanitize(v, 1000)


@app.post("/api/message")
async def send_message(req: MessageRequest):
    response = await engine.send_message_to_agent(req.agent_id, req.text)
    return {"response": response}


class WorldEventRequest(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def sanitize_text(cls, v: str) -> str:
        return _sanitize(v, 500)


@app.post("/api/event")
async def add_event(req: WorldEventRequest):
    await engine.add_world_event(req.text)
    return {"status": "ok"}


class SpeedRequest(BaseModel):
    speed: float


@app.post("/api/speed")
async def set_speed(req: SpeedRequest):
    engine.time_speed = max(0.1, min(5.0, req.speed))
    return {"speed": engine.time_speed}


@app.get("/api/agent/{agent_id}")
async def get_agent(agent_id: str):
    agent = engine.agents.get(agent_id)
    if not agent:
        return {"error": "Agent not found"}
    from .memory.vector_memory import memory
    memories = memory.get_recent(agent_id, n=20)
    state = engine.get_state()
    agent_data = next((a for a in state["agents"] if a["id"] == agent_id), None)
    return {"agent": agent_data, "memories": memories}


class CreateAgentRequest(BaseModel):
    name: str
    avatar: str = "🤖"
    personality: str
    backstory: str = ""
    traits: list[str] = []
    speaking_style: str = ""

    @field_validator("name")
    @classmethod
    def sanitize_name(cls, v: str) -> str:
        return _sanitize(v, 50)

    @field_validator("personality", "backstory", "speaking_style")
    @classmethod
    def sanitize_text_fields(cls, v: str) -> str:
        return _sanitize(v, 2000)

    @field_validator("traits")
    @classmethod
    def sanitize_traits(cls, v: list[str]) -> list[str]:
        return [_sanitize(t, 50) for t in v[:20]]


@app.post("/api/agents")
async def create_agent(req: CreateAgentRequest):
    agent_id = engine.add_custom_agent(
        name=req.name, avatar=req.avatar,
        personality=req.personality, backstory=req.backstory,
        traits=req.traits, speaking_style=req.speaking_style,
    )
    await _broadcast_state()
    return {"status": "ok", "agent_id": agent_id}


@app.delete("/api/agents/{agent_id}")
async def delete_agent(agent_id: str):
    ok = engine.remove_agent(agent_id)
    if not ok:
        return {"error": "Agent not found"}
    await _broadcast_state()
    return {"status": "ok"}


@app.post("/api/agents/{agent_id}/avatar")
async def upload_avatar(agent_id: str, file: UploadFile = File(...)):
    """Загрузка фото-аватара для агента."""
    agent = engine.agents.get(agent_id)
    if not agent:
        return {"error": "Agent not found"}

    # Проверяем расширение (security: whitelist only)
    ext = file.filename.split(".")[-1].lower() if file.filename else "png"
    if ext not in ("png", "jpg", "jpeg", "gif", "webp"):
        return {"error": "Unsupported format. Use PNG, JPG, GIF, WEBP."}

    # Sanitize agent_id to prevent path traversal
    safe_id = re.sub(r'[^a-zA-Z0-9_-]', '', agent_id)[:32]
    filename = f"{safe_id}.{ext}"
    filepath = os.path.join(AVATARS_DIR, filename)

    # Security: limit file size to 5 MB
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        return {"error": "File too large. Max 5MB."}

    with open(filepath, "wb") as f:
        f.write(content)

    avatar_url = f"/avatars/{filename}"
    agent.profile.avatar = avatar_url
    await _broadcast_state()
    return {"status": "ok", "avatar_url": avatar_url}


@app.post("/api/agents/generate-random")
async def generate_random_agent():
    """Генерация случайного агента через LLM."""
    try:
        data = await engine.generate_random_agent()
        return {"status": "ok", "agent": data}
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/stats")
async def get_stats():
    return {
        "llm_stats": llm.get_stats(),
        "agents_count": len(engine.agents),
        "events_count": len(engine.event_log),
        "time_speed": engine.time_speed,
    }
