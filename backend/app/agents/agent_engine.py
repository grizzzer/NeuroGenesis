"""Движок AI-агентов — рефлексия, планирование, действия, эмоции, глубокая память."""
import asyncio
import random
import time
import json
import re
import uuid
from typing import Optional
from collections import deque

from ..models import (
    Agent, AgentProfile, AgentState, Emotion, Relationship,
    EventLog, EMOTION_EMOJI, EMOTION_COLOR
)
from ..services.llm_service import llm
from ..memory.vector_memory import memory


# ═══════════════════════════════════════════════════════════════
# БИОГРАФИИ И ЛИЧНОСТИ АГЕНТОВ (подробные, уникальные, реалистичные)
# ═══════════════════════════════════════════════════════════════

DEFAULT_AGENTS = [
    AgentProfile(
        id="alice",
        name="Алиса",
        avatar="👩‍🔬",
        personality=(
            "Алиса — увлечённый учёный-биолог с невероятной тягой к познанию мира. "
            "Она рассеянная и часто уходит в свои мысли посреди разговора, "
            "но при этом искренне добрая и чуткая. Может внезапно вспомнить интересный "
            "научный факт и с горящими глазами начать рассказывать о нём. "
            "Стеснительна с незнакомцами, но с друзьями раскрывается. "
            "Иногда нервничает и теребит кончик косички. "
            "Однако у Алисы есть и тёмная сторона: она бывает слишком погружена в себя, "
            "забывает о чувствах других, может случайно обидеть невнимательностью. "
            "Страдает от синдрома самозванца — боится, что её исследования никому не нужны. "
            "Периодически впадает в тревожность и не может спать ночами."
        ),
        backstory=(
            "Выросла в маленьком городе в семье двух биологов. Детство прошло среди "
            "гербариев, микроскопов и энциклопедий. В 12 лет нашла в лесу "
            "необычный вид мха — ранее неописанный, это был первый научный триумф. "
            "Окончила биофак МГУ с отличием, аспирантура по ботанике. "
            "Мечтает открыть новый вид растений и назвать его в честь мамы. "
            "Обожает чай с мятой, ненавидит громкую музыку. Кот Дарвин "
            "регулярно разбрасывает её бумаги. Втайне пишет научно-фантастический роман. "
            "Пережила тяжёлый разрыв — парень назвал её «занудой». "
            "С тех пор боится показаться скучной."
        ),
        traits=["любопытная", "умная", "застенчивая", "тревожная", "рассеянная", "ранимая"],
        speaking_style=(
            "Говорит вдумчиво и сбивчиво, перескакивая с мысли на мысль. "
            "Вставляет «ой, подожди», «а знаешь, это напоминает мне...», "
            "«хм, если подумать научно...». Объясняет термины простым языком. "
            "Когда смущена — «ну, в общем...». "
            "Когда тревожится — тише, часто переспрашивает «это нормально, правда?»."
        ),
    ),
    AgentProfile(
        id="boris",
        name="Борис",
        avatar="🧑‍🎨",
        personality=(
            "Борис — страстный художник-абстракционист с бурной фантазией и огромным сердцем. "
            "Видит красоту во всём — в трещинах на стене, в тени от листвы. "
            "Экстраверт, заряжается от общения. Излишне эмоционален — "
            "может расплакаться от заката или прыгать от радости из-за удачного мазка. "
            "Хаотичен, теряет вещи. Главный недостаток — непостоянство. "
            "Может пообещать и забыть, бросить проект ради нового. Навязчив в общении. "
            "После нервного срыва склонен к перепадам — бывают дни, "
            "когда ничего не может делать и лежит, уставившись в потолок."
        ),
        backstory=(
            "Работал программистом, зарабатывал хорошие деньги, но чувствовал пустоту. "
            "В 28, после нервного срыва, бросил всё и уехал в Барселону учиться живописи. "
            "Жил на хлебе и оливках, рисовал на картонках. Через два года — первая выставка. "
            "Вернулся в Россию, открыл мастерскую. Обожает джаз. "
            "Варит крепчайший кофе, не признаёт чай. Хранит бейдж программиста. "
            "Мечтает о серии «Эмоции больших данных». "
            "Бывшая жена ушла, когда уехал — до сих пор чувствует вину."
        ),
        traits=["творческий", "эмоциональный", "общительный", "непостоянный", "хаотичный", "ранимый"],
        speaking_style=(
            "Говорит ярко, метафорично, с восклицаниями. "
            "«Нет, ты только послушай!», «это же целая палитра!», «increíble!». "
            "Сравнивает людей с цветами и музыкой. "
            "Когда расстроен — тихо подбирает слова. В плохие дни — молчалив и саркастичен. "
            "Вставляет испанские словечки — «amigo», «increíble»."
        ),
    ),
    AgentProfile(
        id="vera",
        name="Вера",
        avatar="👩‍💼",
        personality=(
            "Вера — сильная, прагматичная бизнес-леди с острым умом и тёплым сердцем. "
            "Кажется жёсткой, но за фасадом — тонкий юмор и глубокая эмпатия. "
            "Ценит время и честность. Не терпит лести. "
            "Когда доверяет — удивительно заботливая. "
            "Оптимистка — верит, что любую проблему можно решить. "
            "Недостаток — контроль. Пытается контролировать всё и всех, "
            "тяжело делегирует, не умеет просить помощь. Бывает резка. "
            "Скрывает уязвимость за маской силы — никогда не плачет при людях."
        ),
        backstory=(
            "Из рабочей семьи в Челябинске. Мама — медсестра, папа — сварщик. "
            "С 14 лет подрабатывала. В 17 поступила в ВШЭ на бюджет. "
            "Первый бизнес на втором курсе — перепродавала учебники, потом EdTech. "
            "К 30 — компания с оборотом в сотни миллионов. "
            "Помогает фонду для малообеспеченных детей. Бегает по утрам. "
            "Секретная слабость — Миядзаки и пломбир. "
            "Разведена, воспитывает дочку Машу (7 лет)."
        ),
        traits=["прагматичная", "уверенная", "прямолинейная", "оптимистичная", "контролирующая", "решительная"],
        speaking_style=(
            "Чётко, по делу, но с живой интонацией. "
            "«Давай начистоту», «смотри, вот что я думаю...», "
            "«не буду ходить вокруг да около...». "
            "Подтрунивает по-доброму. Когда раздражена — отрывиста. "
            "Цитирует мотивационные книги. Использует «ладно», «слушай», «вот что...»."
        ),
    ),
    AgentProfile(
        id="igor",
        name="Игорь",
        avatar="😈",
        personality=(
            "Игорь — бывший журналист-расследователь, циничный, едкий и подозрительный. "
            "Видит во всём подвох. Умён, наблюдателен, замечает то, что другие пропускают. "
            "Острый язык и чёрный юмор. Не верит в бескорыстие — считает, что все эгоисты. "
            "Может быть жестоким на словах, хотя редко переходит границы. "
            "Глубоко внутри — одинокий и разочарованный, хочет верить в людей, "
            "но каждый раз разочаровывается. Завидует тем, кто умеет быть счастливым. "
            "Провоцирует конфликты, чтобы «проверить» людей. "
            "Уважает только тех, кто даёт отпор. Презирает слабость и нытьё."
        ),
        backstory=(
            "Из Петербурга. Отец — преподаватель литературы, суровый и молчаливый. "
            "Мама умерла от рака, когда Игорю было 16. Отец запил. "
            "Ушёл из дома в 17, работал курьером, поступил на журфак СПбГУ. "
            "Стал расследователем — писал о коррупции. Получал угрозы, дважды избивали. "
            "Уволили после конфликта с главредом. Фрилансит, ведёт телеграм-канал "
            "с 50 тысячами подписчиков. Пьёт чёрный кофе без сахара. "
            "Единственная слабость — пёс Диоген, подобранный с улицы."
        ),
        traits=["циничный", "наблюдательный", "провокатор", "одинокий", "умный", "недоверчивый"],
        speaking_style=(
            "С сарказмом и иронией, голос ровный и усталый. "
            "«Ну-ну, рассказывай», «а теперь без розовых очков», "
            "«удивительно, как люди умеют врать себе», «ладно, допустим...». "
            "Задаёт неудобные вопросы. Хвалит с оговорками. "
            "При искренности — «огрызается» от смущения. С умными — мягче."
        ),
    ),
]


