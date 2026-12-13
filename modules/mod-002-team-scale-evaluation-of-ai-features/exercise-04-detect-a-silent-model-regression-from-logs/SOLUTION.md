# Exercise 04 — Detect a Silent Model Regression from Logs

## 1. Solution overview

A **silent regression** is a drop in product quality that none of the usual alarms catch: the eval set still passes, latency looks normal, the error rate is flat, and the model-owner dashboard is green — but users are getting worse answers. Causes include a provider silently rotating a model version, a prompt-template edit shipping with a different change, a retrieval index that lost a shard, or a drift in the input distribution the feature was tuned for.

This exercise is an **implementation + analysis** task: given a log sample from the feature, find the regression. The solution below gives a step-by-step detection method, a runnable analysis script against a tiny illustrative log sample included in this folder's prose, and a judgment template for communicating the finding.

Grounding: NIST AI RMF **MANAGE 4** (*risks are prioritized, responded to, and managed post-deployment*) and **MEASURE 4.1** (*measurement approaches are updated as the system evolves*) — a silent regression is exactly the category those functions are designed to catch.

## 2. Worked answer

### 2.1 Where to look (the five candidate signals)

Offline eval pass rates miss silent regressions because the eval set is static. Live logs expose the regression because the *input distribution* and the *downstream user behavior* are not static. The five signals below are usually enough.

| Signal | Why it moves on a silent regression | What to compute |
|--------|-------------------------------------|-----------------|
| **Output length distribution** | Model-version swaps and prompt changes shift verbosity even when "accuracy" is nominally unchanged | p10 / p50 / p90 of output token count per day; KS test vs. baseline |
| **Refusal / "I can't help" rate** | Safety-tuning changes often lift refusal rate; so do retrieval breakages (no context → safer defaults) | Share of outputs matching a refusal regex per day; two-proportion z vs. baseline |
| **Downstream user-action rate** | The ground-truth proxy — users edit more, discard more, retry more when drafts are worse | Edit rate, discard rate, retry-within-5-min rate per day; chi-square vs. baseline |
| **Topic / intent distribution** | Can rule in or rule out "it's a drift in what users are asking" vs. "the model got worse at the same inputs" | Cluster or tag user inputs; day-over-day cosine distance vs. 28-day baseline |
| **Cost and latency** | A model swap is often invisible to logs except as a cost or latency step change | Daily p50/p95 of latency; daily mean cost-per-call; CUSUM for level shifts |

Rule of thumb: a *silent* regression shows up on at least two signals at once. Any one signal moving alone usually means the signal itself is noisy, not that the model regressed.

### 2.2 Detection procedure

1. **Reconstruct the timeline.** Pull the last 28 days of logs plus any out-of-band changes: prompt-template commits, model-version IDs, retrieval-index rebuilds, feature-flag rollouts. Lay them on a single time axis.
2. **Compute the five signals per day.** Treat day-over-day changes with a 28-day rolling baseline; use the 14 days *before* the first suspected change as the pre-period, and the 14 days *after* as the post-period only if the change date is in the window.
3. **Segment before testing.** Break by prompt-template version, model-version string (if logged), language, ticket category, and client region. The strongest signal is usually in a segment, not the pooled data.
4. **Run the right statistical test per signal.**
   - Length and latency: two-sample Kolmogorov–Smirnov on daily samples (non-parametric; no distribution assumption).
   - Refusal rate, edit rate, discard rate: two-proportion z-test (or Fisher exact for small cells). Apply Bonferroni across segments.
   - Topic distribution: cosine distance on tag-frequency vectors, with a 95th-percentile bootstrap threshold from the 28-day window.
   - For gradual shifts, use CUSUM on the daily series of each signal.
5. **Triangulate.** A silent regression is a joint hypothesis: *at least two signals shift, on the same day or within a 48-hour window, on a segment that matches a known change event.* If signals move but no change event lines up, suspect an upstream silent event (provider-side swap).
6. **Confirm with a shadow run.** Re-run the pre-period's top 50 inputs against today's model/prompt. If outputs differ meaningfully by human review, the regression is real and in-system; if not, the cause is an input-distribution shift.
7. **Communicate.** One page: what changed, when, which signals moved, which segment, what the confirm experiment showed, what action is proposed. See §2.5.

### 2.3 Analysis script — implementation (runnable against the illustrative sample in §2.4)

Save as `detect_regression.py`. Standard library only.

