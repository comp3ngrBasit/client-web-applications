#!/usr/bin/env python3
"""
FolioCraft API, access-control and security regression suite (non-destructive; test data only).

Run against a LOCAL or STAGING instance you own:
    python automation/test_foliocraft_api.py --base http://localhost:3000 --out results --evidence evidence --fixtures tests/fixtures

Creates throw-away accounts named qa-<random> and deletes nothing that it did not create.
Writes results/api_security_results.json (one record per test case) and evidence/<ID>.txt.
"""
import argparse
import concurrent.futures as cf
import json
import os
import random
import string
import time
from datetime import datetime, timezone

import requests

R = []
ARGS = None


def rid(n=6):
    return "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(n))


def ev(tid, lines):
    path = os.path.join(ARGS.evidence, f"{tid}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {tid}  executed {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n\n")
        f.write("\n".join(str(x) for x in lines))
    return f"evidence/{tid}.txt"


def rec(tid, module, title, typ, prio, steps, expected, ok, actual, evidence_lines, notes=""):
    status = "PASS" if ok else "FAIL"
    e = ev(tid, [f"TITLE: {title}", f"STEPS: {steps}", f"EXPECTED: {expected}", f"ACTUAL: {actual}", f"RESULT: {status}", ""] + evidence_lines)
    R.append(dict(id=tid, module=module, title=title, type=typ, priority=prio, steps=steps, expected=expected,
                  actual=actual, status=status, evidence=e, automated=True, notes=notes,
                  executed_at=datetime.now(timezone.utc).isoformat(timespec="seconds")))
    print(f"{status:<5} {tid:<14} {title}  ->  {actual[:110]}")


def dump(r, body_limit=600):
    req = r.request
    hdrs = {k: ("***" if k.lower() in ("cookie", "authorization") else v) for k, v in req.headers.items()}
    body = req.body
    if isinstance(body, bytes):
        body = body[:300]
    if body and isinstance(body, str) and "password" in body:
        body = "<json body with password redacted>"
    rh = {k: v for k, v in r.headers.items() if k.lower() != "set-cookie"}
    sc = r.headers.get("set-cookie")
    if sc:
        rh["set-cookie"] = sc.split("=")[0] + "=***; " + ";".join(sc.split(";")[1:])
    return [f"REQUEST {req.method} {req.url}", f"headers: {hdrs}", f"body: {str(body)[:300] if body else ''}",
            f"RESPONSE {r.status_code} ({r.elapsed.total_seconds()*1000:.0f} ms)", f"headers: {rh}", r.text[:body_limit], ""]


class Client:
    def __init__(self, ip=None):
        self.s = requests.Session()
        self.ip = ip or f"10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"

    def h(self, extra=None):
        h = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) QA-Audit", "X-Forwarded-For": self.ip}
        h.update(extra or {})
        return h

    def req(self, m, path, body=None, headers=None, **kw):
        data = json.dumps(body) if body is not None and not isinstance(body, (str, bytes)) else body
        return self.s.request(m, ARGS.base + path, data=data, headers=self.h(headers), timeout=30, allow_redirects=False, **kw)


def register(c, prefix="qa"):
    u = f"{prefix}-{rid()}"
    r = c.req("POST", "/api/auth/register", {"email": f"{u}@example.test", "username": u, "password": "Qa-Passw0rd1", "fullName": "QA Tester"})
    assert r.status_code == 201, r.text
    return u, f"{u}@example.test", r


def project_body(title="QA Project", **kw):
    b = {"title": title, "summary": "qa", "published": False}
    b.update(kw)
    return b


