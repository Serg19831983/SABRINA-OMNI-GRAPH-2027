import math
try:
    import torch
    DEV = "cuda" if torch.cuda.is_available() else "cpu"
except Exception:
    torch, DEV = None, "cpu"
def gpu_cosine_scores(qv, matrix):
    if not qv or not matrix: return list()
    if torch and DEV == "cuda":
        q_t = torch.tensor(qv, dtype=torch.float32, device="cuda")
        m_t = torch.tensor(matrix, dtype=torch.float32, device="cuda")
        q_n = torch.nn.functional.normalize(q_t.unsqueeze(0), dim=1)
        m_n = torch.nn.functional.normalize(m_t, dim=1)
        return torch.mm(q_n, m_n.t()).squeeze(0).tolist()
    qn = math.sqrt(sum(x*x for x in qv)) or 1.0
    return [sum(a*b for a, b in zip(qv, r)) / (qn * (math.sqrt(sum(x*x for x in r)) or 1.0)) for r in matrix]
