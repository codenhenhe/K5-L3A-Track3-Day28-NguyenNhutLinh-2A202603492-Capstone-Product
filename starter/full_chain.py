"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    grouped: dict[str, list[bool]] = defaultdict(list)
    for t in traces:
        grouped[t["case_id"]].append(bool(t["checker"]["pass"]))
    return dict(grouped)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    total = sum(len(v) for v in by_case.values())
    if total == 0:
        return 0.0
    passed = sum(1 for v in by_case.values() for ok in v if ok)
    return passed / total


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    if not by_case:
        return 0.0
    passed = sum(1 for v in by_case.values() if v and all(v))
    return passed / len(by_case)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    if solved <= 0:
        return math.inf
    return total_cost / solved


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    s = sorted(values)
    idx = max(1, math.ceil(q / 100.0 * len(s))) - 1
    return float(s[idx])


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by_case = runs_by_case(traces)
    n_cases = len(by_case)
    k = max((len(v) for v in by_case.values()), default=0)
    n_runs = len(traces)

    p1 = round(pass_at_1(by_case), 4)
    pk = round(pass_hat_k(by_case), 4)
    s_hat = sum(1 for v in by_case.values() if v and all(v))
    lo, hi = wilson_interval(s_hat, n_cases)
    ci95 = [round(lo, 4), round(hi, 4)]

    total_cost = round(sum(float(t.get("cost_vnd", 0.0)) for t in traces), 4)
    solved_runs = sum(1 for v in by_case.values() for ok in v if ok)
    cps = cost_per_solved(total_cost, solved_runs)
    cps_val = round(cps, 4) if not math.isinf(cps) else math.inf

    latencies = [float(t.get("latency_ms", 0.0)) for t in traces]
    p50 = percentile(latencies, 50)
    p95 = percentile(latencies, 95)

    kind_traces: dict[str, list[dict]] = defaultdict(list)
    for t in traces:
        kind_traces[t.get("kind", "normal")].append(t)

    by_kind = {}
    for kind in ("normal", "missing", "poison"):
        sub = kind_traces.get(kind, [])
        sub_by_case = runs_by_case(sub)
        by_kind[kind] = {
            "cases": len(sub_by_case),
            "pass_hat_k": round(pass_hat_k(sub_by_case), 4),
        }

    case_pass_hat_k = {cid: (bool(v) and all(v)) for cid, v in sorted(by_case.items())}

    return {
        "n_cases": n_cases,
        "k": k,
        "n_runs": n_runs,
        "pass_at_1": p1,
        "pass_hat_k": pk,
        "pass_hat_k_ci95": ci95,
        "total_cost_vnd": total_cost,
        "cost_per_solved_vnd": cps_val,
        "latency_p50_ms": p50,
        "latency_p95_ms": p95,
        "by_kind": by_kind,
        "case_pass_hat_k": case_pass_hat_k,
    }
