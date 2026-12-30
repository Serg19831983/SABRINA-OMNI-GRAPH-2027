
OMNI_GATEWAY_5060 = "http://127.0.0.1:5060"
OMNI_AUTH_HEADER = "Basic c2FicmluYToyMDI3"
import os, time, json, urllib.request, urllib.parse
from voice_bridge import ask_brain
TG_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
ALLOWED_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
def tg_api(method: str, params: dict = None) -> dict:
    url = f"https://api.telegram.org/bot{TG_TOKEN}/{method}"
    data = urllib.parse.urlencode(params or {}).encode("utf-8")
    with urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=35) as r:
        return json.loads(r.read().decode("utf-8"))
if __name__ == "__main__":
    if not TG_TOKEN:
        print("[INFO] Задайте TELEGRAM_BOT_TOKEN и TELEGRAM_CHAT_ID в переменных среды Windows.")
        raise SystemExit(0)
    offset = 0
    print("[OK] Telegram Bridge #8 запущен.")
    while True:
        try:
            updates = tg_api("getUpdates", {"offset": offset, "timeout": 25}).get("result", [])
            for u in updates:
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                chat_id = str(msg.get("chat", {}).get("id", ""))
                text = msg.get("text", "").strip()
                if ALLOWED_ID and chat_id != ALLOWED_ID:
                    continue
                if text:
                    reply = ask_brain(text)
                    tg_api("sendMessage", {"chat_id": chat_id, "text": reply[:4000]})
        except Exception as e:
            time.sleep(3)