def main():
    global ARGS
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:3000")
    ap.add_argument("--out", default="results")
    ap.add_argument("--evidence", default="evidence")
    ap.add_argument("--fixtures", default="tests/fixtures")
    ARGS = ap.parse_args()
    ARGS.base = ARGS.base.rstrip("/")
    os.makedirs(ARGS.out, exist_ok=True)
    os.makedirs(ARGS.evidence, exist_ok=True)

    A, B, anon = Client(), Client(), Client()
    ua, ea, r_reg = register(A)
    ub, eb, _ = register(B)

    # ---------------- Authentication ----------------
    rec("TC-AUTH-001", "Authentication", "Register with valid data creates account and session", "Positive", "High",
        "POST /api/auth/register valid body", "201 + session cookie", r_reg.status_code == 201 and "fc_session" in A.s.cookies,
        f"HTTP {r_reg.status_code}, cookie set={'fc_session' in A.s.cookies}", dump(r_reg))

    c = Client()
    r = c.req("POST", "/api/auth/register", {"email": f"w{rid()}@example.test", "username": f"qa-{rid()}", "password": "password", "fullName": "W"})
    rec("TC-AUTH-002", "Authentication", "Weak password (no digit) rejected at registration", "Negative", "High",
        "Register with password 'password'", "422 with password field error", r.status_code == 422 and "password" in r.text,
        f"HTTP {r.status_code}", dump(r))

    r = Client().req("POST", "/api/auth/register", {"email": f"w{rid()}@example.test", "username": f"qa-{rid()}", "password": "Ab1", "fullName": "W"})
    rec("TC-AUTH-003", "Authentication", "Password shorter than 8 characters rejected (boundary 7/8)", "Boundary", "Medium",
        "Register with 3-char password", "422", r.status_code == 422, f"HTTP {r.status_code}", dump(r))

    r = Client().req("POST", "/api/auth/register", {"email": f"w{rid()}@example.test", "username": "admin", "password": "Qa-Passw0rd1", "fullName": "W"})
    rec("TC-AUTH-004", "Authentication", "Reserved username 'admin' rejected", "Negative", "Medium",
        "Register username=admin", "422 'reserved'", r.status_code == 422 and "reserved" in r.text, f"HTTP {r.status_code}", dump(r))

    r = Client().req("POST", "/api/auth/register", {"email": ea, "username": f"qa-{rid()}", "password": "Qa-Passw0rd1", "fullName": "W"})
    generic = r.status_code in (200, 201, 202) or "already exists" not in r.text
    rec("TC-AUTH-005", "Authentication", "Registration does not reveal whether an email is already registered", "Security", "Medium",
        "Register with an email that already has an account", "Generic response (e.g. 'check your inbox'), no account-existence signal",
        generic, f"HTTP {r.status_code}: {r.text[:120]}", dump(r), notes="README states emails can't be enumerated via forgot/login; register still reveals it")

    r1 = Client().req("POST", "/api/auth/login", {"email": ea, "password": "Wrong-pass9"})
    r2 = Client().req("POST", "/api/auth/login", {"email": f"nobody-{rid()}@example.test", "password": "Wrong-pass9"})
    rec("TC-AUTH-006", "Authentication", "Wrong password and unknown email return identical message", "Security", "High",
        "Login wrong password; login unknown email", "Same status and message", r1.status_code == r2.status_code == 401 and r1.json() == r2.json(),
        f"{r1.status_code} '{r1.json().get('error')}' vs {r2.status_code} '{r2.json().get('error')}'", dump(r1) + dump(r2))

    t0 = time.perf_counter(); Client().req("POST", "/api/auth/login", {"email": ea, "password": "Wrong-pass9"}); t_known = time.perf_counter() - t0
    t0 = time.perf_counter(); Client().req("POST", "/api/auth/login", {"email": f"no-{rid()}@example.test", "password": "Wrong-pass9"}); t_unknown = time.perf_counter() - t0
    rec("TC-AUTH-007", "Authentication", "Login timing does not reveal registered emails", "Security", "Medium",
        "Time a failed login for a known vs unknown email", "Times within ~50%", abs(t_known - t_unknown) < max(t_known, t_unknown) * 0.5,
        f"known {t_known*1000:.0f} ms vs unknown {t_unknown*1000:.0f} ms", [f"known={t_known:.3f}s unknown={t_unknown:.3f}s"])

    # brute force, single IP
    bf = Client(ip="10.200.0.1")
    codes = [bf.req("POST", "/api/auth/login", {"email": eb, "password": f"Wrong-{i}x9"}).status_code for i in range(9)]
    rec("TC-AUTH-008", "Authentication", "Login is throttled after 8 failed attempts from one IP", "Security", "High",
        "9 wrong passwords for one account from one IP", "9th attempt returns 429", codes[-1] == 429,
        f"status sequence {codes}", [f"codes={codes}"])

    # brute force with rotating X-Forwarded-For
    target = Client()
    _, ec, _ = register(target)
    codes = []
    for i in range(15):
        codes.append(Client(ip=f"203.0.113.{i+1}").req("POST", "/api/auth/login", {"email": ec, "password": f"Wrong-{i}x9"}).status_code)
    real = Client(ip="203.0.113.250").req("POST", "/api/auth/login", {"email": ec, "password": "Qa-Passw0rd1"})
    rec("TC-AUTH-009", "Authentication", "Login throttling cannot be bypassed by changing X-Forwarded-For", "Security", "High",
        "15 wrong passwords for one account, each with a different spoofed X-Forwarded-For header", "Attempts beyond the limit get 429",
        429 in codes, f"status sequence {codes}; correct password afterwards -> {real.status_code}",
        [f"codes={codes}", f"follow-up correct password: {real.status_code}"] + dump(real, 200))

    lo = Client()
    _, el, _ = register(lo)
    before = lo.req("GET", "/api/profile").status_code
    old_cookie = lo.s.cookies.get("fc_session")
    lo.req("POST", "/api/auth/logout")
    replay = requests.get(ARGS.base + "/api/profile", cookies={"fc_session": old_cookie}, timeout=30)
    rec("TC-AUTH-010", "Authentication", "Logout revokes the session server-side (old cookie replay fails)", "Security", "High",
        "Logout, then replay the old session cookie", "401", before == 200 and replay.status_code == 401,
        f"before logout {before}, replay after logout {replay.status_code}", dump(replay))

    sc = r_reg.headers.get("set-cookie", "")
    flags = {f: f.lower() in sc.lower() for f in ("HttpOnly", "SameSite=lax", "Path=/")}
    rec("TC-AUTH-011", "Authentication", "Session cookie has HttpOnly and SameSite=Lax", "Security", "High",
        "Inspect Set-Cookie on register", "HttpOnly; SameSite=Lax (Secure applies when APP_URL is https)", all(flags.values()),
        f"flags {flags}", ["Set-Cookie attributes: " + ";".join(sc.split(";")[1:])], notes="Secure flag not testable over http://localhost")

    fx = Client()
    fx.s.cookies.set("fc_session", "attacker-chosen-value-123", domain="localhost.local")
    r = fx.req("POST", "/api/auth/login", {"email": ea, "password": "Qa-Passw0rd1"}, headers={"Cookie": "fc_session=attacker-chosen-value-123"})
    newc = r.cookies.get("fc_session")
    rec("TC-AUTH-012", "Authentication", "Login issues a fresh session token (no session fixation)", "Security", "High",
        "Send a chosen fc_session cookie, then log in", "New random token issued", r.status_code == 200 and newc and newc != "attacker-chosen-value-123",
        f"HTTP {r.status_code}, new token issued={bool(newc and newc != 'attacker-chosen-value-123')}", dump(r))

    r = requests.get(ARGS.base + "/api/profile", cookies={"fc_session": "forged" + rid(30)}, timeout=30)
    rec("TC-AUTH-013", "Authentication", "Forged session cookie rejected", "Security", "High", "GET /api/profile with random cookie", "401",
        r.status_code == 401, f"HTTP {r.status_code}", dump(r))

    r = requests.get(ARGS.base + "/dashboard", allow_redirects=False, timeout=30)
    rec("TC-AUTH-014", "Authentication", "Dashboard redirects anonymous users to login", "Negative", "High", "GET /dashboard without cookie",
        "307 to /login", r.status_code in (302, 307) and "/login" in r.headers.get("location", ""), f"HTTP {r.status_code} -> {r.headers.get('location')}", dump(r, 100))

    r1 = Client().req("POST", "/api/auth/forgot", {"email": ea})
    r2 = Client().req("POST", "/api/auth/forgot", {"email": f"none-{rid()}@example.test"})
    rec("TC-AUTH-015", "Authentication", "Forgot-password response identical for known and unknown emails", "Security", "High",
        "POST /api/auth/forgot known vs unknown", "Same body", r1.status_code == r2.status_code and r1.text == r2.text,
        f"{r1.status_code} {r1.text} vs {r2.status_code} {r2.text}", dump(r1) + dump(r2))

    r = Client().req("POST", "/api/auth/reset", {"token": "x" * 43, "password": "Qa-Passw0rd9"})
    rec("TC-AUTH-016", "Authentication", "Invalid password-reset token rejected", "Negative", "High", "POST /api/auth/reset with made-up token",
        "400", r.status_code == 400, f"HTTP {r.status_code}", dump(r))

    em = Client()
    um, emm, _ = register(em)
    r = em.req("PATCH", "/api/account", {"username": um, "email": f"changed-{rid()}@example.test"})
    rec("TC-AUTH-017", "Account", "Changing the account email requires the current password", "Security", "High",
        "PATCH /api/account with a new email and no password", "403/422 asking for the current password",
        r.status_code in (400, 403, 422), f"HTTP {r.status_code}: {r.text[:120]}", dump(r),
        notes="A stolen session can change the email, then use 'forgot password' to take over the account")

    r = em.req("POST", "/api/account/password", {"currentPassword": "Wrong-pass9", "newPassword": "Qa-Passw0rd2"})
    rec("TC-AUTH-018", "Account", "Password change with wrong current password rejected", "Negative", "High",
        "POST /api/account/password wrong current", "403", r.status_code == 403, f"HTTP {r.status_code}", dump(r))

    codes = [em.req("POST", "/api/account/password", {"currentPassword": f"Wrong-{i}x9", "newPassword": "Qa-Passw0rd2"}).status_code for i in range(20)]
    rec("TC-AUTH-019", "Account", "Current-password check on password change is rate limited", "Security", "Medium",
        "20 wrong current-password attempts within one session", "429 after a small number of attempts", 429 in codes,
        f"status sequence {codes}", [f"codes={codes}"])

    r = em.req("DELETE", "/api/account", {"password": "Wrong-pass9"})
    rec("TC-AUTH-020", "Account", "Account deletion with wrong password rejected", "Negative", "High",
        "DELETE /api/account wrong password", "403, account kept", r.status_code == 403, f"HTTP {r.status_code}", dump(r))

    # ---------------- Access control (A vs B) ----------------
    pa = A.req("POST", "/api/projects", project_body("A Secret Draft")).json()["item"]
    sa = A.req("POST", "/api/skills", {"name": "A-skill", "level": 3}).json()["item"]
    checks = [
        ("TC-AC-001", "Read another user's project", "GET", f"/api/projects/{pa['id']}", None),
        ("TC-AC-002", "Update another user's project", "PUT", f"/api/projects/{pa['id']}", project_body("hijacked")),
        ("TC-AC-003", "Delete another user's project", "DELETE", f"/api/projects/{pa['id']}", None),
        ("TC-AC-004", "Publish another user's project", "POST", f"/api/projects/{pa['id']}/publish", {"published": True}),
        ("TC-AC-005", "Duplicate another user's project", "POST", f"/api/projects/{pa['id']}/duplicate", None),
        ("TC-AC-006", "Feature another user's project", "POST", f"/api/projects/{pa['id']}/feature", {"featured": True}),
        ("TC-AC-007", "Update another user's skill", "PUT", f"/api/skills/{sa['id']}", {"name": "hijacked", "level": 1}),
        ("TC-AC-008", "Delete another user's skill", "DELETE", f"/api/skills/{sa['id']}", None),
    ]
    for tid, title, m, path, body in checks:
        r = B.req(m, path, body)
        rec(tid, "Access control", f"IDOR: {title} is refused", "Security", "High", f"As user B: {m} {path}", "404 (not found / not owned)",
            r.status_code == 404, f"HTTP {r.status_code}", dump(r))
    still = A.req("GET", f"/api/projects/{pa['id']}").json()["item"]
    rec("TC-AC-009", "Access control", "Victim's project unchanged after all IDOR attempts", "Security", "High",
        "Re-read A's project as A", "title, published, featured unchanged",
        still["title"] == "A Secret Draft" and not still["published"] and not still["featured"],
        f"title='{still['title']}', published={still['published']}, featured={still['featured']}", [json.dumps(still)[:400]])

    pa2 = A.req("POST", "/api/projects", project_body("A second")).json()["item"]
    before = [p["id"] for p in A.req("GET", "/api/projects").json()["items"]]
    B.req("POST", "/api/projects/reorder", {"ids": list(reversed(before))})
    after = [p["id"] for p in A.req("GET", "/api/projects").json()["items"]]
    rec("TC-AC-010", "Access control", "Reorder with another user's ids has no effect on them", "Security", "High",
        "User B posts A's project ids in reversed order to /api/projects/reorder", "A's order unchanged", before == after,
        f"order unchanged={before == after}", [f"before={before}", f"after={after}"])

    r = B.req("POST", "/api/skills", {"name": "mass-assign", "level": 2, "userId": "attacker-controlled", "id": "fixed-id-123", "position": -5})
    item = r.json().get("item", {})
    ok = r.status_code == 201 and item.get("id") != "fixed-id-123" and item.get("userId") != "attacker-controlled"
    rec("TC-AC-011", "Access control", "Mass assignment of userId/id/position ignored", "Security", "High",
        "POST /api/skills with extra userId, id, position fields", "Extra fields stripped", ok,
        f"HTTP {r.status_code}, id={item.get('id')}, position={item.get('position')}", dump(r))

    r = anon.req("GET", f"/{ua}?preview=1")
    rec("TC-AC-012", "Access control", "Anonymous visitor cannot use ?preview=1 to see drafts", "Security", "High",
        f"GET /{ua}?preview=1 without session", "404", r.status_code == 404, f"HTTP {r.status_code}", dump(r, 150))
    r = B.req("GET", f"/{ua}?preview=1")
    rec("TC-AC-013", "Access control", "Another signed-in user cannot preview someone else's drafts", "Security", "High",
        f"As B: GET /{ua}?preview=1", "404", r.status_code == 404, f"HTTP {r.status_code}", dump(r, 150))
    r = A.req("GET", f"/{ua}?preview=1")
    rec("TC-AC-014", "Access control", "Owner can preview own drafts", "Positive", "Medium", f"As A: GET /{ua}?preview=1",
        "200 and draft title visible", r.status_code == 200 and "A Secret Draft" in r.text, f"HTTP {r.status_code}", dump(r, 150))

    A.req("POST", "/api/appearance/publish")
    r = anon.req("GET", f"/{ua}")
    rec("TC-AC-015", "Portfolio", "Published portfolio does not show draft projects", "Security", "High",
        f"Publish portfolio; GET /{ua} anonymously", "200 without draft titles", r.status_code == 200 and "A Secret Draft" not in r.text,
        f"HTTP {r.status_code}, draft visible={'A Secret Draft' in r.text}", dump(r, 150))
    r = anon.req("GET", f"/{ua}/projects/{pa['slug']}")
    rec("TC-AC-016", "Portfolio", "Draft project page not reachable by slug", "Security", "High",
        f"GET /{ua}/projects/{pa['slug']} anonymously", "404", r.status_code == 404, f"HTTP {r.status_code}", dump(r, 100))
    A.req("PATCH", "/api/appearance", {"isPublic": False})
    r = anon.req("GET", f"/{ua}")
    rec("TC-AC-017", "Portfolio", "Private portfolio hidden from the public", "Security", "High",
        "Set isPublic=false; GET portfolio anonymously", "404", r.status_code == 404, f"HTTP {r.status_code}", dump(r, 100))
    A.req("PATCH", "/api/appearance", {"isPublic": True})

    # ---------------- CSRF ----------------
    for tid, origin, title in [("TC-CSRF-001", "https://evil.example", "Cross-site Origin blocked on writes"),
                               ("TC-CSRF-002", "null", "Origin: null (sandboxed iframe) blocked on writes")]:
        r = A.req("PUT", "/api/profile", {"fullName": "csrf"}, headers={"Origin": origin})
        rec(tid, "CSRF", title, "Security", "High", f"PUT /api/profile with valid cookie and Origin: {origin}", "403",
            r.status_code == 403, f"HTTP {r.status_code}", dump(r))
    r = A.req("POST", "/api/projects", "{\"title\":\"csrf-text-plain\"}", headers={"Content-Type": "text/plain", "Origin": "https://evil.example"})
    rec("TC-CSRF-003", "CSRF", "text/plain 'simple request' from another site blocked", "Security", "High",
        "POST JSON body as text/plain with foreign Origin", "403", r.status_code == 403, f"HTTP {r.status_code}", dump(r))

    # ---------------- XSS / output encoding ----------------
    marker = "qa7f3c"
    payload_name = f"</script><script>alert('{marker}')</script>"
    r = A.req("PUT", "/api/profile", {"fullName": payload_name, "bio": f"<img src=x onerror=alert('{marker}')> bio", "title": f"\"><svg onload=alert('{marker}')>"})
    page = anon.req("GET", f"/{ua}").text
    raw = f"<script>alert('{marker}')" in page or f"<img src=x onerror=alert('{marker}')" in page or f"<svg onload=alert('{marker}')" in page
    rec("TC-XSS-001", "Portfolio", "Stored XSS payloads in profile are escaped on the public page", "Security", "High",
        "Save script/img/svg payloads in name, bio, title; load public portfolio", "Payloads rendered as text (escaped)",
        r.status_code == 200 and not raw, f"profile save {r.status_code}; raw payload in HTML={raw}",
        dump(r, 200) + ["page snippets: " + " | ".join(page[max(0, i - 60):i + 80] for i in [page.find(marker)] if i >= 0)])
    ld_ok = '"name":"\\u003c/script>' in page or ("\\u003c/script" in page and f"</script><script>alert('{marker}')" not in page)
    rec("TC-XSS-002", "Portfolio", "JSON-LD block cannot be broken out of with </script>", "Security", "High",
        "fullName contains </script><script>…; inspect JSON-LD", "'<' escaped as \\u003c", ld_ok, f"escaped={ld_ok}",
        [page[page.find("application/ld+json"):page.find("application/ld+json") + 300]])

    bad_urls = {"javascript:alert(1)": "TC-XSS-003", "data:text/html,<script>alert(1)</script>": "TC-XSS-004", "JaVaScRiPt:alert(1)": "TC-XSS-005"}
    for u, tid in bad_urls.items():
        r1 = A.req("POST", "/api/social-links", {"platform": "Website", "url": u})
        r2 = A.req("POST", "/api/projects", project_body("x", liveUrl=u))
        r3 = A.req("POST", "/api/projects", project_body("y", extraLinks=[{"label": "l", "url": u}]))
        rec(tid, "Validation", f"Dangerous URL scheme rejected: {u[:24]}", "Security", "High",
            "Submit as social link, project liveUrl and extra link", "422 for all three",
            all(x.status_code == 422 for x in (r1, r2, r3)), f"social {r1.status_code}, liveUrl {r2.status_code}, extraLink {r3.status_code}",
            dump(r1, 200) + dump(r2, 200) + dump(r3, 200))

    r = A.req("PUT", "/api/profile", {"fullName": "QA", "avatarUrl": "https://tracker.example/pixel.gif"})
    rec("TC-XSS-006", "Validation", "Avatar/cover/resume URLs limited to the app's own storage", "Security", "Medium",
        "PUT /api/profile with avatarUrl on an arbitrary external https host", "422 (only /api/files/ or configured storage hosts)",
        r.status_code == 422, f"HTTP {r.status_code}", dump(r, 300),
        notes="Arbitrary external images on public portfolios let a user track visitors' IPs/user agents")
    A.req("PUT", "/api/profile", {"fullName": "QA Tester"})

    # ---------------- Uploads ----------------
    fx = ARGS.fixtures

    def up(cl, name, data, kind="image", mime="application/octet-stream"):
        return cl.s.post(ARGS.base + "/api/upload", files={"file": (name, data, mime)}, data={"kind": kind},
                         headers={"X-Forwarded-For": cl.ip, "User-Agent": "QA"}, timeout=30)

    r = up(A, "avatar.jpg", open(os.path.join(fx, "avatar.jpg"), "rb").read(), mime="image/jpeg")
    url = r.json().get("url", "")
    g = requests.get(ARGS.base + url, timeout=30) if url else None
    rec("TC-UP-001", "Uploads", "Valid JPEG upload stored and served", "Positive", "High", "Upload avatar.jpg; GET returned URL",
        "201 + 200 image/jpeg", r.status_code == 201 and g is not None and g.status_code == 200 and g.headers.get("content-type") == "image/jpeg",
        f"upload {r.status_code}, fetch {g.status_code if g else '-'} {g.headers.get('content-type') if g else ''}", dump(r, 200))
    r = up(A, "fake.png", open(os.path.join(fx, "fake.png"), "rb").read(), mime="image/png")
    rec("TC-UP-002", "Uploads", "File with .png name but non-image bytes rejected", "Negative", "High", "Upload fake.png (text)", "422",
        r.status_code == 422, f"HTTP {r.status_code}", dump(r, 200))
    r = up(A, "x.svg", b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>', mime="image/svg+xml")
    rec("TC-UP-003", "Uploads", "SVG upload rejected", "Security", "High", "Upload SVG with onload", "422", r.status_code == 422,
        f"HTTP {r.status_code}", dump(r, 200))
    poly = b"GIF89a/*<html><script>alert('qa7f3c')</script>*/"
    r = up(A, "poly.gif", poly, mime="image/gif")
    url = r.json().get("url", "")
    g = requests.get(ARGS.base + url, timeout=30) if url else None
    safe = g is not None and g.headers.get("content-type") == "image/gif" and g.headers.get("x-content-type-options") == "nosniff" and "sandbox" in g.headers.get("content-security-policy", "")
    rec("TC-UP-004", "Uploads", "GIF/HTML polyglot is served safely (image type, nosniff, CSP sandbox)", "Security", "High",
        "Upload GIF89a header + HTML/script; fetch it", "Served as image/gif with nosniff and CSP sandbox", safe,
        f"upload {r.status_code}; served type={g.headers.get('content-type') if g else '-'}, nosniff={g.headers.get('x-content-type-options') if g else '-'}",
        dump(r, 200) + (dump(g, 0) if g else []))
    big = b"\x89PNG\r\n\x1a\n" + b"\0" * (5 * 1024 * 1024 + 10)
    r = up(A, "big.png", big, mime="image/png")
    rec("TC-UP-005", "Uploads", "Image over 5 MB rejected (boundary)", "Boundary", "Medium", "Upload 5 MB + 18 bytes PNG", "422",
        r.status_code == 422, f"HTTP {r.status_code}: {r.text[:80]}", dump(r, 200))
    r = up(anon, "avatar.jpg", open(os.path.join(fx, "avatar.jpg"), "rb").read(), mime="image/jpeg")
    rec("TC-UP-006", "Uploads", "Anonymous upload refused", "Security", "High", "POST /api/upload without session", "401",
        r.status_code == 401, f"HTTP {r.status_code}", dump(r, 200))
    trav = ["/api/files/..%2f..%2fpackage.json", "/api/files/%2e%2e/%2e%2e/.env", "/api/files/a/..%2f..%2f.env", "/api/files/x/y/z.png"]
    codes = {p: requests.get(ARGS.base + p, timeout=30).status_code for p in trav}
    rec("TC-UP-007", "Uploads", "Path traversal on /api/files refused", "Security", "High", "GET traversal variants", "404 for all",
        all(v == 404 for v in codes.values()), f"{codes}", [json.dumps(codes)])
    r = up(A, "doc.pdf", b"%PDF-1.4\n%qa\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF", kind="document", mime="application/pdf")
    rec("TC-UP-008", "Uploads", "PDF resume upload accepted as document", "Positive", "Medium", "Upload minimal PDF kind=document",
        "201", r.status_code == 201, f"HTTP {r.status_code}", dump(r, 200))

    # ---------------- API robustness & validation ----------------
    r = A.req("POST", "/api/projects", "{not json")
    rec("TC-API-001", "API", "Malformed JSON returns 400, not 500", "Negative", "High", "POST /api/projects with invalid JSON", "400",
        r.status_code == 400, f"HTTP {r.status_code}", dump(r))
    r = A.req("POST", "/api/projects", project_body("T" * 121))
    rec("TC-API-002", "API", "Project title of 121 chars rejected (max 120)", "Boundary", "Medium", "Title length 121", "422",
        r.status_code == 422, f"HTTP {r.status_code}", dump(r, 200))
    r = A.req("POST", "/api/projects", project_body("T" * 120))
    rec("TC-API-003", "API", "Project title of exactly 120 chars accepted", "Boundary", "Medium", "Title length 120", "201",
        r.status_code == 201, f"HTTP {r.status_code}", dump(r, 200))
    r = A.req("GET", "/api/projects?q=" + requests.utils.quote("' OR '1'='1"))
    items = r.json().get("items", []) if r.ok else None
    rec("TC-API-004", "API", "SQL-injection style search input is treated as text", "Security", "High",
        "GET /api/projects?q=' OR '1'='1", "200 with 0 matches and no DB error", r.status_code == 200 and items == [],
        f"HTTP {r.status_code}, matches={len(items) if items is not None else '-'}", dump(r, 200))
    r = A.req("GET", "/api/projects?q=%25")
    rec("TC-API-005", "API", "Wildcard characters in search are escaped", "Edge", "Low", "GET /api/projects?q=%", "200 with 0 matches",
        r.status_code == 200 and r.json()["items"] == [], f"HTTP {r.status_code}, matches={len(r.json().get('items', []))}", dump(r, 200))
    r = A.req("GET", "/api/projects/does-not-exist")
    rec("TC-API-006", "API", "Unknown project id returns 404", "Negative", "Medium", "GET /api/projects/does-not-exist", "404",
        r.status_code == 404, f"HTTP {r.status_code}", dump(r))
    r = A.req("DELETE", "/api/profile")
    rec("TC-API-007", "API", "Unsupported method returns 405", "Negative", "Low", "DELETE /api/profile", "405", r.status_code == 405,
        f"HTTP {r.status_code}", dump(r, 100))
    r = A.req("POST", "/api/skills", {"name": "x", "level": 6})
    rec("TC-API-008", "API", "Skill level outside 1-5 rejected", "Boundary", "Medium", "level=6", "422", r.status_code == 422,
        f"HTTP {r.status_code}", dump(r, 200))
    r = A.req("POST", "/api/experience", {"company": "C", "title": "T", "startDate": "2024-05", "endDate": "2023-01"})
    rec("TC-API-009", "API", "Experience end date before start date rejected", "Negative", "Medium", "start 2024-05, end 2023-01",
        "422", r.status_code == 422, f"HTTP {r.status_code}", dump(r, 200))
    r = A.req("POST", "/api/projects/reorder", {"ids": [f"x{i}" for i in range(501)]})
    rec("TC-API-010", "API", "Reorder list capped at 500 ids", "Boundary", "Low", "501 ids", "422", r.status_code == 422,
        f"HTTP {r.status_code}", dump(r, 150))
    r = A.req("PUT", "/api/profile", {"fullName": "QA", "bio": "B" * 3_000_000})
    rec("TC-API-011", "API", "3 MB text field rejected cleanly (no 500)", "Negative", "Medium", "bio of 3,000,000 chars", "4xx",
        400 <= r.status_code < 500, f"HTTP {r.status_code}", dump(r, 150))
    r = A.req("GET", "/api/account/export")
    blob = r.text
    rec("TC-API-012", "API", "Data export contains only the signed-in user's data", "Security", "High", "GET /api/account/export as A",
        "Own data only; no other usernames or password hashes", r.status_code == 200 and ub not in blob and "passwordHash" not in blob and "$2" not in blob,
        f"HTTP {r.status_code}, other user present={ub in blob}, hash present={'passwordHash' in blob}", dump(r, 300))
    r = anon.req("GET", "/api/account/export")
    rec("TC-API-013", "API", "Data export requires sign-in", "Security", "High", "GET /api/account/export anonymous", "401",
        r.status_code == 401, f"HTTP {r.status_code}", dump(r))

    # concurrency: parallel creates keep unique positions
    cc = Client()
    register(cc)

    def mk(i):
        return cc.req("POST", "/api/projects", project_body(f"Concurrent {i}")).status_code
    with cf.ThreadPoolExecutor(10) as ex:
        sts = list(ex.map(mk, range(10)))
    items = cc.req("GET", "/api/projects").json()["items"]
    pos = [p["position"] for p in items]
    slugs = [p["slug"] for p in items]
    rec("TC-API-014", "API", "10 concurrent project creates: all saved with unique positions and slugs", "Integration", "Medium",
        "Create 10 projects in parallel", "10 x 201; positions 0-9 unique; slugs unique",
        sts.count(201) == 10 and len(set(pos)) == len(pos) == 10 and len(set(slugs)) == 10,
        f"statuses {sorted(set(sts))}, count={len(items)}, unique positions={len(set(pos))}, unique slugs={len(set(slugs))}",
        [f"statuses={sts}", f"positions={pos}", f"slugs={slugs}"])

    def dup(_):
        return cc.req("POST", "/api/projects", project_body("Same Title")).status_code
    with cf.ThreadPoolExecutor(5) as ex:
        sts = list(ex.map(dup, range(5)))
    items = [p for p in cc.req("GET", "/api/projects").json()["items"] if p["title"] == "Same Title"]
    slugs = [p["slug"] for p in items]
    rec("TC-API-015", "API", "Concurrent projects with the same title get unique slugs", "Integration", "Medium",
        "Create 5 'Same Title' projects in parallel", "5 x 201 with 5 distinct slugs", sts.count(201) == 5 and len(set(slugs)) == 5,
        f"statuses {sts}, slugs {slugs}", [f"statuses={sts}", f"slugs={slugs}"])

    # view counting abuse
    vu = Client()
    uv, _, _ = register(vu)
    vu.req("POST", "/api/appearance/publish")
    for i in range(6):
        requests.get(f"{ARGS.base}/{uv}", headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0) Chrome/120", "X-Forwarded-For": f"198.51.100.{i+1}"}, timeout=30)
    time.sleep(1.5)
    R.append(dict(id="TC-VIEW-001", module="Analytics", title="Portfolio view counter cannot be inflated with spoofed X-Forwarded-For",
                  type="Security", priority="Low", steps=f"6 GETs of /{uv} each with a different X-Forwarded-For",
                  expected="Counted as 1 visitor", actual="PENDING_DB_CHECK", status="NOT TESTED", evidence="", automated=True,
                  notes=f"username={uv}", executed_at=datetime.now(timezone.utc).isoformat(timespec="seconds")))

    with open(os.path.join(ARGS.out, "api_security_results.json"), "w") as f:
        json.dump(R, f, indent=2)
    cnt = {s: sum(x["status"] == s for x in R) for s in ("PASS", "FAIL", "NOT TESTED")}
    print(f"\n{len(R)} cases: {cnt}")


if __name__ == "__main__":
    main()
