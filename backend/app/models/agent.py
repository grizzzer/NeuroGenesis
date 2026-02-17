"""Модели данных AI-агентов."""
from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum
import uuid
import time


class Emotion(str, Enum):
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    SCARED = "scared"
    SURPRISED = "surprised"
    DISGUSTED = "disgusted"
    NEUTRAL = "neutral"
    EXCITED = "excited"
    BORED = "bored"
    CURIOUS = "curious"


EMOTION_EMOJI = {
    Emotion.HAPPY: "😊",
    Emotion.SAD: "😢",
    Emotion.ANGRY: "😡",
    Emotion.SCARED: "😨",
    Emotion.SURPRISED: "😲",
    Emotion.DISGUSTED: "🤢",
    Emotion.NEUTRAL: "😐",
    Emotion.EXCITED: "🤩",
    Emotion.BORED: "😴",
    Emotion.CURIOUS: "🤔",
}

EMOTION_COLOR = {
    Emotion.HAPPY: "#FFD700",
    Emotion.SAD: "#4169E1",
    Emotion.ANGRY: "#FF4500",
    Emotion.SCARED: "#8B008B",
    Emotion.SURPRISED: "#FF69B4",
    Emotion.DISGUSTED: "#228B22",
    Emotion.NEUTRAL: "#808080",
    Emotion.EXCITED: "#FF1493",
    Emotion.BORED: "#A0A0A0",
    Emotion.CURIOUS: "#00CED1",
}


class AgentProfile(BaseModel):
    """Профиль агента — характер и личность."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str
    avatar: str = "🤖"
    personality: str  # Описание характера
    backstory: str = ""  # Предыстория
    traits: list[str] = []  # Черты характера
    speaking_style: str = ""  # Стиль речи


class AgentState(BaseModel):
    """Текущее состояние агента."""
    emotion: Emotion = Emotion.NEUTRAL
    energy: float = Field(default=1.0, ge=0.0, le=1.0)
    mood_score: float = Field(default=0.5, ge=0.0, le=1.0)  # 0=плохое, 1=отличное
    current_goal: str = ""
    current_action: str = ""
    last_updated: float = Field(default_factory=time.time)


class Relationship(BaseModel):
    """Отношение одного агента к другому."""
    target_id: str
    target_name: str
    affinity: float = Field(default=0.0, ge=-1.0, le=1.0)  # -1=враг, 1=друг
    trust: float = Field(default=0.5, ge=0.0, le=1.0)
    interaction_count: int = 0
    last_interaction: str = ""
    memories: list[str] = []  # Ключевые воспоминания об этом агенте


class Agent(BaseModel):
    """Полная модель агента."""
    profile: AgentProfile
    state: AgentState = Field(default_factory=AgentState)
    relationships: dict[str, Relationship] = {}  # target_id -> Relationship
    recent_thoughts: list[str] = []
    plans: list[str] = []


class EventLog(BaseModel):
    """Событие в мире."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp: float = Field(default_factory=time.time)
    event_type: str  # "chat", "action", "emotion_change", "world_event", "thought"
    agent_id: Optional[str] = None
    agent_name: Optional[str] = None
    target_id: Optional[str] = None
    target_name: Optional[str] = None
    content: str = ""
    emotion: Optional[Emotion] = None
    emoji: str = ""