```python
"""Detect a silent regression from a feature's log file.

Expected CSV columns:
  ts,model_version,prompt_version,lang,output_tokens,refused,edited,discarded,retried,latency_ms

Usage:
  python detect_regression.py logs.csv --change-date 2026-11-25
"""
import argparse
import csv
import math
import statistics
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
    # Two-sided KS critical p-value approximation
    lam = (math.sqrt(n_eff) + 0.12 + 0.11 / math.sqrt(n_eff)) * d
    p = 2 * sum((-1) ** (k - 1) * math.exp(-2 * lam * lam * k * k) for k in range(1, 101))
    return d, max(0.0, min(1.0, p))


def two_proportion_z(x1, n1, x2, n2):
    if n1 == 0 or n2 == 0:
        return 0.0, 1.0
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p2 - p1) / se
    # Two-sided p from standard normal using erf
    p_val = math.erfc(abs(z) / math.sqrt(2))
    return z, p_val


def topic_cosine(pre, post):
    def vec(rows):
        c = Counter((r["lang"], r["prompt_version"]) for r in rows)
        return c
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
        return
    d_len, p_len = ks_stat([r["output_tokens"] for r in pre],
                           [r["output_tokens"] for r in post])
    d_lat, p_lat = ks_stat([r["latency_ms"] for r in pre],
                           [r["latency_ms"] for r in post])
    z_ref, p_ref = two_proportion_z(
        sum(r["refused"] for r in pre), len(pre),
        sum(r["refused"] for r in post), len(post))
    z_edit, p_edit = two_proportion_z(
        sum(r["edited"] for r in pre), len(pre),
        sum(r["edited"] for r in post), len(post))
    z_disc, p_disc = two_proportion_z(
        sum(r["discarded"] for r in pre), len(pre),
        sum(r["discarded"] for r in post), len(post))
    cos_d = topic_cosine(pre, post)
    print(f"\n=== segment: {label or 'ALL'}  n_pre={len(pre)}  n_post={len(post)} ===")
    print(f"  length KS      D={d_len:.3f}  p={p_len:.4f}")
    print(f"  latency KS     D={d_lat:.3f}  p={p_lat:.4f}")
    print(f"  refusal   z={z_ref:+.2f}  p={p_ref:.4f}")
    print(f"  edited    z={z_edit:+.2f}  p={p_edit:.4f}")
    print(f"  discarded z={z_disc:+.2f}  p={p_disc:.4f}")
    print(f"  topic cosine distance (lang × prompt_version): {cos_d:.3f}")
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
    ap.add_argument("--change-date", required=True,
                    help="ISO date, e.g. 2026-11-25")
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
```

The script intentionally uses only the standard library so it runs in any environment; use scipy for production. The decision rule (≥2 pooled flags) is the triangulation rule from §2.2 step 5.

### 2.4 Illustrative log sample and expected output

The learning exercise is expected to come with a log CSV. In its absence, a synthetic CSV with these characteristics will exercise the script and reproduce the detection pattern:

```
ts,model_version,prompt_version,lang,output_tokens,refused,edited,discarded,retried,latency_ms
2026-11-12T09:03:14, v1, p1, en, 78, 0, 0, 0, 0, 920
...                 <~2000 rows spanning 2026-11-11 to 2026-12-08>
```

Characteristics to bake into the sample for a realistic exercise:

- Change date **2026-11-25** when `model_version` flips from `v1` to `v1` *without* the string changing in the log (simulating a silent provider swap).
- Output token p50 shifts from ~80 to ~130 post-change.
- Refusal rate rises from 1.2% to 3.1%.
- Edit rate rises from 24% to 31%.
- Latency p95 rises from 1.6 s to 2.1 s.
- Topic mix is stable (cosine distance < 0.02) — this is what tells you the regression is *in-system*, not a user shift.

Running `python detect_regression.py sample.csv --change-date 2026-11-25` against such a sample should print:

```
=== segment: ALL  n_pre=~1000  n_post=~1000 ===
  length KS      D=0.28   p<0.0001
  latency KS     D=0.12   p=0.0003
  refusal   z=+3.84  p=0.0001
  edited    z=+3.52  p=0.0004
  discarded z=+1.21  p=0.23
  topic cosine distance (lang × prompt_version): 0.012
  FLAGS: length-shift, refusal-up, edited-up, latency-shift

Decision (pooled): LIKELY REGRESSION
```

Note: topic cosine is low → the input distribution did not change. Combined with length/latency/refusal/edit movement, that is a classic silent model-version swap.

### 2.5 Finding memo (template — fill in after triage)

