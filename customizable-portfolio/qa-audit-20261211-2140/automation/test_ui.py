#!/usr/bin/env python3
"""
FolioCraft UI, responsive, accessibility and browser-flow checks (Playwright, Chromium).

    pip install playwright && python -m playwright install chromium
    npm i axe-core   (path passed with --axe)
    python automation/test_ui.py --base http://localhost:3000 --axe node_modules/axe-core/axe.min.js \
        --email demo@foliocraft.app --password Demo12345 --out results --evidence evidence

Uses the project's seeded demo account (test data). Read-only except for a profile-name edit it reverts.
"""
import argparse
import json
import os
from datetime import datetime, timezone

from playwright.sync_api import sync_playwright

VIEWPORTS = {"mobile": (360, 740), "tablet": (768, 1024), "desktop": (1366, 768)}
R = []


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def rec(tid, module, title, typ, prio, steps, expected, status, actual, evidence="", notes=""):
    R.append(dict(id=tid, module=module, title=title, type=typ, priority=prio, steps=steps, expected=expected, actual=actual,
                  status=status, evidence=evidence, automated=True, notes=notes, executed_at=now()))
    print(f"{status:<5} {tid:<12} {title} -> {actual[:120]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:3000")
    ap.add_argument("--axe", required=True)
    ap.add_argument("--email", default="demo@foliocraft.app")
    ap.add_argument("--password", default="Demo12345")
    ap.add_argument("--username", default="demo")
    ap.add_argument("--project", default="carbon-ledger")
    ap.add_argument("--out", default="results")
    ap.add_argument("--evidence", default="evidence")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    shots = os.path.join(a.evidence, "screenshots")
    os.makedirs(shots, exist_ok=True)
    axe_src = open(a.axe).read()
    B = a.base.rstrip("/")

    public_pages = [("home", "/"), ("login", "/login"), ("register", "/register"), ("forgot", "/forgot-password"),
                    ("portfolio", f"/{a.username}"), ("project", f"/{a.username}/projects/{a.project}"), ("notfound", "/no-such-user-qa")]
    dash_pages = [("dashboard", "/dashboard"), ("dash-projects", "/dashboard/projects"), ("dash-portfolio", "/dashboard/portfolio"),
                  ("dash-skills", "/dashboard/skills"), ("dash-appearance", "/dashboard/appearance"), ("dash-settings", "/dashboard/settings")]

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # login once to get a storage state
        ctx = browser.new_context()
        pg = ctx.new_page()
        pg.goto(B + "/login")
        pg.fill("input[type=email]", a.email)
        pg.fill("input[type=password]", a.password)
        pg.keyboard.press("Enter")
        try:
            pg.wait_for_url("**/dashboard**", timeout=15000)
            ok = True
        except Exception:
            ok = False
        pg.screenshot(path=f"{shots}/TC-UI-LOGIN-after.png")
        rec("TC-UI-001", "Authentication (UI)", "Sign in through the login form with keyboard Enter", "Positive", "High",
            "Open /login, type demo credentials, press Enter", "Redirect to /dashboard", "PASS" if ok else "FAIL",
            f"landed on {pg.url}", "evidence/screenshots/TC-UI-LOGIN-after.png")
        state = ctx.storage_state()
        ctx.close()

        # bad login message in UI
        ctx = browser.new_context()
        pg = ctx.new_page()
        pg.goto(B + "/login")
        pg.fill("input[type=email]", "nobody@example.test")
        pg.fill("input[type=password]", "Wrong-pass9")
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(1500)
        body = pg.inner_text("body")
        shown = "don't match" in body
        pg.screenshot(path=f"{shots}/TC-UI-002.png")
        rec("TC-UI-002", "Authentication (UI)", "Wrong credentials show a clear error and stay on login", "Negative", "High",
            "Submit unknown email + wrong password", "Inline error message, no navigation", "PASS" if shown and "/login" in pg.url else "FAIL",
            f"error shown={shown}, url={pg.url}", "evidence/screenshots/TC-UI-002.png")

        # register client-side validation
        pg.goto(B + "/register")
        pg.locator("form button").last.click()
        pg.wait_for_timeout(800)
        invalid = pg.evaluate("Array.from(document.querySelectorAll('input')).filter(i => !i.checkValidity() || i.getAttribute('aria-invalid')==='true').length")
        pg.screenshot(path=f"{shots}/TC-UI-003.png")
        rec("TC-UI-003", "Authentication (UI)", "Empty registration form is blocked with field validation", "Negative", "Medium",
            "Open /register and submit empty", "Required fields flagged", "PASS" if invalid > 0 and "/register" in pg.url else "FAIL",
            f"{invalid} fields flagged; url={pg.url}", "evidence/screenshots/TC-UI-003.png")
        ctx.close()

        n = 3
        for vname, (w, h) in VIEWPORTS.items():
            for logged, pages in ((False, public_pages), (True, dash_pages)):
                ctx = browser.new_context(viewport={"width": w, "height": h}, storage_state=state if logged else None)
                for name, path in pages:
                    pg = ctx.new_page()
                    errs = []
                    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    resp = pg.goto(B + path, wait_until="networkidle")
                    st = resp.status if resp else 0
                    overflow = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                    shot = f"{shots}/{name}_{vname}.png"
                    pg.screenshot(path=shot, full_page=False)
                    expected_status = 404 if name == "notfound" else 200
                    errs_real = [e for e in errs if "404" not in e or name != "notfound"]
                    ok = st == expected_status and overflow <= 1 and not errs_real
                    n += 1
                    rec(f"TC-UI-{n:03d}", "UI/Responsive", f"{path} renders cleanly at {vname} {w}px", "UI", "Medium",
                        f"Open {path} at {w}x{h}{' (signed in)' if logged else ''}",
                        f"HTTP {expected_status}, no horizontal overflow, no console errors",
                        "PASS" if ok else "FAIL", f"HTTP {st}, overflow {overflow}px, console errors {len(errs_real)}" + (f": {errs_real[0][:100]}" if errs_real else ""),
                        f"evidence/screenshots/{name}_{vname}.png")
                    if vname == "desktop":
                        pg.add_script_tag(content=axe_src)
                        res = pg.evaluate("async () => { const r = await axe.run(document, {runOnly: ['wcag2a','wcag2aa','wcag21aa']}); return r.violations.map(v => ({id: v.id, impact: v.impact, nodes: v.nodes.length, help: v.help})); }")
                        serious = [v for v in res if v["impact"] in ("serious", "critical")]
                        n += 1
                        path_e = os.path.join(a.evidence, f"axe_{name}.json")
                        json.dump(res, open(path_e, "w"), indent=2)
                        rec(f"TC-UI-{n:03d}", "Accessibility", f"{path} has no serious/critical WCAG 2.1 AA violations (axe-core)", "Accessibility", "Medium",
                            f"Run axe-core on {path}", "0 serious/critical violations", "PASS" if not serious else "FAIL",
                            f"{len(res)} violation types, serious/critical: " + (", ".join(f"{v['id']}({v['nodes']})" for v in serious) or "none"),
                            f"evidence/axe_{name}.json")
                    pg.close()
                ctx.close()

        # keyboard focus visibility on login
        ctx = browser.new_context()
        pg = ctx.new_page()
        pg.goto(B + "/login")
        pg.keyboard.press("Tab"); pg.keyboard.press("Tab")
        outline = pg.evaluate("(() => { const e = document.activeElement; const s = getComputedStyle(e); return {tag: e.tagName, outline: s.outlineStyle + ' ' + s.outlineWidth, shadow: s.boxShadow}; })()")
        visible = (outline["outline"].split()[0] not in ("none", "") and outline["outline"].split()[1] != "0px") or outline["shadow"] not in ("none", "")
        n += 1
        rec(f"TC-UI-{n:03d}", "Accessibility", "Keyboard focus is visible on the login page", "Accessibility", "Medium",
            "Tab twice on /login and inspect the focused element", "Visible outline or focus ring", "PASS" if visible else "FAIL",
            f"focused {outline['tag']}: outline={outline['outline']}, shadow={outline['shadow'][:40]}")
        ctx.close()

        # offline handling on dashboard save
        ctx = browser.new_context(storage_state=state)
        pg = ctx.new_page()
        pg.goto(B + "/dashboard/portfolio", wait_until="networkidle")
        name_input = pg.locator("input[type=text]:visible").first
        original = name_input.input_value()
        name_input.fill(original + " QA")
        ctx.set_offline(True)
        btns = pg.locator("button:has-text('Save')")
        clicked = btns.count() > 0
        if clicked:
            try:
                btns.first.click(force=True, timeout=5000)
            except Exception:
                pg.keyboard.press("Enter")
            pg.wait_for_timeout(2500)
        body = pg.inner_text("body")
        pg.screenshot(path=f"{shots}/TC-UI-offline.png")
        ctx.set_offline(False)
        err_shown = any(k in body.lower() for k in ("couldn't", "could not", "failed", "network", "offline", "try again", "went wrong"))
        n += 1
        rec(f"TC-UI-{n:03d}", "Reliability", "Saving while offline shows an error instead of failing silently", "Reliability", "Medium",
            "Edit profile name, go offline, click Save", "Visible error / retry message", "PASS" if (clicked and err_shown) else ("BLOCKED" if not clicked else "FAIL"),
            f"save button found={clicked}, error message shown={err_shown}", "evidence/screenshots/TC-UI-offline.png",
            notes="" if clicked else "Save button not found by text")
        try:
            pg.reload(wait_until="networkidle")  # discard unsaved offline edit
        except Exception:
            pass
        ctx.close()
        browser.close()

    json.dump(R, open(os.path.join(a.out, "ui_results.json"), "w"), indent=2)
    print(f"\n{len(R)} UI cases: " + str({s: sum(r['status'] == s for r in R) for s in ('PASS', 'FAIL', 'BLOCKED')}))


if __name__ == "__main__":
    main()
