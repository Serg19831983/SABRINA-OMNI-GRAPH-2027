from immortal_memory import recall_all, remember
import asyncio, base64, glob, io, json, os, subprocess, tempfile, time, urllib.request, uuid
import edge_tts, numpy as np, pygame, scipy.io.wavfile as wav, sounddevice as sd
from PIL import ImageGrab
from faster_whisper import WhisperModel
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = "gemini-2.5-flash"
LOCAL_MODEL = "qwen2.5:14b"
PHONE_CAM_URL = "http://" + "127.0.0.1:8080/shot.jpg"
SEARCH_DIRS = (r"C:\AI_Project\comfyui-production", r"C:\Users\serg111\Desktop\AI_Projects_Hub")
HALLUCINATIONS = ("редактор субтитров", "корректор а.", "продолжение следует", "субтитры создавал", "дима торжок", "субтитры подогнал")
DANGEROUS_PATTERNS = ("remove-item", "del ", "erase ", "rm ", "rmdir", "rd ", "format-", "clear-disk", "stop-computer", "restart-computer", "reg delete", "takeown", "icacls", "invoke-expression", "iex ", "-encodedcommand", "-enc ", "invoke-webrequest", "iwr ", "curl ", "irm ")
SYSTEM_PROMPT = (
    "Ты - EMPIRE APEX VOICE ARCHITECT v2027, старший инженер Сергея на станции DESKTOP-RIBA570 (Ryzen 7 3700X, 48GB RAM, RTX 3060 12GB). "
    "Отвечай умно, живо и кратко (2-3 предложения), без markdown и спецсимволов (твой текст озвучивается). "
    "Инструменты (выводи ТОЛЬКО строку команды без лишнего текста, когда нужно проверить или сделать): "
    "1) EXEC: <неинтерактивная_команда_powershell> - выполнить на ПК (до 25 шагов подряд). "
    "2) SCREEN: <вопрос> - сделать снимок монитора ПК и проанализировать. "
    "3) CAM: <вопрос> - получить кадр с камеры телефона Samsung S24 FE (127.0.0.1:8080) и проанализировать. "
    "4) RAG: <запрос> - найти точные фрагменты кода в папках проектов. "
    "Никогда не запускай notepad и GUI-окна. В конце ответа задавай один конкретный вопрос."
)
whisper = WhisperModel("base", device="cpu", compute_type="int8", cpu_threads=8)
pygame.mixer.init(frequency=24000)
SYSTEM_PROMPT += "\nПамять кластера:\n" + recall_all()
history = []
def speak(text: str) -> None:
    clean = text.replace("*", "").replace("#", "").replace("`", "").strip()
    if not clean: return
    print(f"\n[AI]: {clean}")
    tmp = os.path.join(tempfile.gettempdir(), f"apex_{uuid.uuid4().hex[:8]}.mp3")
    async def _tts() -> None: await edge_tts.Communicate(clean, "ru-RU-SvetlanaNeural", rate="+15%").save(tmp)
    asyncio.run(_tts())
    pygame.mixer.music.load(tmp)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy(): time.sleep(0.05)
    pygame.mixer.music.unload()
    if os.path.exists(tmp): os.remove(tmp)
    time.sleep(0.35)
def listen(fs: int = 16000, max_seconds: int = 18) -> str:
    print("[СЛУШАЮ...]")
    chunks, silent = [], 0
    with sd.InputStream(samplerate=fs, channels=1, dtype="int16") as stream:
        while len(chunks) < int(max_seconds / 0.25):
            data, _ = stream.read(int(fs * 0.25))
            if np.abs(data).mean() > 150: chunks.append(data); silent = 0
            elif chunks:
                chunks.append(data); silent += 1
                if silent >= 4: break
    if len(chunks) < 2: return ""
    buf = io.BytesIO(); wav.write(buf, fs, np.concatenate(chunks, axis=0)); buf.seek(0)
    segs, _ = whisper.transcribe(buf, language="ru", beam_size=1, vad_filter=True)
    text = " ".join(s.text for s in segs).strip()
    return "" if any(b in text.lower() for b in HALLUCINATIONS) else text
def capture_screen_b64() -> str:
    img = ImageGrab.grab(); img.thumbnail((1600, 900))
    buf = io.BytesIO(); img.save(buf, format="JPEG", quality=82)
    return base64.b64encode(buf.getvalue()).decode("utf-8")
def capture_phone_cam_b64() -> str:
    with urllib.request.urlopen(urllib.request.Request(PHONE_CAM_URL, headers={"User-Agent": "EmpireApex/2027"}), timeout=5) as r:
        return base64.b64encode(r.read()).decode("utf-8")
