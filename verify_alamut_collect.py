import json, os, pathlib
from typing import Dict
INPUT_FILE = r"C:\AI_Project\ALAMUT_COLLECT.jsonl"
OUTPUT_FILE = r"C:\AI_Project\ALAMA_VERDICT_RESULTS.jsonl"
CHECKPOINT_FILE = r"C:\AI_Project\verification_checkpoint.json"
def get_stats(file_path: str):
    total = valid = invalid = 0
    dupes, seen_ids = set(), set()
    print(f"[*] Analyzing {file_path}...")
    with open(file_path, 'r', encoding='utf-8-sig', errors='ignore') as f:
        for line in f:
            if not line.strip(): continue
            total += 1
            try:
                data = json.loads(line)
                if "id" in data:
                    if data["id"] in seen_ids: dupes.add(data["id"])
                    else: seen_ids.add(data["id"])
                    if "image_path" in data and "metadata" in data: valid += 1
                    else: invalid += 1
                else: invalid += 1
            except Exception: invalid += 1
    print(f"Total: {total} | Valid: {valid} | Invalid: {invalid} | Duplicates: {len(dupes)}")
    return total, valid, invalid, len(dupes)
def apply_verdict_logic(item: Dict) -> str:
    meta = item.get("metadata") or {}
    path = str(item.get("image_path") or "").lower()
    txt = str(meta.get("ocr_text") or meta.get("text") or "").lower()
    if any(k in path for k in ("master_brain", "passport", "codex", "achievements")):
        return "SKIP_TECH_ARCHIVE"
    if meta.get("is_photo") is True and len(txt) < 25:
        return "SKIP_RAW_PHOTO_NO_TEXT"
    if any(k in txt for k in ("новіков", "єдрпоу", "кадастр", "мсек", "виписка", "заява", "36790788", "38683110")):
        return "KEEP_HIGH_PRIORITY_EVIDENCE"
    return "KEEP_NON_PHOTO_DOC" if len(txt) >= 25 else "NEEDS_VLM_OCR"
def run_verification():
    if not os.path.exists(INPUT_FILE):
        print(f"[!] Файл {INPUT_FILE} не найден. Укажите путь к актуальному .jsonl или соберите его.")
        return
    total, valid, invalid, dupes = get_stats(INPUT_FILE)
    start_idx = 0
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE, 'r', encoding='utf-8-sig') as f:
            start_idx = json.load(f).get("last_processed_idx", 0)
    processed = 0
    with open(INPUT_FILE, 'r', encoding='utf-8-sig', errors='ignore') as f_in, open(OUTPUT_FILE, 'a', encoding='utf-8') as f_out:
        for i, line in enumerate(f_in):
            if i < start_idx or not line.strip(): continue
            try:
                data = json.loads(line)
                data["verdict_2027"] = apply_verdict_logic(data)
                f_out.write(json.dumps(data, ensure_ascii=False) + "\n")
                processed += 1
                if processed % 10 == 0:
                    with open(CHECKPOINT_FILE, 'w', encoding='utf-8') as f_cp:
                        json.dump({"last_processed_idx": i + 1}, f_cp)
            except Exception as e:
                print(f"[!] Error at {i}: {e}")
    print(f"[OK] Processed: {processed} | Status: {'GREEN' if invalid == 0 else 'YELLOW'}")
if __name__ == "__main__":
    run_verification()