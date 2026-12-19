import json, os, time
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

ROOT = os.path.dirname(os.path.abspath(__file__))
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
last_submit = {}

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/application":
            return self.send_json(404, {"error": "Not found"})
        if not BOT_TOKEN or not CHAT_ID:
            return self.send_json(500, {"error": "Telegram-бот ще не налаштований"})
        ip = self.client_address[0]
        now = time.time()
        if now - last_submit.get(ip, 0) < 20:
            return self.send_json(429, {"error": "Зачекай трохи перед наступною заявкою"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 16000:
                return self.send_json(413, {"error": "Некоректний розмір анкети"})
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            required = ["nickname", "age", "position", "contact", "online", "motivation"]
            if any(not str(data.get(k, "")).strip() for k in required) or not data.get("consent"):
                return self.send_json(400, {"error": "Заповни обов'язкові поля та підтверди згоду"})
            age = int(data["age"])
            if age < 13 or age > 99:
                return self.send_json(400, {"error": "Перевір вік"})
            allowed = {"Модератор", "Адміністратор", "Дизайнер", "Менеджер", "Відеомейкер", "Помічник керівника"}
            if data["position"] not in allowed:
                return self.send_json(400, {"error": "Невідома посада"})
            def v(key, limit=1200):
                return escape(str(data.get(key, "—")).strip())[:limit]
            message = (
                "📩 <b>НОВА ЗАЯВКА — METROSHOP × VLAD</b>\n"
                "━━━━━━━━━━━━━━━━━━\n"
                f"🎮 Нікнейм: <b>{v('nickname', 100)}</b>\n"
                f"🎂 Вік: {age}\n"
                f"🎯 Посада: <b>{v('position', 100)}</b>\n"
                f"✈️ Telegram: {v('contact', 120)}\n"
                f"⏰ Онлайн: {v('online', 100)}\n"
                f"📚 Досвід: {v('experience', 100)}\n"
                f"💡 Навички: {v('skills', 300)}\n"
                f"📝 Мотивація: {v('motivation', 1500)}"
            )
            payload = json.dumps({"chat_id": CHAT_ID, "text": message, "parse_mode": "HTML"}).encode()
            req = Request(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", data=payload,
                          headers={"Content-Type": "application/json"})
            with urlopen(req, timeout=15) as response:
                result = json.loads(response.read().decode())
            if not result.get("ok"):
                return self.send_json(502, {"error": "Telegram не прийняв повідомлення"})
            last_submit[ip] = now
            return self.send_json(200, {"ok": True})
        except (ValueError, KeyError, UnicodeDecodeError):
            return self.send_json(400, {"error": "Перевір правильність заповнення анкети"})
        except (URLError, HTTPError, TimeoutError):
            return self.send_json(502, {"error": "Не вдалося зв'язатися з Telegram"})

if __name__ == "__main__":
    print("MetroShop x Vlad recruitment: http://localhost:8000")
    if not BOT_TOKEN or not CHAT_ID:
        print("УВАГА: задай TELEGRAM_BOT_TOKEN і TELEGRAM_CHAT_ID перед запуском.")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