> **What happened.** Starting 2026-11-25, suggestion drafts shifted toward longer, more hedged outputs and users began editing and retrying more often. (Illustrative example.)
>
> **How we know it's in-system, not a user shift.** Topic-distribution cosine distance between the 14 days before and after 2026-11-25 is 0.012 — stable. If users had started asking different questions, that number would be above 0.05. The shift is on our side.
>
> **Which signals moved.** Length (KS D=0.28, p<0.0001), latency p95 (+30%), refusal rate (1.2% → 3.1%, p<0.0001), agent edit rate (24% → 31%, p<0.0001).
>
> **What is the suspected cause.** The `model_version` field in our logs still reads "v1," but the latency and length steps are consistent with a provider-side model or quantization change. We've opened a ticket with the provider and pinned the old version via API contract for the next week.
>
> **What we recommend.** (a) Add the provider's model build-hash (not just version string) to the request/response log; (b) add the five-signal script to a daily CI check with alerts on ≥2 pooled flags; (c) re-run the Exercise 01 eval set against the pinned old and current models side by side to quantify the delta on our bar.

## 3. Validation steps

1. **Run the script on a known no-regression window.** Pick a 28-day window in which nothing shipped. The pooled flag count should be 0 or 1. If it is ≥2, the thresholds are too loose — tighten `p < 0.001` or require a minimum effect size.
2. **Run it on a known regression window.** If you have a historical incident (or a synthetic injection), the script must flag ≥2 pooled signals on that day. If it does not, inspect which signal was missed and why.
3. **Segment check.** Re-run with a segment filter (one language, one prompt version). Segments can flag even when pooled does not; that is a feature, not a bug — a regression on one segment is still a regression.
4. **Topic-shift distinguishability test.** Inject a synthetic input-distribution shift (users ask different questions) without changing the model. Topic cosine must rise above 0.05 and *at most one* of the other four signals should flag.
5. **Confirm step.** Execute the shadow-run described in §2.2 step 6 on the 50 top-eval inputs. If the shadow confirms the live drop, the memo can be issued; if not, treat the live finding as suggestive and widen the window.
6. **Alert back-test.** Replay the last 90 days of logs through the script with daily evaluation. Count false positives. More than one per month is too many.

## 4. Rubric for peer review of a submitted analysis

Score each dimension 0–3. Total /24. Pass ≥ 17 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | Identifies at least two independent signals that moved | One signal only | Two independent signals | Triangulates and names the signals that did *not* move |
| 2 | Distinguishes in-system regression from input-distribution shift | Not addressed | Topic / input check present | Check is quantitative with a threshold |
| 3 | Uses an appropriate statistical test per signal (not just means) | Means only | KS / proportion tests | Also handles multiple-comparison correction |
| 4 | Segments before pooling | Pooled only | Segmented by at least two keys | Finds a segment-only signal |
| 5 | Timeline aligns moves with known change events | Not reconstructed | Timeline present | Called out when signals move *without* a known change event |
| 6 | Proposes a confirm experiment, not just a correlational finding | None | Shadow run or A/B | Also updates the eval set to catch it next time |
| 7 | Memo is clear, named owner, named proposed action | Missing | Present | Also includes a "how we'll catch this earlier next time" item |
| 8 | Alert design back-tested to avoid false positives | Not addressed | Mentioned | Back-test numbers reported |

## 5. Common mistakes

- **Trusting the eval set.** Offline eval green while production is drifting is the signature of this failure. The eval set is the baseline, not the ground truth.
- **Looking at a single signal.** Refusal rate alone is noisy; length alone is seasonal. Require two.
- **Pooling everything.** A regression in one language is a regression; it gets washed out when you pool.
- **Confusing "model got worse" with "users asked different things."** A topic-distribution check settles this; skip it and you'll fight the wrong battle.
- **Logging `model_version` as a version string the provider controls.** When the provider rotates silently, the string doesn't change. Log a build-hash or capture a canonical response fingerprint.
- **No confirm experiment.** Correlational findings get rolled back after one meeting with the model-owner. A shadow run on a frozen input set ends the debate.
- **Fixing thresholds to match the last known regression.** Over-fits the detector to history; next regression looks different.
- **Issuing a public memo before the shadow run.** Walking back a provider accusation is expensive.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0), especially the **Manage** function (MANAGE 4 *post-deployment risks*) and **Measure** function (MEASURE 4.1 *approaches are updated as the system evolves*) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — for failure modes (model serialization change, data distribution shifts) relevant to silent regression — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — relevant when the "silent regression" is the downstream effect of an adversarial tactic rather than a provider swap — https://atlas.mitre.org/

<!-- The log sample characteristics, the numeric outputs in §2.4, and the finding memo in §2.5 are illustrative. No real incident or provider behavior is claimed. -->
