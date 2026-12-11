#!/usr/bin/env python3
"""
Light performance smoke test for FolioCraft. LOCAL / STAGING ONLY — never point this at production.

    python automation/perf_smoke.py --base http://localhost:3000 --concurrency 20 --requests 300 --out performance

Writes performance/summary.json ({"scenarios": [...]}) and performance/raw_<scenario>.json.
"""
import argparse
import concurrent.futures as cf
import json
import os
import statistics
import time

import requests


def pct(xs, p):
    xs = sorted(xs)
    k = max(0, min(len(xs) - 1, int(round(p / 100 * (len(xs) - 1)))))
    return xs[k]


def run(name, fn, n, conc):
    lat, errs = [], 0

    def one(_):
        t = time.perf_counter()
        try:
            r = fn()
            ok = r.status_code < 400
        except Exception:
            ok = False
        return (time.perf_counter() - t) * 1000, ok

    t0 = time.perf_counter()
    with cf.ThreadPoolExecutor(conc) as ex:
        for ms, ok in ex.map(one, range(n)):
            lat.append(ms)
            errs += 0 if ok else 1
    wall = time.perf_counter() - t0
    return dict(name=name, vus=conc, duration=f"{wall:.1f}s", requests=n, p50_ms=round(pct(lat, 50)), p95_ms=round(pct(lat, 95)),
                p99_ms=round(pct(lat, 99)), mean_ms=round(statistics.mean(lat)), rps=round(n / wall, 1),
                error_rate=f"{errs / n:.1%}", notes=""), lat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:3000")
    ap.add_argument("--concurrency", type=int, default=20)
    ap.add_argument("--requests", type=int, default=300)
    ap.add_argument("--email", default="demo@foliocraft.app")
    ap.add_argument("--password", default="Demo12345")
    ap.add_argument("--username", default="demo")
    ap.add_argument("--project", default="carbon-ledger")
    ap.add_argument("--out", default="performance")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    B = a.base.rstrip("/")
    UA = {"User-Agent": "Mozilla/5.0 (perf-smoke) Chrome/120"}
    s = requests.Session()
    s.post(B + "/api/auth/login", json={"email": a.email, "password": a.password}, headers={"X-Forwarded-For": "10.250.0.1"})
    cookie = s.cookies.get("fc_session")
    sess = requests.Session()
    sess.mount("http://", requests.adapters.HTTPAdapter(pool_maxsize=a.concurrency * 2))

    scen = [
        ("Landing page GET /", lambda: sess.get(B + "/", headers=UA, timeout=60)),
        (f"Public portfolio GET /{a.username}", lambda: sess.get(f"{B}/{a.username}", headers=UA, timeout=60)),
        ("Project page", lambda: sess.get(f"{B}/{a.username}/projects/{a.project}", headers=UA, timeout=60)),
        ("API GET /api/projects (signed in)", lambda: sess.get(B + "/api/projects", cookies={"fc_session": cookie}, timeout=60)),
        ("Dashboard GET /dashboard (signed in)", lambda: sess.get(B + "/dashboard", cookies={"fc_session": cookie}, headers=UA, timeout=60)),
    ]
    out = []
    for name, fn in scen:
        fn()  # warm-up
        res, lat = run(name, fn, a.requests, a.concurrency)
        out.append(res)
        json.dump(lat, open(os.path.join(a.out, f"raw_{len(out)}.json"), "w"))
        print(res)
    # login is intentionally slow (bcrypt cost 12); measure a small sample, rotating IPs to stay under the rate limiter
    i = {"n": 0}

    def login():
        i["n"] += 1
        return requests.post(B + "/api/auth/login", json={"email": a.email, "password": a.password},
                             headers={"X-Forwarded-For": f"10.251.{i['n'] // 250}.{i['n'] % 250 + 1}"}, timeout=60)
    res, lat = run("POST /api/auth/login (bcrypt cost 12)", login, 40, 5)
    res["notes"] = "Small sample; CPU-bound by design"
    out.append(res)
    print(res)
    json.dump({"scenarios": out, "environment": "Local production build (next start) + embedded PGlite on a 2-vCPU container; load generator on the same host. Indicative only."},
              open(os.path.join(a.out, "summary.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
