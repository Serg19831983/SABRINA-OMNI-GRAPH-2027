import urllib.request, urllib.parse, json, time, os, shutil, subprocess
from pathlib import Path
HUB, FFMPEG, ADB = "http://localhost:9000", r"C:\AI_Project\bin\ffmpeg.exe", r"C:\AI_Project\bin\adb.exe"
OUT, FINAL = Path(r"C:\AI_Project\comfyui-production\output\ONETAKE_2027"), Path(r"C:\Users\serg111\Desktop\EMPIRE_ONETAKE_SHOWCASE_2027.mp4")
OUT.mkdir(parents=True, exist_ok=True)
SEED = "IMAX 70mm anamorphic wide shot at golden dawn, lost paradise valley above clouds, mythical snow-white ermine-leopard creature with iridescent crystal fur and liquid gold eyes on wet black obsidian cliff, volumetric god rays, ARRI Alexa 65, 8k"
CONTINUOUS_MOTION = [
    "Continuous Steadicam push-in through golden mist onto the crystal-furred white creature, wind rippling luminous fur, twin waterfalls cascading, 24fps",
    "Seamless camera orbit into extreme close-up of the creature liquid gold eyes dilating in sunrise light, sparkling dew drops on whiskers, f/1.2, 24fps",
    "Unbroken low-angle tracking shot as the white creature leaps gracefully over a crystal turquoise stream with prismatic rainbow water splashes, 24fps",
    "Continuous sweeping crane ascent past colossal basalt pillars with glowing pink and sapphire blossoms above clouds as the creature strides along the ridge, 24fps",
    "Seamless tilt from a mirror volcanic crater lake reflection up to blazing golden-violet aurora clouds as the creature lifts its head from drinking, 24fps",
    "Monumental continuous pull-back revealing the entire Eden valley at twilight-gold hour, liquid gold mist rivers, creature standing proud as first stars ignite, 24fps"
]
def wait_job(jid):
    while True:
        with urllib.request.urlopen(f"{HUB}/jobs", timeout=10) as r:
            for j in json.loads(r.read().decode("utf-8")):
                if j.get("job_id") == jid:
                    st = str(j.get("status", ""))
                    if st == "Готово": return j.get("output_file")
                    if "Ошибка" in st: raise RuntimeError(st)
        time.sleep(3)
print("[1/7] Генерация стартового кадра IMAX (Flux.1 Dev)...", flush=True)
r1 = urllib.request.Request(f"{HUB}/run", data=urllib.parse.urlencode({"prompt": SEED, "mode": "image"}).encode("utf-8"), method="POST")
cur_img = Path(wait_job(json.loads(urllib.request.urlopen(r1, timeout=15).read().decode("utf-8"))["job_id"]))
parts = []
for idx, motion in enumerate(CONTINUOUS_MOTION, 1):
    print(f"[{idx+1}/7] Бесшовный рендер сцены {idx}/6 (Wan 2.2 MoE + RIFE 60FPS + MMAudio V2)...", flush=True)
    b = "----EmpireOneTake"
    body = b"".join([f"--{b}\r\nContent-Disposition: form-data; name=\"mode\"\r\n\r\nvideo\r\n--{b}\r\nContent-Disposition: form-data; name=\"prompt\"\r\n\r\n{motion}\r\n--{b}\r\nContent-Disposition: form-data; name=\"use_audio\"\r\n\r\n1\r\n--{b}\r\nContent-Disposition: form-data; name=\"file1\"; filename=\"{cur_img.name}\"\r\nContent-Type: image/png\r\n\r\n".encode("utf-8"), cur_img.read_bytes(), f"\r\n--{b}--\r\n".encode("utf-8")])
    r2 = urllib.request.Request(f"{HUB}/run", data=body, method="POST", headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    vid = Path(wait_job(json.loads(urllib.request.urlopen(r2, timeout=30).read().decode("utf-8"))["job_id"]))
    dst = OUT / f"part_{idx:02d}.mp4"; shutil.copy2(vid, dst); parts.append(dst)
    nxt = OUT / f"last_frame_{idx:02d}.png"
    subprocess.run([FFMPEG, "-y", "-sseof", "-0.08", "-i", str(dst), "-update", "1", "-q:v", "1", str(nxt)], capture_output=True)
    if nxt.exists(): cur_img = nxt
lst = OUT / "concat.txt"; lst.write_text("\n".join(f"file '{p.as_posix()}'" for p in parts), encoding="utf-8")
subprocess.run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(FINAL)], check=True)
subprocess.run([ADB, "push", str(FINAL), f"/sdcard/Download/AI_Studio_2026/{FINAL.name}"], capture_output=True)
print(f"\n[ШЕДЕВР ГОТОВ] Фильм открыт на ПК и отправлен на смартфон: {FINAL}", flush=True)
os.startfile(FINAL)