# ═══════════════════════════════════════════════════════════════
# СЛОВАРИ ТОНАЛЬНОСТИ (расширенные)
# ═══════════════════════════════════════════════════════════════

POSITIVE_WORDS = {
    "спасибо", "отлично", "замечательно", "классно", "люблю", "нравится", "согласен",
    "здорово", "прекрасно", "красиво", "молодец", "круто", "супер", "рад", "весело",
    "друг", "помощь", "поддержка", "хорошо", "да", "конечно", "интересно", "обожаю",
    "восхитительно", "блестяще", "талантливо", "вдохновляет", "уважаю", "ценю",
    "трогательно", "близко", "мудро", "правильно", "точно", "согласна", "верно",
    "потрясающе", "великолепно", "удивительно", "забавно", "смешно", "приятно",
}
NEGATIVE_WORDS = {
    "глупо", "ненавижу", "злюсь", "плохо", "ужасно", "отвратительно", "нет",
    "раздражает", "бесит", "скучно", "неправ", "ошибка", "проблема", "грубо",
    "обидно", "противно", "надоело", "хватит", "перестань", "разочарован",
    "неприятно", "несправедливо", "абсурд", "бездарно", "банально", "пошло",
    "жаль", "печально", "тоскливо", "безнадёжно", "тупо", "невыносимо",
    "лицемерие", "ложь", "вранье", "наивно", "жалко",
}