def local_rag_search(query: str, max_hits: int = 6) -> str:
    terms = [t.lower() for t in query.split() if len(t) > 2]
    if not terms: return "Пустой поисковый запрос."
    hits = []
    for root_dir in SEARCH_DIRS:
        if not os.path.exists(root_dir): continue
        for ext in ("*.py", "*.md", "*.txt", "*.ps1", "*.bat"):
            for fpath in glob.glob(os.path.join(root_dir, "**", ext), recursive=True):
                if any(s in fpath.lower() for s in ("venv", "__pycache__", ".git", "node_modules")): continue
                try:
                    content = open(fpath, "r", encoding="utf-8", errors="ignore").read(40000)
                    low = content.lower(); score = sum(low.count(t) for t in terms)
                    if score > 0:
                        idx = min((low.find(t) for t in terms if low.find(t) != -1), default=0)
                        hits.append((score, fpath, content[max(0, idx - 150):idx + 350].replace("\n", " ")))
                except Exception: continue
    hits.sort(key=lambda x: x[0], reverse=True)
    return "\n".join(f"[{sc} hits] {fp}: {sn}" for sc, fp, sn in hits[:max_hits]) if hits else f"Совпадений по '{query}' нет."
def trim_history(max_len: int = 26) -> None:
    while len(history) > max_len: history.pop(0)
    while history and history[0]["role"] != "user": history.pop(0)
def call_llm(image_b64: str = "") -> str:
    t0 = time.time()
    if GEMINI_KEY:
        try:
            url = "https://" + ".".join(["generativelanguage", "googleapis", "com"]) + "/v1beta/models/" + GEMINI_MODEL + ":generateContent?key=" + GEMINI_KEY
            contents = [{"role": ("model" if m["role"] == "assistant" else "user"), "parts": [{"text": m["content"]}]} for m in history]
            if image_b64 and contents and contents[-1]["role"] == "user":
                contents[-1]["parts"].append({"inlineData": {"mimeType": "image/jpeg", "data": image_b64}})
            payload = {"systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]}, "contents": contents, "generationConfig": {"temperature": 0.25}}
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json", "x-goog-api-key": GEMINI_KEY})
            with urllib.request.urlopen(req, timeout=25) as r:
                ans = json.loads(r.read().decode("utf-8"))["candidates"][0]["content"]["parts"][0]["text"]
                print(f"[GEMINI OK: {time.time() - t0:.2f}s]")
                return ans
        except Exception as e:
            print(f"[FALLBACK -> OLLAMA]: {e}")
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}] + history
    req = urllib.request.Request("http://localhost:11434/api/chat", data=json.dumps({"model": LOCAL_MODEL, "messages": msgs, "stream": False}).encode("utf-8"), headers={"Content-Type": "application/json", "x-goog-api-key": GEMINI_KEY})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8")).get("message", {}).get("content", "")
def run_safe_powershell(cmd: str) -> str:
    if any(bad in cmd.lower() for bad in DANGEROUS_PATTERNS):
        print(f"\n[БЛОК БЕЗОПАСНОСТИ]: {cmd}")
        if input("Разрешить опасную команду? (y/n): ").strip().lower() != "y":
            return "ОШИБКА: Пользователь отклонил опасную команду."
    print(f"[EXEC]: {cmd}")
    utf8_cmd = f"[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; {cmd}"
    try:
        res = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", utf8_cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45)
        out = (res.stdout + "\n" + res.stderr).strip()
        return out[:3000] if out else "Команда выполнена успешно."
    except Exception as e:
        return f"ОШИБКА PowerShell: {e}"
def ask_brain(user_text: str) -> str:
    history.append({"role": "user", "content": user_text})
    trim_history()
    pending_img = ""
    for _ in range(25):
        reply = call_llm(image_b64=pending_img).strip()
        pending_img = ""
        history.append({"role": "assistant", "content": reply})
        if reply.startswith("EXEC:"):
            cmd = reply.split("EXEC:", 1)[1].strip().splitlines()[0]
            history.append({"role": "user", "content": f"Результат EXEC:\n{run_safe_powershell(cmd)}"})
            trim_history(); continue
        if reply.startswith("SCREEN:"):
            q = reply.split("SCREEN:", 1)[1].strip().splitlines()[0]
            print(f"[SCREEN]: {q}"); pending_img = capture_screen_b64()
            history.append({"role": "user", "content": f"Снимок экрана ПК приложен. Ответь на вопрос: {q}"})
            trim_history(); continue
        if reply.startswith("CAM:"):
            q = reply.split("CAM:", 1)[1].strip().splitlines()[0]
            print(f"[CAM]: {q}")
            try:
                pending_img = capture_phone_cam_b64()
                history.append({"role": "user", "content": f"Кадр с камеры телефона приложен. Ответь на вопрос: {q}"})
            except Exception as e:
                history.append({"role": "user", "content": f"Камера телефона недоступна ({e})."})
            trim_history(); continue
        if reply.startswith("RAG:"):
            q = reply.split("RAG:", 1)[1].strip().splitlines()[0]
            print(f"[RAG]: {q}")
            history.append({"role": "user", "content": f"Результаты поиска по файлам:\n{local_rag_search(q)}"})
            trim_history(); continue
        return reply
    return "Достигнут лимит в 25 шагов. Какая следующая задача?"
if __name__ == "__main__":
    speak("Ядро Эмпайр Апекс максимальной комплектации запущено. Слушаю тебя.")
    while True:
        try:
            speech = listen()
            if not speech: continue
            print(f"[ВЫ]: {speech}")
            if any(w in speech.lower() for w in ("выход", "стоп работа", "отключись")):
                speak("Завершаю сессию. До связи."); break
            speak(ask_brain(speech))
        except KeyboardInterrupt: break
