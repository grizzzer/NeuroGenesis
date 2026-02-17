"""Память агентов — лёгкая реализация без тяжёлых зависимостей."""
import time
import re
from collections import defaultdict


class VectorMemory:
    """Эпизодическая память агента. Простой keyword-search вместо тяжёлого ChromaDB."""

    def __init__(self):
        # agent_id -> list of {"content": str, "timestamp": float, "metadata": dict}
        self._memories: dict[str, list[dict]] = defaultdict(list)
        self.max_memories = 100

    def add_memory(self, agent_id: str, content: str, metadata: dict = None):
        """Добавить воспоминание."""
        self._memories[agent_id].append({
            "content": content,
            "timestamp": time.time(),
            "metadata": metadata or {},
        })
        # Авто-суммаризация
        if len(self._memories[agent_id]) > self.max_memories:
            self._summarize_old_memories(agent_id)

    def recall(self, agent_id: str, query: str, n_results: int = 5) -> list[str]:
        """Вспомнить релевантные воспоминания по запросу (keyword matching)."""
        memories = self._memories.get(agent_id, [])
        if not memories:
            return []

        query_words = set(re.findall(r'\w+', query.lower()))
        scored = []
        for mem in memories:
            mem_words = set(re.findall(r'\w+', mem["content"].lower()))
            overlap = len(query_words & mem_words)
            # Более свежие воспоминания получают бонус
            recency = (mem["timestamp"] - memories[0]["timestamp"]) / max(1, time.time() - memories[0]["timestamp"])
            score = overlap + recency * 0.5
            scored.append((score, mem["content"]))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [text for _, text in scored[:n_results]]

    def get_recent(self, agent_id: str, n: int = 10) -> list[str]:
        """Получить последние N воспоминаний."""
        memories = self._memories.get(agent_id, [])
        return [m["content"] for m in memories[-n:]]

    def _summarize_old_memories(self, agent_id: str):
        """Удалить старую треть воспоминаний, заменив сводкой."""
        memories = self._memories[agent_id]
        to_remove = len(memories) // 3
        if to_remove > 0:
            old = memories[:to_remove]
            summary_text = f"[Сводка {to_remove} старых воспоминаний]: " + "; ".join(
                m["content"][:80] for m in old[:5]
            ) + ("..." if len(old) > 5 else "")
            self._memories[agent_id] = [
                {"content": summary_text, "timestamp": time.time(), "metadata": {"type": "summary"}}
            ] + memories[to_remove:]

    def get_memory_count(self, agent_id: str) -> int:
        return len(self._memories.get(agent_id, []))


# Глобальный экземпляр
memory = VectorMemory()