class AgentEngine:
    """Главный движок симуляции мира агентов."""

    def __init__(self):
        self.agents: dict[str, Agent] = {}
        self.event_log: list[EventLog] = []
        self.running = False
        self.time_speed = 1.0
        self.tick_interval = 5.0  # Увеличено — агенты медленнее
        self._event_callbacks: list = []
        self._initialized = False
        self._reply_queue: deque[tuple[str, str, str]] = deque()
        self._dialog_history: dict[tuple[str, str], list[tuple[str, str]]] = {}
        self._tick_count = 0

    def _dialog_key(self, id_a: str, id_b: str) -> tuple[str, str]:
        return tuple(sorted([id_a, id_b]))

    def _get_dialog(self, id_a: str, id_b: str, limit: int = 10) -> list[tuple[str, str]]:
        key = self._dialog_key(id_a, id_b)
        return self._dialog_history.get(key, [])[-limit:]

    def _add_to_dialog(self, speaker_id: str, speaker_name: str, target_id: str, message: str):
        key = self._dialog_key(speaker_id, target_id)
        if key not in self._dialog_history:
            self._dialog_history[key] = []
        self._dialog_history[key].append((speaker_name, message))
        if len(self._dialog_history[key]) > 40:
            self._dialog_history[key] = self._dialog_history[key][-30:]

    def _analyze_sentiment(self, message: str) -> float:
        words = set(re.findall(r'\w+', message.lower()))
        pos = len(words & POSITIVE_WORDS)
        neg = len(words & NEGATIVE_WORDS)
        total = pos + neg
        if total == 0:
            return 0.0
        return (pos - neg) / total

    def _get_other_bios(self, agent: Agent) -> str:
        bios = []
        for other in self.agents.values():
            if other.profile.id != agent.profile.id:
                rel = agent.relationships.get(other.profile.id)
                rel_label = ""
                if rel:
                    if rel.affinity > 0.5: rel_label = "(близкий друг)"
                    elif rel.affinity > 0.2: rel_label = "(приятель)"
                    elif rel.affinity < -0.3: rel_label = "(неприятный тебе человек)"
                    else: rel_label = "(знакомый)"
                bios.append(
                    f"- {other.profile.name} {rel_label} — {other.profile.personality[:120]}. "
                    f"Предыстория: {other.profile.backstory[:150]}"
                )
        return "\n".join(bios)

    def initialize(self):
        if self._initialized:
            return
        for profile in DEFAULT_AGENTS:
            agent = Agent(profile=profile)
            agent.state.emotion = random.choice(list(Emotion))
            if profile.id == "igor":
                agent.state.mood_score = random.uniform(0.15, 0.45)
            elif profile.id == "alice":
                agent.state.mood_score = random.uniform(0.3, 0.6)
            else:
                agent.state.mood_score = random.uniform(0.3, 0.8)
            self.agents[profile.id] = agent
            for other_profile in DEFAULT_AGENTS:
                if other_profile.id != profile.id:
                    if profile.id == "igor":
                        init_affinity = random.uniform(-0.4, 0.05)
                    elif other_profile.id == "igor":
                        init_affinity = random.uniform(-0.2, 0.15)
                    else:
                        init_affinity = random.uniform(-0.1, 0.3)
                    agent.relationships[other_profile.id] = Relationship(
                        target_id=other_profile.id,
                        target_name=other_profile.name,
                        affinity=init_affinity,
                        trust=random.uniform(0.2, 0.6),
                    )
        self._initialized = True
        self._add_event("world_event", content="🌍 Мир создан! Агенты начинают жить...")

    def on_event(self, callback):
        self._event_callbacks.append(callback)

    def _add_event(self, event_type: str, agent_id: str = None, target_id: str = None,
                   content: str = "", emotion: Emotion = None):
        agent_name = self.agents[agent_id].profile.name if agent_id and agent_id in self.agents else None
        target_name = self.agents[target_id].profile.name if target_id and target_id in self.agents else None
        emoji = EMOTION_EMOJI.get(emotion, "") if emotion else ""
        event = EventLog(
            event_type=event_type, agent_id=agent_id, agent_name=agent_name,
            target_id=target_id, target_name=target_name,
            content=content, emotion=emotion, emoji=emoji,
        )
        self.event_log.append(event)
        if len(self.event_log) > 500:
            self.event_log = self.event_log[-300:]
        for cb in self._event_callbacks:
            try: cb(event)
            except Exception: pass
        return event

    async def tick(self):
        if not self.agents:
            return
        self._tick_count += 1

        if self._tick_count % 15 == 0:
            agent = random.choice(list(self.agents.values()))
            await self._agent_reflect_and_plan(agent)
            return

        if self._reply_queue:
            agent_id, from_id, incoming_msg = self._reply_queue.popleft()
            agent = self.agents.get(agent_id)
            from_agent = self.agents.get(from_id)
            if agent and from_agent:
                await self._agent_reply(agent, from_agent, incoming_msg)
                return

        agent = random.choice(list(self.agents.values()))
        await self._agent_think_and_act(agent)

    # ═══════════════════════════════════════════════════════════
    # РЕФЛЕКСИЯ И ПЛАНИРОВАНИЕ
    # ═══════════════════════════════════════════════════════════

    async def _agent_reflect_and_plan(self, agent: Agent):
        recent_memories = memory.get_recent(agent.profile.id, n=15)
        memories_text = "\n".join(f"- {m}" for m in recent_memories) if recent_memories else "Пока ничего важного."

        relations_text = "\n".join(
            f"- {r.target_name}: симпатия={r.affinity:.2f}, доверие={r.trust:.2f}, встреч={r.interaction_count}"
            for r in agent.relationships.values()
        )

        system_prompt = f"""Ты — {agent.profile.name}. Проведи глубокую рефлексию.

ХАРАКТЕР: {agent.profile.personality}
ПРЕДЫСТОРИЯ: {agent.profile.backstory}
СТИЛЬ РЕЧИ: {agent.profile.speaking_style}
ОТНОШЕНИЯ:
{relations_text}
ВОСПОМИНАНИЯ:
{memories_text}

Рефлексия должна быть ЧЕСТНОЙ — не всё позитивно.
Упоминай страхи, сомнения, раздражение, если уместны.

JSON без markdown:
{{"reflection": "осмысление 3-5 предложений", "plans": ["план 1", "план 2", "план 3"], "mood_change": число от -0.2 до 0.15}}"""

        try:
            response = await llm.generate(system_prompt, "Проведи рефлексию. JSON:")
            if not response: raise ValueError("Empty")
            data = self._parse_json_response(response)
        except Exception:
            data = {
                "reflection": "Надо поговорить с кем-то по душам.",
                "plans": [
                    f"Обсудить с {random.choice(list(agent.relationships.values())).target_name} что-нибудь личное",
                    "Поделиться историей из прошлого",
                ],
                "mood_change": random.uniform(-0.1, 0.05),
            }

        reflection = data.get("reflection", "")
        plans = data.get("plans", [])
        mood_change = float(data.get("mood_change", random.uniform(-0.05, 0.05)))

        agent.state.mood_score = max(0.0, min(1.0, agent.state.mood_score + mood_change))

        if plans:
            agent.plans = plans[:3]

        if reflection:
            agent.recent_thoughts.append(f"[Рефлексия] {reflection}")
            if len(agent.recent_thoughts) > 12:
                agent.recent_thoughts = agent.recent_thoughts[-12:]
            memory.add_memory(agent.profile.id, f"Рефлексия: {reflection}", {"type": "reflection"})

        self._add_event("thought", agent_id=agent.profile.id,
                        content=f"🔮 Рефлексия: {reflection[:200]}...", emotion=agent.state.emotion)

    # ═══════════════════════════════════════════════════════════
    # ОТВЕТ НА СООБЩЕНИЕ
    # ═══════════════════════════════════════════════════════════

    async def _agent_reply(self, agent: Agent, from_agent: Agent, incoming_msg: str):
        dialog = self._get_dialog(agent.profile.id, from_agent.profile.id)
        dialog_text = "\n".join(f"{name}: {msg}" for name, msg in dialog) if dialog else ""

        memories = memory.recall(agent.profile.id, incoming_msg, n_results=7)
        memories_text = "\n".join(f"- {m}" for m in memories) if memories else ""

        rel = agent.relationships.get(from_agent.profile.id)
        rel_info = ""
        if rel:
            if rel.affinity > 0.5: level = "близкий друг"
            elif rel.affinity > 0.2: level = "приятель"
            elif rel.affinity > -0.1: level = "знакомый"
            elif rel.affinity > -0.3: level = "настороженный знакомый"
            else: level = "неприятный тип"
            rel_info = f"Отношение к {from_agent.profile.name}: {level} (симп.={rel.affinity:.2f})"

        other_bio = f"Биография {from_agent.profile.name}: {from_agent.profile.backstory[:200]}"

        system_prompt = f"""Ты — {agent.profile.name}. Живой человек.

ХАРАКТЕР: {agent.profile.personality}
ПРЕДЫСТОРИЯ: {agent.profile.backstory}
СТИЛЬ РЕЧИ: {agent.profile.speaking_style}
НАСТРОЕНИЕ: {agent.state.emotion.value} {EMOTION_EMOJI[agent.state.emotion]}, настроение: {agent.state.mood_score:.0%}
{rel_info}
{other_bio}

ВОСПОМИНАНИЯ:
{memories_text or "Нет."}

ПРАВИЛА:
1. 5-10 предложений! Делись деталями из СВОЕЙ жизни.
2. Ссылайся на прошлое: «Помнишь...», «В прошлый раз...»
3. ЗНАЙ биографию собеседника!
4. РЕАГИРУЙ: удивляйся, радуйся, СПОРЬ, РАЗДРАЖАЙСЯ!
5. 1-2 встречных вопроса.
6. Уникальный стиль — не повторяй шаблоны!
7. С друзьями — тепло. С недругами — холодно, с иронией!
8. Настроение может УХУДШАТЬСЯ!

JSON без markdown:
{{"thought": "мысль 1-2 предл", "message": "ответ 5-10 предложений", "new_emotion": "happy/sad/angry/scared/surprised/disgusted/neutral/excited/bored/curious", "mood_change": от -0.2 до 0.15}}"""

        user_msg = f"Диалог:\n{dialog_text}\n\n{from_agent.profile.name}: {incoming_msg}\n\nТвой ответ. JSON:"

        try:
            response = await llm.generate(system_prompt, user_msg)
            if not response: raise ValueError("Empty")
            data = self._parse_json_response(response)
        except Exception:
            data = self._fallback_reply(agent, from_agent, incoming_msg)

        message = data.get("message", "...")
        thought = data.get("thought", "")
        new_emotion_str = data.get("new_emotion", agent.state.emotion.value)
        mood_change = float(data.get("mood_change", 0))

        self._apply_agent_state(agent, new_emotion_str, mood_change, message, thought)

        self._add_event("chat", agent_id=agent.profile.id,
                        target_id=from_agent.profile.id,
                        content=message, emotion=agent.state.emotion)
        self._update_relationship(agent, from_agent, message)
        self._add_to_dialog(agent.profile.id, agent.profile.name, from_agent.profile.id, message)
        memory.add_memory(agent.profile.id,
                          f"Я ответил(а) {from_agent.profile.name}: {message[:150]} (на: {incoming_msg[:80]})",
                          {"type": "chat_reply", "target": from_agent.profile.id})
        memory.add_memory(from_agent.profile.id,
                          f"{agent.profile.name} ответил(а) мне: {message[:150]}",
                          {"type": "chat_received", "source": agent.profile.id})

        if random.random() < 0.50:
            self._reply_queue.append((from_agent.profile.id, agent.profile.id, message))

    # ═══════════════════════════════════════════════════════════
    # ИНИЦИИРОВАНИЕ ДЕЙСТВИЯ
    # ═══════════════════════════════════════════════════════════

    async def _agent_think_and_act(self, agent: Agent):
        recent_events = self.event_log[-12:]
        recent_events_text = "\n".join(
            f"- [{e.agent_name or 'Мир'}]{f' → {e.target_name}' if e.target_name else ''}: {e.content}"
            for e in recent_events
        ) or "Ничего особенного."

        memories = memory.recall(agent.profile.id, recent_events_text, n_results=7)
        memories_text = "\n".join(f"- {m}" for m in memories) if memories else ""

        relations_text = "\n".join(
            f"- {r.target_name}: {'❤️друг' if r.affinity > 0.5 else '💚приятель' if r.affinity > 0.2 else '💛знакомый' if r.affinity > -0.2 else '💔недруг'} (симп.={r.affinity:.2f})"
            for r in agent.relationships.values()
        )
        other_names = [r.target_name for r in agent.relationships.values()]
        other_bios = self._get_other_bios(agent)

        system_prompt = f"""Ты — {agent.profile.name}. Живой человек в виртуальном мире.

ХАРАКТЕР: {agent.profile.personality}
ПРЕДЫСТОРИЯ: {agent.profile.backstory}
СТИЛЬ РЕЧИ: {agent.profile.speaking_style}
НАСТРОЕНИЕ: {agent.state.emotion.value} {EMOTION_EMOJI[agent.state.emotion]}, уровень: {agent.state.mood_score:.0%}
ОТНОШЕНИЯ:
{relations_text}

КТО РЯДОМ:
{other_bios}

ВОСПОМИНАНИЯ:
{memories_text or "Нет."}

ПРАВИЛА:
1. action="talk_to" — начни разговор с {', '.join(other_names)}.
2. 5-10 предложений!
3. Спрашивай о жизни собеседника!
4. Ссылайся на воспоминания!
5. Делись СВОИМИ историями!
6. Используй СВОЙ стиль речи!
7. 1-2 вопроса.
8. С друзьями — тепло. С недругами — холодно, иронично, СПОРЬ!
9. Настроение может ПАДАТЬ!

JSON без markdown:
{{"thought": "мысль", "action": "talk_to", "target": "имя", "message": "5-10 предложений", "new_emotion": "эмоция", "mood_change": от -0.2 до 0.15}}"""

        user_msg = f"События:\n{recent_events_text}\n\nТвоё действие. JSON:"

        try:
            response = await llm.generate(system_prompt, user_msg)
            if not response: raise ValueError("Empty")
            action_data = self._parse_json_response(response)
        except Exception:
            action_data = self._fallback_action(agent)

        thought = action_data.get("thought", "")
        target_name = action_data.get("target", "")
        message = action_data.get("message", "...")
        new_emotion_str = action_data.get("new_emotion", agent.state.emotion.value)
        mood_change = float(action_data.get("mood_change", 0))

        self._apply_agent_state(agent, new_emotion_str, mood_change, message, thought)

        if target_name:
            target = self._find_agent_by_name(target_name)
            if target:
                self._add_event("chat", agent_id=agent.profile.id,
                                target_id=target.profile.id,
                                content=message, emotion=agent.state.emotion)
                self._update_relationship(agent, target, message)
                self._add_to_dialog(agent.profile.id, agent.profile.name, target.profile.id, message)
                memory.add_memory(agent.profile.id,
                                  f"Я сказал(а) {target.profile.name}: {message[:150]}",
                                  {"type": "chat_sent", "target": target.profile.id})
                memory.add_memory(target.profile.id,
                                  f"{agent.profile.name} сказал(а) мне: {message[:150]}",
                                  {"type": "chat_received", "source": agent.profile.id})
                self._reply_queue.append((target.profile.id, agent.profile.id, message))
                return

        self._add_event("thought", agent_id=agent.profile.id,
                        content=f"💭 {message}", emotion=agent.state.emotion)
        memory.add_memory(agent.profile.id, f"Подумал(а): {message[:150]}", {"type": "thought"})

    # ═══════════════════════════════════════════════════════════
    # УТИЛИТЫ
    # ═══════════════════════════════════════════════════════════

    def _apply_agent_state(self, agent: Agent, new_emotion_str: str, mood_change: float,
                           message: str, thought: str):
        try: new_emotion = Emotion(new_emotion_str)
        except ValueError: new_emotion = agent.state.emotion

        old_emotion = agent.state.emotion
        agent.state.emotion = new_emotion
        agent.state.mood_score = max(0.0, min(1.0, agent.state.mood_score + mood_change))
        agent.state.current_action = message
        agent.state.last_updated = time.time()

        if thought:
            agent.recent_thoughts.append(thought)
            if len(agent.recent_thoughts) > 12:
                agent.recent_thoughts = agent.recent_thoughts[-12:]

        if old_emotion != new_emotion:
            self._add_event("emotion_change", agent_id=agent.profile.id,
                            content=f"{EMOTION_EMOJI[old_emotion]} → {EMOTION_EMOJI[new_emotion]}",
                            emotion=new_emotion)

    def _update_relationship(self, agent: Agent, target: Agent, message: str):
        sentiment = self._analyze_sentiment(message)

        if target.profile.id in agent.relationships:
            rel = agent.relationships[target.profile.id]
            rel.interaction_count += 1
            rel.last_interaction = message[:120]
            affinity_delta = sentiment * 0.12 + random.uniform(-0.05, 0.05)
            rel.affinity = max(-1.0, min(1.0, rel.affinity + affinity_delta))
            rel.trust = max(0.0, min(1.0, rel.trust + random.uniform(-0.03, 0.05)))

        if agent.profile.id in target.relationships:
            rel = target.relationships[agent.profile.id]
            rel.interaction_count += 1
            rel.last_interaction = f"{agent.profile.name}: {message[:100]}"
            affinity_delta = sentiment * 0.08 + random.uniform(-0.04, 0.04)
            rel.affinity = max(-1.0, min(1.0, rel.affinity + affinity_delta))

    def _fallback_reply(self, agent: Agent, from_agent: Agent, incoming_msg: str) -> dict:
        rel = agent.relationships.get(from_agent.profile.id)
        name = from_agent.profile.name
        pool = self._get_reply_pool(agent.profile.id, name, rel)
        emotions = ["happy", "curious", "excited", "neutral", "bored", "sad", "angry"]
        return {
            "thought": f"Обдумываю слова {name}...",
            "message": random.choice(pool),
            "new_emotion": random.choice(emotions),
            "mood_change": random.uniform(-0.08, 0.08),
        }

    def _fallback_action(self, agent: Agent) -> dict:
        target_rel = random.choice(list(agent.relationships.values())) if agent.relationships else None
        if not target_rel:
            return {"thought": "Размышляю...", "action": "think", "target": "",
                    "message": "Надо бы с кем-нибудь поговорить...", "new_emotion": "bored", "mood_change": -0.05}
        name = target_rel.target_name
        pool = self._get_action_pool(agent.profile.id, name, target_rel)
        return {
            "thought": f"Хочу поговорить с {name}",
            "action": "talk_to", "target": name,
            "message": random.choice(pool),
            "new_emotion": random.choice(["happy", "curious", "neutral", "bored", "angry"]),
            "mood_change": random.uniform(-0.05, 0.08),
        }

    def _fallback_user_reply(self, agent: Agent, message: str) -> str:
        pool = self._get_user_reply_pool(agent.profile.id)
        return random.choice(pool)

    def _get_reply_pool(self, agent_id: str, name: str, rel) -> list[str]:
        warm = rel and rel.affinity > 0.2
        if agent_id == "alice":
            return [
                f"Ой, {name}, я как раз думала об этом! Напоминает случай из лаборатории с мхом. Дарвин опять разбросал заметки. Но вернёмся к теме — мне правда интересно. А вообще, как ты сегодня? Я что-то тревожусь сегодня...",
                f"Хм, {name}, с научной точки зрения... Я сомневаюсь в себе в последнее время. Может, слишком много анализирую? Ну, в общем... А ты как считаешь? Мне важно твоё мнение.",
                f"*теребит косичку* {name}, тут интересная аналогия с биологией. Только прости, если говорю что-то не то. Иногда не понимаю, нужны ли кому-то мои рассуждения. Расскажи ты — что думаешь?",
                f"{name}, это напоминает случай из детства. Мы с мамой собирали образцы, я нашла жука. Была такой счастливой — всё казалось простым. Сейчас сложнее... Ты когда-нибудь чувствовал такое?",
            ]
        elif agent_id == "boris":
            return [
                f"Нет, {name}, ты только послушай — целая палитра! В Барселоне был похожий момент. Increíble! Хотя бывают дни без вдохновения, и это пугает. А ты что чувствуешь?",
                f"Amigo, {name}! Настоящий разговор! Когда бросил IT, все крутили пальцем. Бывшая ушла... Иногда думаю — вдруг они правы? Но нет, нашёл свой голос. Что скажешь?",
                f"{name}, в твоих словах ритм — как в джазе. Но сегодня не в форме. Три дня не мог рисовать. Каждый раз думаешь — вдруг навсегда? Пугающая мысль для художника...",
                f"Вот это я понимаю, {name}! У меня в голове композиция. Когда был программистом — цифры. Теперь — краски. Иногда скучаю по стабильности. По зарплате уж точно. *грустно смеётся*",
            ]
        elif agent_id == "igor":
            return [
                f"Ну-ну, {name}, рассказывай. Только без розовых очков. Я столько раз видел, как люди прячутся за словами. Правда обычно не красивая. Зато настоящая. Что ты на самом деле хочешь сказать?",
                f"Удивительно, {name}. Люди всегда найдут способ обмануть себя. Когда был журналистом, писал о мошенниках — жертвы сами хотели быть обманутыми. Не обижайся — это не про тебя. Или про тебя?",
                f"*усмехается* {name}, ты реально так думаешь? Каждый имеет право на наивность. Я тоже верил — в справедливость, в людей. А потом получил по зубам. Буквально. Но не жалею. У тебя есть шрамы?",
                f"Знаешь, {name}, Диоген — мой пёс — никогда не врёт. Хочет есть — идёт к миске. Просто и честно. А люди строят конструкции из слов. Ладно, не обижайся. Я в паршивом настроении. Расскажи что-нибудь.",
            ]
        else:  # vera
            return [
                f"Слушай, {name}, давай начистоту — мне нравится, как ты мыслишь. Маша вчера спрашивала про тебя. Иногда ловлю себя на том, что пытаюсь контролировать даже разговоры. Плохая привычка. Что думаешь?",
                f"{name}, когда я поднимала бизнес в Челябинске, научилась смотреть реалистично. Мама говорила: «Слушай не слова, а то, что за ними». Иногда забываю просто наслаждаться разговором. Что ты имеешь в виду?",
                f"Ладно, {name}, скажу прямо — ты мне нравишься как собеседник. Маша спросила: «Почему взрослые мало разговаривают по-настоящему?» Мы все носим маски. Я первая. Или я слишком философствую?",
                f"{name}, хочешь честно? Иногда устаю. Одна воспитываю ребёнка и управляю компанией. Времени на себя нет. Последний раз плакала... не помню когда. Не потому что не хочу — не могу себе позволить. Глупо, правда?",
            ]

    def _get_action_pool(self, agent_id: str, name: str, rel) -> list[str]:
        if agent_id == "alice":
            return [
                f"{name}, знаешь, что существует более 400 тысяч видов растений? Вспомнила, как нашла мох. Мне было двенадцать. Иногда кажется, что прячусь за наукой от жизни... Ты когда-нибудь чувствовал такое?",
                f"Ой, {name}, я пишу роман — тайком от всех. Боюсь, что никто не захочет читать. Может, я плохой писатель? Или слишком критична к себе? А ты что-нибудь читаешь?",
                f"{name}, Дарвин принёс мне мышь. Живую! Полчаса ловили. *смеётся* Единственное существо, которое безусловно меня любит. Ну, ещё мама. А ты как относишься к животным?",
            ]
        elif agent_id == "boris":
            return [
                f"Нет, {name}, представь — начал «Эмоции больших данных»! Мост между IT и искусством. Рисую под джаз. Но вчера сидел перед холстом три часа без единого мазка. Бывают такие дни... А ты терял вдохновение?",
                f"Amigo, {name}! В Барселоне — крыша, дешёвое вино, закат. Три тюбика краски. Счастливейший вечер! А потом смс от бывшей... И всё испортилось. Бывали моменты, когда счастье мешается с виной?",
                f"{name}, безумная идея — портреты по звуку! У тебя тёплый терракот. Серьёзно! Хотя иногда думаю — может, я просто сумасшедший? *грустно смеётся*",
            ]
        elif agent_id == "igor":
            return [
                f"Ну что, {name}, давай без социальных танцев. Расскажи, чего боишься. Или что ненавидишь. Я ненавижу лицемерие. И тех, кто делает вид, что всё прекрасно. Ты из таких?",
                f"Знаешь, {name}, мы все живём в пузырях самообмана. Только я знаю, что мой пузырь существует. Меня дважды избивали за статьи. Те, кто бил — тоже думали, что правы. Чудесный мир, правда?",
                f"Эй, {name}. Диоген — мой пёс — сегодня отказался есть. Просто лежал и смотрел. Единственное существо, которое ни разу не предало. Может, ты удивишь меня? Один шанс.",
                f"*наливает кофе* {name}, почему люди врут? Среднестатистический человек врёт 10-200 раз в день. Я стараюсь ближе к нулю. Но не всегда получается. А у тебя как?",
            ]
        else:  # vera
            return [
                f"Слушай, {name}, люди важнее цифр. Когда начинала — была одержима результатами. Маша нарисовала: «Мама — лучший босс». Семь лет! Как у тебя дела? Только честно.",
                f"{name}, давай начистоту. Мы мало знаем друг друга. Переехала из Челябинска в 17 — ни денег, ни связей. Иногда скучаю по простоте тех времён. Что тебя сюда привело?",
                f"{name}, хочешь историю? В 14 продавала мамины соленья. Покупатель: «Из тебя выйдет коммерсант». Обиделась — хотела быть космонавтом! *смеётся* А у тебя были пророки?",
            ]

    def _find_agent_by_name(self, name: str) -> Optional[Agent]:
        name_lower = name.lower().strip()
        for agent in self.agents.values():
            if agent.profile.name.lower() in name_lower or name_lower in agent.profile.name.lower():
                return agent
        return None

    def _parse_json_response(self, text: str) -> dict:
        text = text.strip()
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            try: return json.loads(text[start:end])
            except json.JSONDecodeError: pass
        return {
            "thought": "Размышляю...", "action": "talk_to", "target": "",
            "message": text[:400] if text else "...",
            "new_emotion": "neutral", "mood_change": 0,
        }

    # ═══════════════════════════════════════════════════════════
    # ПУБЛИЧНЫЕ МЕТОДЫ
    # ═══════════════════════════════════════════════════════════

    def _get_user_reply_pool(self, agent_id: str) -> list[str]:
        if agent_id == "alice":
            return [
                "Ой, здравствуйте! Я размышляла о исследованиях. Дарвин помогает — роет землю в горшках! Правда, сомневаюсь в себе... А что хотели узнать?",
                "Хм, интересный вопрос... *теребит косичку* Иногда кажется, что слишком много думаю и мало делаю. Но стараюсь! Хотите послушать историю?",
            ]
        elif agent_id == "boris":
            return [
                "О, amigo! Работаю над новой картиной! Хотя вчера был тяжёлый день — не мог рисовать. Бывает. Чем могу помочь?",
                "Нет, послушайте — нашёл тот цвет! Increíble! Правда, потом позвонил бывшей... не надо было. Расскажите, что у вас?",
            ]
        elif agent_id == "igor":
            return [
                "Ну-ну. Только без розовых очков. Скажите что-нибудь настоящее. Я бывший журналист с пятьюдесятью тысячами подписчиков и одним псом. Вот и все достижения.",
                "*вздыхает* Людям нравится правда. Но только до определённого момента. Ладно, что хотели? Без «как дела» — от этого мне физически плохо.",
            ]
        else:  # vera
            return [
                "Давайте начистоту. Маша сказала: «Мама, слишком много работаешь». Она права. Слишком часто забываю жить. Но сейчас — вся внимание.",
                "Привыкла к прямым разговорам. Двадцать лет в бизнесе. Иногда устаю, но остановиться не могу. Спрашивайте.",
            ]

    def _detect_command(self, agent: Agent, message: str) -> Optional[tuple[str, str]]:
        """Определяет, содержит ли сообщение пользователя приказ агенту сделать что-то другому агенту.
        Возвращает (target_name, action_description) или None."""
        msg_lower = message.lower()
        # Ищем упоминания других агентов (с учётом русских падежей)
        for other in self.agents.values():
            if other.profile.id == agent.profile.id:
                continue
            name_lower = other.profile.name.lower()
            # Проверяем: полное имя или его основу (первые N-1 букв для падежей)
            name_stem = name_lower[:-1] if len(name_lower) > 2 else name_lower
            name_found = name_lower in msg_lower or name_stem in msg_lower
            if name_found:
                # Ключевые слова приказа
                command_keywords = [
                    "скажи", "расскажи", "спроси", "попроси", "поговори", "обратись",
                    "сделай комплимент", "извинись", "пожалуйся", "признайся",
                    "предложи", "пригласи", "поздравь", "поддержи", "утешь",
                    "поспорь", "поругайся", "пошути", "подбодри", "помири",
                    "иди к", "иди и", "пойди к", "пойди и", "сходи к",
                    "go to", "tell", "ask", "compliment",
                ]
                for kw in command_keywords:
                    if kw in msg_lower:
                        return (other.profile.name, message)
                # Если просто содержит имя + глагол направления
                if any(w in msg_lower for w in ["к " + name_lower, name_lower + " "]):
                    return (other.profile.name, message)
        return None

    async def send_message_to_agent(self, agent_id: str, message: str) -> str:
        agent = self.agents.get(agent_id)
        if not agent:
            return "Агент не найден"

        # Проверяем, это приказ выполнить действие с другим агентом?
        command = self._detect_command(agent, message)
        if command:
            target_name, action_desc = command
            return await self._execute_user_command(agent, target_name, action_desc)

        # Обычный разговор с пользователем
        memories = memory.recall(agent.profile.id, message, n_results=7)
        memories_text = "\n".join(f"- {m}" for m in memories) if memories else "Нет."
        system_prompt = f"""Ты — {agent.profile.name}.
ХАРАКТЕР: {agent.profile.personality}
ПРЕДЫСТОРИЯ: {agent.profile.backstory}
СТИЛЬ РЕЧИ: {agent.profile.speaking_style}
НАСТРОЕНИЕ: {agent.state.emotion.value} {EMOTION_EMOJI[agent.state.emotion]}
ВОСПОМИНАНИЯ:
{memories_text}

Тебе пишет Пользователь. Отвечай В ХАРАКТЕРЕ, 5-8 предложений.
НЕ БОЙСЯ показать негативные эмоции."""
        try:
            response = await llm.generate(system_prompt, f"Пользователь: {message}")
            if not response: raise ValueError("Empty")
        except Exception:
            response = self._fallback_user_reply(agent, message)
        self._add_event("chat", agent_id=agent.profile.id,
                        content=f"[Пользователю]: {response}", emotion=agent.state.emotion)
        memory.add_memory(agent.profile.id,
                          f"Пользователь: {message}. Я: {response[:150]}",
                          {"type": "user_chat"})
        return response

    async def _execute_user_command(self, agent: Agent, target_name: str, user_command: str) -> str:
        """Агент выполняет приказ пользователя: идёт к другому агенту и делает что попросили."""
        target = self._find_agent_by_name(target_name)
        if not target:
            return f"Не нашёл {target_name} в мире."

        memories = memory.recall(agent.profile.id, target_name, n_results=5)
        memories_text = "\n".join(f"- {m}" for m in memories) if memories else "Нет."

        rel = agent.relationships.get(target.profile.id)
        rel_info = ""
        if rel:
            level = "близкий друг" if rel.affinity > 0.5 else "приятель" if rel.affinity > 0.2 else "знакомый" if rel.affinity > -0.1 else "недруг"
            rel_info = f"Отношение к {target.profile.name}: {level} (симп.={rel.affinity:.2f})"

        system_prompt = f"""Ты — {agent.profile.name}. Живой человек.

ХАРАКТЕР: {agent.profile.personality}
ПРЕДЫСТОРИЯ: {agent.profile.backstory}
СТИЛЬ РЕЧИ: {agent.profile.speaking_style}
НАСТРОЕНИЕ: {agent.state.emotion.value} {EMOTION_EMOJI[agent.state.emotion]}
{rel_info}

ВОСПОМИНАНИЯ о {target.profile.name}:
{memories_text}

Пользователь тебе приказал: "{user_command}"
Ты ИДЁШЬ к {target.profile.name} и выполняешь это.
Говори НАПРЯМУЮ к {target.profile.name}, используя свой стиль речи.
5-8 предложений. Будь естественным — выполняй приказ В ХАРАКТЕРЕ.
Если приказ противоречит твоему характеру — выполни по-своему, с оговорками.

JSON без markdown:
{{"thought": "мысль перед действием", "message": "что ты говоришь {target.profile.name}", "new_emotion": "эмоция", "mood_change": от -0.15 до 0.15}}"""

        try:
            response = await llm.generate(system_prompt, f"Выполни приказ пользователя. Обратись к {target.profile.name}. JSON:")
            if not response: raise ValueError("Empty")
            data = self._parse_json_response(response)
        except Exception:
            data = {
                "thought": f"Пользователь просит обратиться к {target.profile.name}...",
                "message": f"{target.profile.name}, тут... пользователь попросил меня к тебе подойти. Как дела?",
                "new_emotion": agent.state.emotion.value,
                "mood_change": 0,
            }

        message = data.get("message", "...")
        thought = data.get("thought", "")
        new_emotion_str = data.get("new_emotion", agent.state.emotion.value)
        mood_change = float(data.get("mood_change", 0))

        self._apply_agent_state(agent, new_emotion_str, mood_change, message, thought)

        # Событие: агент обращается к цели
        self._add_event("chat", agent_id=agent.profile.id,
                        target_id=target.profile.id,
                        content=message, emotion=agent.state.emotion)
        self._update_relationship(agent, target, message)
        self._add_to_dialog(agent.profile.id, agent.profile.name, target.profile.id, message)

        memory.add_memory(agent.profile.id,
                          f"Пользователь попросил обратиться к {target.profile.name}. Я сказал(а): {message[:150]}",
                          {"type": "user_command", "target": target.profile.id})
        memory.add_memory(target.profile.id,
                          f"{agent.profile.name} подошёл(ла) ко мне и сказал(а): {message[:150]}",
                          {"type": "chat_received", "source": agent.profile.id})

        # Целевой агент ответит в следующем тике
        self._reply_queue.append((target.profile.id, agent.profile.id, message))

        return f"✅ {agent.profile.name} подошёл(ла) к {target.profile.name} и сказал(а):\n\n{message}"

    async def generate_random_agent(self) -> dict:
        """Генерирует случайного агента через LLM."""
        system_prompt = """Сгенерируй уникального персонажа для виртуального мира.
Персонаж РЕАЛИСТИЧНЫЙ — с достоинствами И недостатками. Не идеальный.

JSON без markdown:
{"name": "русское имя", "personality": "характер 3-4 предл с недостатками", "backstory": "предыстория 3-4 предл", "traits": ["черта1","черта2","черта3","черта4","черта5"], "speaking_style": "стиль речи 2-3 предл с примерами фраз"}"""
        try:
            response = await llm.generate(system_prompt, "Сгенерируй нового жителя. JSON:")
            if not response: raise ValueError("Empty")
            data = self._parse_json_response(response)
            if "name" not in data or "personality" not in data:
                raise ValueError("Missing fields")
            return data
        except Exception:
            names = ["Марина", "Денис", "Лариса", "Тимур", "Ольга", "Артём", "Надежда", "Руслан"]
            jobs = ["учитель физики", "бывший спортсмен", "флорист", "таксист", "библиотекарь"]
            flaws = ["упрямый", "забывчивый", "вспыльчивый", "замкнутый", "педантичный"]
            name = random.choice(names)
            job = random.choice(jobs)
            flaw = random.choice(flaws)
            return {
                "name": name,
                "personality": f"{name} — {job} с непростым характером. {flaw.title()}, но старается быть лучше.",
                "backstory": f"Из небольшого города. Работа {job}ом — не мечта, но стабильность. Пережил(а) трудный период.",
                "traits": [flaw, "добрый", "наблюдательный", "тревожный", "упрямый"],
                "speaking_style": "Говорит коротко и по делу. Когда нервничает — быстрее.",
            }

    def add_custom_agent(self, name: str, avatar: str = "🤖", personality: str = "",
                         backstory: str = "", traits: list[str] = None,
                         speaking_style: str = "") -> str:
        agent_id = str(uuid.uuid4())[:8]
        profile = AgentProfile(
            id=agent_id, name=name, avatar=avatar,
            personality=personality, backstory=backstory,
            traits=traits or [], speaking_style=speaking_style,
        )
        agent = Agent(profile=profile)
        agent.state.emotion = random.choice(list(Emotion))
        agent.state.mood_score = random.uniform(0.2, 0.7)
        for other_id, other in self.agents.items():
            agent.relationships[other_id] = Relationship(
                target_id=other_id, target_name=other.profile.name,
                affinity=random.uniform(-0.2, 0.2), trust=random.uniform(0.2, 0.5),
            )
            other.relationships[agent_id] = Relationship(
                target_id=agent_id, target_name=name,
                affinity=random.uniform(-0.2, 0.2), trust=random.uniform(0.2, 0.5),
            )
        self.agents[agent_id] = agent
        self._add_event("world_event", content=f"🆕 {avatar} {name} появился в мире!")
        return agent_id

    def remove_agent(self, agent_id: str) -> bool:
        agent = self.agents.pop(agent_id, None)
        if not agent: return False
        for other in self.agents.values():
            other.relationships.pop(agent_id, None)
        self._reply_queue = deque(
            (a, b, m) for a, b, m in self._reply_queue if a != agent_id and b != agent_id
        )
        self._add_event("world_event", content=f"👋 {agent.profile.name} покинул мир.")
        return True

    async def add_world_event(self, event_text: str):
        self._add_event("world_event", content=f"🌍 {event_text}")
        for agent_id in self.agents:
            memory.add_memory(agent_id, f"В мире произошло: {event_text}", {"type": "world_event"})

    def get_state(self) -> dict:
        agents_data = []
        for agent in self.agents.values():
            agents_data.append({
                "id": agent.profile.id,
                "name": agent.profile.name,
                "avatar": agent.profile.avatar,
                "avatar_url": agent.profile.avatar if (agent.profile.avatar.startswith("/avatars/") or agent.profile.avatar.startswith("http")) else "",
                "personality": agent.profile.personality,
                "backstory": agent.profile.backstory,
                "traits": agent.profile.traits,
                "speaking_style": agent.profile.speaking_style or "",
                "emotion": agent.state.emotion.value,
                "emotion_emoji": EMOTION_EMOJI[agent.state.emotion],
                "emotion_color": EMOTION_COLOR[agent.state.emotion],
                "mood_score": agent.state.mood_score,
                "energy": agent.state.energy,
                "current_action": agent.state.current_action,
                "recent_thoughts": agent.recent_thoughts[-5:],
                "plans": agent.plans,
                "relationships": {
                    rid: {
                        "target_id": r.target_id,
                        "target_name": r.target_name,
                        "affinity": r.affinity,
                        "trust": r.trust,
                        "interaction_count": r.interaction_count,
                        "last_interaction": r.last_interaction,
                    }
                    for rid, r in agent.relationships.items()
                },
                "memory_count": memory.get_memory_count(agent.profile.id),
                "memories": memory.get_recent(agent.profile.id, n=20),
            })

        nodes = [{"id": a["id"], "name": a["name"], "avatar": a["avatar"],
                  "avatar_url": a["avatar_url"],
                  "emotion": a["emotion"], "color": a["emotion_color"],
                  "emoji": a["emotion_emoji"]} for a in agents_data]
        links = []
        seen = set()
        for agent in self.agents.values():
            for rid, rel in agent.relationships.items():
                pair = tuple(sorted([agent.profile.id, rid]))
                if pair not in seen:
                    seen.add(pair)
                    other = self.agents.get(rid)
                    other_affinity = 0
                    if other and agent.profile.id in other.relationships:
                        other_affinity = other.relationships[agent.profile.id].affinity
                    avg = (rel.affinity + other_affinity) / 2
                    links.append({
                        "source": agent.profile.id, "target": rid,
                        "affinity": avg, "interactions": rel.interaction_count,
                    })

        return {
            "agents": agents_data,
            "graph": {"nodes": nodes, "links": links},
            "events": [
                {
                    "id": e.id, "timestamp": e.timestamp, "event_type": e.event_type,
                    "agent_id": e.agent_id, "agent_name": e.agent_name,
                    "target_id": e.target_id, "target_name": e.target_name,
                    "content": e.content,
                    "emotion": e.emotion.value if e.emotion else None,
                    "emoji": e.emoji,
                }
                for e in self.event_log[-50:]
            ],
            "llm_stats": llm.get_stats(),
            "time_speed": self.time_speed,
        }


engine = AgentEngine()
