"""Dibuja los paneles del README (docs/readme/): cabecera, pasos, cifras, pilares y botones.

  python docs/paneles_readme.py .

Los textos y cifras de los paneles estan en este archivo: si cambian en el README, se cambian aqui y se vuelve a correr.
Necesita playwright (pip install playwright) y Chrome o el Chromium de playwright; solo hace falta para rehacer las
imagenes.

El estilo: negro puro, letra delgada (Manrope 200-300 para titulos y cifras), lineas de un pixel en lugar de cajas y
degradados, y un solo color fuera del blanco: el de la imagen termica.
"""
import base64, os, shutil, sys
from playwright.sync_api import sync_playwright
R = os.path.abspath(sys.argv[1]); SAL = os.path.join(R, "docs", "readme"); os.makedirs(SAL, exist_ok=True)
b64 = lambda ruta: base64.b64encode(open(ruta, "rb").read()).decode()
PESOS = {200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium"}
FUENTES = "".join(f"@font-face {{ font-family: Manrope; font-weight: {p}; src: url(data:font/woff2;base64,{b64(f'{R}/fuentes/Manrope-{n}.woff2')}); }}\n"
                  for p, n in PESOS.items())
TERM = b64(f"{R}/docs/readme/portada_termica.jpg")              # la toma inclinada simulada, con las reses en volumen: docs/termica_portada.py
LINEA = "rgba(255,255,255,.09)"
CSS = FUENTES + f"""
* {{ box-sizing: border-box; margin: 0; }}
html, body {{ background: transparent; }}
body {{ width: 880px; font-family: Manrope, sans-serif; font-weight: 400; color: #f4f4f2; -webkit-font-smoothing: antialiased; }}
.panel {{ width: 880px; background: #000; border: 1px solid {LINEA}; border-radius: 14px; overflow: hidden; }}
.sub {{ color: rgba(255,255,255,.5); }}
h1, .num {{ font-weight: 200; }}
h3 {{ font-weight: 500; }}
.pill {{ display: inline-flex; align-items: center; gap: 8px; height: 38px; padding: 0 18px; border-radius: 999px; background: #000;
        border: 1px solid rgba(255,255,255,.16); font-size: 13px; font-weight: 500; letter-spacing: .1px; color: #f4f4f2; white-space: nowrap; }}
.pill.blanca {{ background: #f4f4f2; border-color: #f4f4f2; color: #000; }}
"""
def pagina(cuerpo): return f"<!doctype html><html><head><meta charset='utf8'><style>{CSS}</style></head><body>{cuerpo}</body></html>"

# la marca de AGI: un solo trazo, los cuernos bajan y rodean un punto (el aro baja hasta y=428: la caja llega a 442)
MARCA = """<svg width="22" height="24" viewBox="86 92 340 350" overflow="visible" fill="none" stroke="#f4f4f2" stroke-linecap="round" stroke-linejoin="round">
  <path stroke-width="30" d="M 136 120 C 140 200, 176 236, 200 262 A 86 86 0 1 0 312 262 C 336 236, 372 200, 376 120"/>
  <circle cx="256" cy="328" r="24" fill="#f4f4f2" stroke="none"/></svg>"""

HERO = f"""<div class="panel" id="x" style="padding:0 0 52px">
  <div style="display:flex;align-items:center;justify-content:space-between;height:54px;padding:0 24px;border-bottom:1px solid {LINEA}">
    <div style="display:flex;align-items:center;gap:11px">{MARCA}<span style="font-size:14px;font-weight:500;letter-spacing:3px">AGI</span></div>
    <span class="sub" style="font-size:12px">Open portfolio project, MIT licence</span></div>
  <div style="position:relative;height:400px;overflow:hidden">
    <img src="data:image/jpeg;base64,{TERM}" style="position:absolute;left:0;top:-128px;width:880px">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,#000 0%,rgba(0,0,0,0) 14%,rgba(0,0,0,0) 62%,#000 97%),linear-gradient(90deg,#000 0%,rgba(0,0,0,0) 9%,rgba(0,0,0,0) 91%,#000 100%)"></div>
    <span style="position:absolute;right:24px;top:16px;font-size:11px;color:rgba(255,255,255,.55);border:1px solid rgba(255,255,255,.14);background:rgba(0,0,0,.5);border-radius:999px;padding:4px 11px">Simulated thermal frame</span></div>
  <h1 style="font-size:48px;line-height:1.08;text-align:center;letter-spacing:-1.4px;margin-top:-64px;position:relative">Cattle counting<br>from drone video</h1>
  <p class="sub" style="font-size:15px;line-height:1.6;text-align:center;max-width:560px;margin:20px auto 0">Counts every animal once, keeps a person in the loop to review
  each count, and issues digitally signed PDF reports from an encrypted local database.</p></div>"""

pasos = [("Video in", "A count point every time the drone advances half a frame"), ("Detect", "YOLOX-s on ONNX Runtime, on the CPU"),
         ("One animal, one number", "Every point stitched onto a single ground plane"), ("Human review", "The player stops at each point to add or remove boxes"),
         ("Signed report", "Branded PDF signed with Ed25519")]
nodos = "".join(f"""<div style="flex:1;padding:0 14px 0 {0 if i == 0 else 14}px">
   <div style="display:flex;align-items:center;height:12px;margin-bottom:22px">
     <div style="width:7px;height:7px;border-radius:50%;background:{'#f4f4f2' if i == 0 else 'transparent'};border:1px solid rgba(255,255,255,.7)"></div>
     <div style="flex:1;height:1px;margin-left:10px;background:{'transparent' if i == len(pasos) - 1 else 'rgba(255,255,255,.16)'}"></div></div>
   <div class="sub" style="font-size:11.5px;font-weight:500;letter-spacing:.4px">0{i + 1}</div>
   <h3 style="font-size:15px;line-height:1.3;margin:8px 0 8px">{t}</h3>
   <div class="sub" style="font-size:12.5px;line-height:1.5">{s}</div></div>""" for i, (t, s) in enumerate(pasos))
PIPE = f"""<div class="panel" id="x" style="padding:40px 36px 42px">
  <div style="display:flex">{nodos}</div></div>"""

cifras = [("−1.2%", "Total count error", "466 test images, 6,240 animals"), ("91.9%", "Precision", "Recall 90.8% at confidence 0.30"),
          ("96/96", "No double counting", "Automated test on a simulated two-line flight")]
RES = f"""<div class="panel" id="x" style="padding:40px 0 30px">
  <div style="display:flex">""" + "".join(f"""<div style="flex:1;padding:0 36px;{'border-left:1px solid ' + LINEA if i else ''}">
    <div class="num" style="font-size:56px;line-height:1;letter-spacing:-2px">{n}</div><h3 style="font-size:15px;margin:22px 0 7px">{t}</h3>
    <div class="sub" style="font-size:12.5px;line-height:1.5">{s}</div></div>""" for i, (n, t, s) in enumerate(cifras)) + f"""</div>
  <p class="sub" style="font-size:11.5px;margin:34px 36px 0;padding-top:18px;border-top:1px solid {LINEA}">Measured on the WAID dataset and on simulated flights built from it. Never tested in the field.</p></div>"""

ICO = {"cuadre": '<path d="M5 8h14M5 16h14M8 5l-3 3 3 3M16 13l3 3-3 3"/>',
       "candado": '<rect x="5.5" y="10.5" width="13" height="9" rx="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
       "firma": '<path d="M12 3.5l7 2.6v5.2c0 4.3-2.9 7.6-7 9.2-4.1-1.6-7-4.9-7-9.2V6.1z"/><path d="M9 12l2.2 2.2L15.2 10"/>'}
pilares = [("cuadre", "Inventory, not just counts", "Each count is compared with the previous one plus sales, purchases, births and deaths. Unexplained gaps are flagged."),
           ("candado", "Encrypted on the computer", "SQLCipher database (AES-256) with a key slot per user, a recovery code and encrypted backups."),
           ("firma", "Tamper-evident reports", "Ed25519 signature over the totals, the image hashes, the PDF hash and the audit-log hash.")]
PIL = f"""<div class="panel" id="x" style="padding:38px 0 40px"><div style="display:flex">""" + "".join(f"""<div style="flex:1;padding:0 36px;{'border-left:1px solid ' + LINEA if n else ''}">
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#f4f4f2" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">{ICO[i]}</svg>
    <h3 style="font-size:15px;margin:22px 0 9px">{t}</h3><div class="sub" style="font-size:12.5px;line-height:1.6">{s}</div></div>""" for n, (i, t, s) in enumerate(pilares)) + "</div></div>"

BOTONES = {"btn_how": ("How it works", 0), "btn_results": ("Results", 0), "btn_showcase": ("Showcase", 0), "btn_security": ("Security", 0),
           "btn_run": ("Run it", 1), "btn_faq": ("FAQ", 0),
           "lnk_report": ("Sample signed report  ↗", 0), "lnk_ci": ("Windows build and tests  ↗", 0), "lnk_waid": ("WAID dataset  ↗", 0), "lnk_yolox": ("YOLOX  ↗", 0)}

with sync_playwright() as p:
    chrome = next((c for c in ("/usr/bin/google-chrome", shutil.which("google-chrome") or "") if c and os.path.exists(c)), None)
    nav = p.chromium.launch(**({"executable_path": chrome} if chrome else {}), args=["--no-sandbox"])
    pg = nav.new_page(viewport={"width": 880, "height": 900}, device_scale_factor=2)
    for nombre, html in (("hero", HERO), ("pipeline", PIPE), ("results", RES), ("pillars", PIL)):
        pg.set_content(pagina(html)); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        pg.locator("#x").screenshot(path=os.path.join(SAL, nombre + ".png"), omit_background=True)
    for nombre, (texto, blanca) in BOTONES.items():
        pg.set_content(pagina(f'<span id="x" class="pill{" blanca" if blanca else ""}">{texto}</span>')); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(60)
        pg.locator("#x").screenshot(path=os.path.join(SAL, nombre + ".png"), omit_background=True)
    nav.close()
for f in sorted(os.listdir(SAL)): print(f, os.path.getsize(os.path.join(SAL, f)) // 1024, "KB")
