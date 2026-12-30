import subprocess, uuid
from pathlib import Path
from fastapi import FastAPI, Form
import uvicorn
app = FastAPI(title="APEX Avatar & Voice Bridge 2027")
OUT_DIR = Path(r"C:\AI_Project\comfyui-production\output\avatars")
OUT_DIR.mkdir(parents=True, exist_ok=True)
FFMPEG = r"C:\AI_Project\bin\ffmpeg.exe"
if not Path(FFMPEG).exists():
    FFMPEG = "ffmpeg"
@app.get("/health")
def health():
    return {"status": "online", "port": 9005, "engine": "Edge-TTS + FFmpeg NVENC"}
@app.post("/tts")
async def make_tts(text: str = Form(...), voice: str = Form("ru-RU-DmitryNeural")):
    import edge_tts
    jid = uuid.uuid4().hex[:8]
    mp3_path = OUT_DIR / f"voice_{jid}.mp3"
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(mp3_path))
    return {"ok": True, "job_id": jid, "audio": str(mp3_path)}
@app.post("/mux")
def mux_av(video_path: str = Form(...), audio_path: str = Form(...)):
    jid = uuid.uuid4().hex[:8]
    out_mp4 = OUT_DIR / f"avatar_final_{jid}.mp4"
    cmd = [FFMPEG, "-y", "-i", video_path, "-i", audio_path, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", str(out_mp4)]
    res = subprocess.run(cmd, capture_output=True)
    return {"ok": res.returncode == 0 and out_mp4.exists(), "file": str(out_mp4)}
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9005)