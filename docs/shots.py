import requests, html, subprocess
from playwright.sync_api import sync_playwright

OUT = "/home/claude/restoran/docs/img/"
def seed(base):
    s = requests.Session()
    for t, q in [(3, {"qty_1": 2, "qty_5": 2}), (5, {"qty_3": 1, "qty_4": 3, "qty_6": 1}), (7, {"qty_2": 2, "qty_3": 2}), (1, {"qty_4": 4})]:
        s.post(base + "/orders/new", data={"table_no": t, **q}, allow_redirects=False)
    for oid, seq in [(1, ["tayyorlanmoqda", "tayyor", "yetkazildi"]), (2, ["tayyorlanmoqda", "tayyor"]), (3, ["tayyorlanmoqda"]), ]:
        for st in seq:
            s.post(f"{base}/orders/{oid}/status", data={"status": st})
for b in ("http://127.0.0.1:5000", "http://127.0.0.1:5002"):
    seed(b)

def term(title, text, name):
    page = f"""<html><body style='margin:0;background:#1e1e1e'><div style='background:#333;color:#ccc;font:13px sans-serif;padding:6px 12px'>{html.escape(title)}</div>
<pre style='color:#d4d4d4;font:14px "DejaVu Sans Mono",monospace;padding:14px;margin:0;white-space:pre-wrap;width:900px'>{html.escape(text)}</pre></body></html>"""
    return page

with sync_playwright() as p:
    br = p.chromium.launch()
    def pg(w=1000, h=600):
        return br.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
    pairs = [("5000", "mono"), ("5002", "micro")]
    for port, tag in pairs:
        base = f"http://127.0.0.1:{port}"
        pgx = pg(); pgx.goto(base + "/"); pgx.screenshot(path=OUT + f"{tag}_index.png"); pgx.close()
    base = "http://127.0.0.1:5000"
    x = pg(); x.goto(base + "/menu"); x.screenshot(path=OUT + "menu.png")
    x.goto(base + "/menu?q=sh"); x.screenshot(path=OUT + "menu_search.png")
    x.goto(base + "/menu/add"); x.screenshot(path=OUT + "menu_add.png")
    x.goto(base + "/orders/new"); x.screenshot(path=OUT + "order_new.png", full_page=True)
    x.goto(base + "/orders/1"); x.screenshot(path=OUT + "mono_order.png", full_page=True)
    x.goto(base + "/orders/3"); x.screenshot(path=OUT + "mono_order_active.png", full_page=True)
    x.close()
    x = pg(); x.goto("http://127.0.0.1:5002/orders/2"); x.screenshot(path=OUT + "micro_order.png", full_page=True); x.close()
    # API javoblari terminal ko'rinishida
    H = {"X-API-Key": "demo-key"}
    lines = []
    def curl(cmd, r):
        lines.append("$ " + cmd); lines.append(r.text.strip()); lines.append(f"[HTTP {r.status_code}]"); lines.append("")
    u = "http://127.0.0.1:5001"
    curl("curl http://localhost:5001/health", requests.get(u + "/health"))
    curl("curl http://localhost:5001/api/status/1   (kalitsiz)", requests.get(u + "/api/status/1"))
    curl("curl -H 'X-API-Key: demo-key' http://localhost:5001/api/status/1", requests.get(u + "/api/status/1", headers=H))
    curl("curl -H 'X-API-Key: demo-key' 'http://localhost:5001/api/status?ids=1,2,3'", requests.get(u + "/api/status?ids=1,2,3", headers=H))
    curl("curl -X PUT -H 'X-API-Key: demo-key' -H 'Content-Type: application/json' -d '{\"status\":\"yangi\"}' http://localhost:5001/api/status/1",
         requests.put(u + "/api/status/1", json={"status": "yangi"}, headers=H))
    curl("curl -H 'X-API-Key: demo-key' http://localhost:5001/api/status/2/history", requests.get(u + "/api/status/2/history", headers=H))
    t = pg(960, 700); t.set_content(term("Terminal - status-service REST API", "\n".join(lines), "api")); t.screenshot(path=OUT + "term_api.png", full_page=True); t.close()
    for d, name in (("monolith", "term_pytest_mono"), ("status-service", "term_pytest_status")):
        out = subprocess.run(["python", "-m", "pytest", "-v"], cwd=f"/home/claude/restoran/{d}", capture_output=True, text=True).stdout
        t = pg(960, 400); t.set_content(term(f"Terminal - {d} testlari", f"$ cd {d}\n$ python -m pytest -v\n" + out, name)); t.screenshot(path=OUT + name + ".png", full_page=True); t.close()
    br.close()
print("done")
