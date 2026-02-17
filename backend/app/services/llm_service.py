"""Сервис LLM — Yandex GPT (основной) + Gemini (fallback). Подсчёт токенов и стоимости."""
import httpx
import os
import asyncio
import time
from dotenv import load_dotenv

load_dotenv()

# Цены Yandex GPT Lite (руб за 1000 токенов)
YANDEX_PRICE_INPUT = 0.20
YANDEX_PRICE_OUTPUT = 0.40


class LLMService:
    def __init__(self):
        # Yandex GPT
        self.yandex_api_key = os.getenv("YANDEX_API_KEY", "")
        self.yandex_folder_id = os.getenv("YANDEX_FOLDER_ID", "")
        self.yandex_model = os.getenv("YANDEX_MODEL", "yandexgpt-lite")
        # Gemini fallback
        self.gemini_key = os.getenv("GEMINI_API_KEY", "")
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")

        self._client = httpx.AsyncClient(timeout=45.0)
        self._last_call_time = 0.0
        self._min_interval = 1.5  # 1.5 сек между вызовами (Gemini free = ~15 RPM)
        self.stats = {
            "yandex_calls": 0, "yandex_errors": 0,
            "gemini_calls": 0, "gemini_errors": 0,
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "total_cost_rub": 0.0,
        }
        self._start_time = time.time()
        self._last_report_time = time.time()
        self._yandex_disabled = False  # если 403 — отключаем до рестарта

    def _estimate_tokens(self, text: str) -> int:
        return max(1, len(text) // 3)

    def _log_tokens(self, system_prompt: str, user_message: str, response: str, provider: str):
        input_tokens = self._estimate_tokens(system_prompt + user_message)
        output_tokens = self._estimate_tokens(response)
        self.stats["total_input_tokens"] += input_tokens
        self.stats["total_output_tokens"] += output_tokens
        if provider == "yandex":
            cost = (input_tokens / 1000) * YANDEX_PRICE_INPUT + (output_tokens / 1000) * YANDEX_PRICE_OUTPUT
            self.stats["total_cost_rub"] += cost
        now = time.time()
        if now - self._last_report_time >= 60:
            self._last_report_time = now
            elapsed_min = (now - self._start_time) / 60
            total_tokens = self.stats["total_input_tokens"] + self.stats["total_output_tokens"]
            print(f"\n{'='*60}")
            print(f"📊 СТАТИСТИКА ТОКЕНОВ (за {elapsed_min:.1f} мин)")
            print(f"   Input:  {self.stats['total_input_tokens']} | Output: {self.stats['total_output_tokens']} | ВСЕГО: {total_tokens}")
            print(f"   💰 Yandex: {self.stats['total_cost_rub']:.4f} руб")
            print(f"   Yandex: {self.stats['yandex_calls']} ok / {self.stats['yandex_errors']} err | Gemini: {self.stats['gemini_calls']} ok / {self.stats['gemini_errors']} err")
            print(f"{'='*60}\n")

    async def _rate_limit(self):
        now = time.time()
        elapsed = now - self._last_call_time
        if elapsed < self._min_interval:
            await asyncio.sleep(self._min_interval - elapsed)
        self._last_call_time = time.time()

    async def generate(self, system_prompt: str, user_message: str) -> str:
        await self._rate_limit()

        # Yandex GPT (пропускаем если 403)
        if not self._yandex_disabled:
            try:
                result = await self._call_yandex(system_prompt, user_message)
                if result:
                    self._log_tokens(system_prompt, user_message, result, "yandex")
                    return result
            except Exception as e:
                self.stats["yandex_errors"] += 1
                print(f"[YandexGPT] Error: {e}")

        # Gemini fallback
        try:
            result = await self._call_gemini(system_prompt, user_message)
            if result:
                self._log_tokens(system_prompt, user_message, result, "gemini")
                return result
        except Exception as e:
            self.stats["gemini_errors"] += 1
            print(f"[Gemini] Error: {e}")

        return ""

    async def _call_yandex(self, system_prompt: str, user_message: str) -> str:
        if not self.yandex_api_key or not self.yandex_folder_id:
            raise ValueError("No Yandex credentials")
        url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
        # Для yandexgpt-lite НЕ нужен /latest (см. документацию Yandex)
        model_uri = f"gpt://{self.yandex_folder_id}/{self.yandex_model}"
        payload = {
            "modelUri": model_uri,
            "completionOptions": {
                "stream": False,
                "temperature": 0.88,
                "maxTokens": "600",
            },
            "messages": [
                {"role": "system", "text": system_prompt},
                {"role": "user", "text": user_message},
            ]
        }
        # Автоопределение типа ключа
        key = self.yandex_api_key.strip()
        if key.startswith("t1."):
            auth = f"Bearer {key}"
        else:
            auth = f"Api-Key {key}"
        headers = {
            "Authorization": auth,
            "Content-Type": "application/json",
            "x-folder-id": self.yandex_folder_id,
        }
        for attempt in range(3):
            resp = await self._client.post(url, json=payload, headers=headers)
            if resp.status_code == 429:
                wait = (attempt + 1) * 4
                print(f"[YandexGPT] Rate limited, retry {attempt+1}/3 in {wait}s...")
                await asyncio.sleep(wait)
                continue
            if resp.status_code == 403:
                body = resp.text[:400]
                print(f"\n{'='*60}")
                print(f"[YandexGPT] ❌ 403 FORBIDDEN!")
                print(f"  {body}")
                print(f"  👉 РЕШЕНИЕ:")
                print(f"     1) Зайди: https://console.yandex.cloud/")
                print(f"     2) Каталог: {self.yandex_folder_id}")
                print(f"     3) Права доступа → Назначить роль")
                print(f"     4) Добавь роль: ai.languageModels.user")
                print(f"     5) Сервисному аккаунту, от которого создан API-ключ")
                print(f"  ℹ️ Yandex GPT ОТКЛЮЧЁН до рестарта, работаем через Gemini")
                print(f"{'='*60}\n")
                self._yandex_disabled = True
                raise Exception("YandexGPT 403 — нет прав")
            if resp.status_code >= 400:
                body = resp.text[:300]
                print(f"[YandexGPT] HTTP {resp.status_code}: {body}")
                resp.raise_for_status()
            data = resp.json()
            self.stats["yandex_calls"] += 1
            return data["result"]["alternatives"][0]["message"]["text"]
        raise Exception("YandexGPT: 429 after retries")

    async def _call_gemini(self, system_prompt: str, user_message: str) -> str:
        if not self.gemini_key:
            raise ValueError("No GEMINI_API_KEY")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.gemini_model}:generateContent?key={self.gemini_key}"
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"parts": [{"text": user_message}]}],
            "generationConfig": {"temperature": 0.92, "maxOutputTokens": 600}
        }
        for attempt in range(5):
            resp = await self._client.post(url, json=payload)
            if resp.status_code == 429:
                wait = (attempt + 1) * 8  # 8, 16, 24, 32, 40 сек
                print(f"[Gemini] Rate limited (attempt {attempt+1}/5), retry in {wait}s...")
                await asyncio.sleep(wait)
                continue
            if resp.status_code >= 400:
                body = resp.text[:300]
                print(f"[Gemini] HTTP {resp.status_code}: {body}")
                resp.raise_for_status()
            data = resp.json()
            self.stats["gemini_calls"] += 1
            return data["candidates"][0]["content"]["parts"][0]["text"]
        raise Exception("Gemini: 429 after 5 retries")

    def get_stats(self) -> dict:
        s = self.stats.copy()
        s["total_tokens"] = s["total_input_tokens"] + s["total_output_tokens"]
        s["cost_rub_formatted"] = f"{s['total_cost_rub']:.4f}"
        return s


llm = LLMService()
