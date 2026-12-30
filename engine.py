import math, sqlite3, datetime, os
import numpy as np
class DealRadarEngine:
    def __init__(self, features_count: int = 14):
        self.features_count = features_count
    def calculate_ndcg(self, actual_ranking: list, predicted_ranking: list, k: int = 10) -> float:
        dcg = sum((1.0 if predicted_ranking[i] in actual_ranking[:k] else 0.0) / math.log2(i + 2) for i in range(min(len(predicted_ranking), k)))
        idcg = sum(1.0 / math.log2(i + 2) for i in range(min(len(actual_ranking), k)))
        return dcg / idcg if idcg > 0 else 0.0
    def rank_deals(self, data_matrix: np.ndarray) -> np.ndarray:
        weights = np.linspace(0.15, 0.05, self.features_count)
        return np.argsort(np.dot(data_matrix, weights))[::-1]
def sync_hub_and_log(ndcg_score: float):
    hub_path = r"C:\Users\serg111\Desktop\AI_Projects_Hub"
    db_path = r"C:\AI_Project\comfyui-production\data\apex_memory.db"
    log_path = r"C:\Users\serg111\Desktop\ALAMUT_WORK_LOG.txt"
    with sqlite3.connect(db_path) as conn:
        conn.execute("DROP TABLE IF EXISTS module_map")
        conn.execute("CREATE TABLE module_map (filename TEXT, path TEXT, last_modified TEXT)")
        count = 0
        for root, dirs, files in os.walk(hub_path):
            dirs[:] = [d for d in dirs if d not in ("venv", ".git", "__pycache__", "node_modules")]
            for f in files:
                fp = os.path.join(root, f)
                conn.execute("INSERT INTO module_map VALUES (?, ?, ?)", (f, fp, datetime.datetime.fromtimestamp(os.path.getmtime(fp)).isoformat()))
                count += 1
    with open(log_path, "a", encoding="utf-8") as lf:
        lf.write(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] REAL EXECUTION OK | Indexed: {count} files | NDCG@10: {ndcg_score:.4f}\n")
    print(f"[OK] Indexed: {count} files | NDCG@10: {ndcg_score:.4f}")
if __name__ == "__main__":
    rng = np.random.default_rng(42)
    data = rng.random((200, 14))
    eng = DealRadarEngine(14)
    preds = eng.rank_deals(data)
    score = eng.calculate_ndcg(list(range(10)), list(preds[:10]))
    sync_hub_and_log(score)