"""Detect a silent regression from a feature's log file.

Expected CSV columns:
  ts,model_version,prompt_version,lang,output_tokens,refused,edited,discarded,retried,latency_ms

Usage:
  python detect_regression.py logs.csv --change-date 2026-11-25

This is an illustrative reference implementation for the exercise. It uses only
the Python standard library so it runs anywhere; swap in scipy for production.
"""
import argparse
import csv
import math
import statistics  # noqa: F401 (kept for extension in the exercise)
from collections import Counter, defaultdict
from datetime import datetime, timedelta


def load(path):
    rows = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            r["ts"] = datetime.fromisoformat(r["ts"])
            r["output_tokens"] = int(r["output_tokens"])
            r["latency_ms"] = int(r["latency_ms"])
            for b in ("refused", "edited", "discarded", "retried"):
                r[b] = r[b].strip().lower() in ("1", "true", "yes")
            rows.append(r)
    return rows


def split(rows, change_date, window=14):
    start = change_date - timedelta(days=window)
    end = change_date + timedelta(days=window)
    pre = [r for r in rows if start <= r["ts"] < change_date]
    post = [r for r in rows if change_date <= r["ts"] < end]
    return pre, post


def ks_stat(a, b):
    """Two-sample Kolmogorov-Smirnov statistic and asymptotic p-value."""
    if not a or not b:
        return 0.0, 1.0
    a, b = sorted(a), sorted(b)
    i = j = 0
    d = 0.0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            i += 1
        else:
            j += 1
        d = max(d, abs(i / len(a) - j / len(b)))
    n_eff = len(a) * len(b) / (len(a) + len(b))
    lam = (math.sqrt(n_eff) + 0.12 + 0.11 / math.sqrt(n_eff)) * d
    p = 2 * sum((-1) ** (k - 1) * math.exp(-2 * lam * lam * k * k) for k in range(1, 101))
    return d, max(0.0, min(1.0, p))


def two_proportion_z(x1, n1, x2, n2):
    """Two-proportion z-test. Returns (z, two-sided p)."""
    if n1 == 0 or n2 == 0:
        return 0.0, 1.0
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p2 - p1) / se
    p_val = math.erfc(abs(z) / math.sqrt(2))
    return z, p_val


def topic_cosine(pre, post):
    """Cosine distance between (lang, prompt_version) tag-frequency vectors."""
    def vec(rows):
        return Counter((r["lang"], r["prompt_version"]) for r in rows)
    a, b = vec(pre), vec(post)
    keys = set(a) | set(b)
    num = sum(a[k] * b[k] for k in keys)
    da = math.sqrt(sum(v * v for v in a.values()))
    db = math.sqrt(sum(v * v for v in b.values()))
    if da == 0 or db == 0:
        return 1.0
    return 1 - num / (da * db)


def by_segment(rows, keys):
    out = defaultdict(list)
    for r in rows:
        out[tuple(r[k] for k in keys)].append(r)
    return out


def summarize(pre, post, label=""):
    if not pre or not post:
        return []
    d_len, p_len = ks_stat(
        [r["output_tokens"] for r in pre],
        [r["output_tokens"] for r in post],
    )
    d_lat, p_lat = ks_stat(
        [r["latency_ms"] for r in pre],
        [r["latency_ms"] for r in post],
    )
    z_ref, p_ref = two_proportion_z(
        sum(r["refused"] for r in pre), len(pre),
        sum(r["refused"] for r in post), len(post),
    )
    z_edit, p_edit = two_proportion_z(
        sum(r["edited"] for r in pre), len(pre),
        sum(r["edited"] for r in post), len(post),
    )
    z_disc, p_disc = two_proportion_z(
        sum(r["discarded"] for r in pre), len(pre),
        sum(r["discarded"] for r in post), len(post),
    )
    cos_d = topic_cosine(pre, post)
    print(f"\n=== segment: {label or 'ALL'}  n_pre={len(pre)}  n_post={len(post)} ===")
    print(f"  length KS      D={d_len:.3f}  p={p_len:.4f}")
    print(f"  latency KS     D={d_lat:.3f}  p={p_lat:.4f}")
    print(f"  refusal   z={z_ref:+.2f}  p={p_ref:.4f}")
    print(f"  edited    z={z_edit:+.2f}  p={p_edit:.4f}")
    print(f"  discarded z={z_disc:+.2f}  p={p_disc:.4f}")
    print(f"  topic cosine distance (lang x prompt_version): {cos_d:.3f}")
    flags = []
    if p_len < 0.01:
        flags.append("length-shift")
    if p_ref < 0.01 and z_ref > 0:
        flags.append("refusal-up")
    if p_edit < 0.01 and z_edit > 0:
        flags.append("edited-up")
    if p_disc < 0.01 and z_disc > 0:
        flags.append("discarded-up")
    if p_lat < 0.01:
        flags.append("latency-shift")
    if cos_d > 0.05:
        flags.append("topic-mix-shift")
    print(f"  FLAGS: {', '.join(flags) if flags else 'none'}")
    return flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("logs")
    ap.add_argument(
        "--change-date",
        required=True,
        help="ISO date, e.g. 2026-11-25",
    )
    ap.add_argument("--window", type=int, default=14)
    args = ap.parse_args()
    rows = load(args.logs)
    change = datetime.fromisoformat(args.change_date)
    pre, post = split(rows, change, args.window)
    all_flags = summarize(pre, post, label="ALL")
    print("\n-- segmented by lang --")
    for (lang,), seg in sorted(by_segment(rows, ["lang"]).items()):
        p, q = split(seg, change, args.window)
        if len(p) >= 30 and len(q) >= 30:
            summarize(p, q, label=f"lang={lang}")
    print("\n-- segmented by model_version --")
    for (mv,), seg in sorted(by_segment(rows, ["model_version"]).items()):
        p, q = split(seg, change, args.window)
        if len(p) >= 30 and len(q) >= 30:
            summarize(p, q, label=f"model_version={mv}")
    decision = "LIKELY REGRESSION" if len(all_flags) >= 2 else "NO JOINT FLAG"
    print(f"\nDecision (pooled): {decision}")


if __name__ == "__main__":
    main()
