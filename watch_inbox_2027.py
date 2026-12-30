import pathlib, shutil, subprocess, sys, time
pc = pathlib.Path(r"C:\OMNI_GRAPH_2027_PC")
inbox = pc / "INBOX"
done_dir = inbox / "PROCESSED"
inbox.mkdir(exist_ok=True)
done_dir.mkdir(exist_ok=True)
py_exe = sys.executable
parser = pc / "ingest_multimodal_2027.py"
allowed = {".png", ".jpg", ".jpeg", ".webp", ".pdf", ".txt", ".md", ".csv"}
print(f"[INBOX WATCHER] Мониторинг {inbox} активен...")
while True:
    for f in sorted(inbox.iterdir()):
        if f.is_file() and f.suffix.lower() in allowed and not f.name.startswith("~"):
            try:
                sz1 = f.stat().st_size
                time.sleep(1.5)
                if f.stat().st_size != sz1 or sz1 == 0:
                    continue
                print(f"[INBOX] Найден новый документ: {f.name}")
                subprocess.run([py_exe, str(parser), str(f)], check=False)
                dst = done_dir / f"{int(time.time())}_{f.name}"
                shutil.move(str(f), str(dst))
                print(f"[INBOX] Файл обработан и перенесён в {dst.name}")
            except Exception as e:
                print(f"[INBOX ERR] {f.name}: {e}")
    time.sleep(4)