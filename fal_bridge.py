import json, os, urllib.request
FAL_KEY = os.environ.get("FAL_KEY", "").strip()
def generate_cloud_video(prompt: str, model: str = "fal-ai/bytedance/seedance/v2.5/text-to-video") -> dict:
    if not FAL_KEY:
        return {"error": "Не задан FAL_KEY в переменных среды Windows"}
    req = urllib.request.Request(
        f"https://fal.run{model}",
        data=json.dumps({"prompt": prompt}).encode("utf-8"),
        headers={"Authorization": f"Key {FAL_KEY}", "Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))