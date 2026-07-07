"""
Genera imágenes tipo "editor de código" (resaltado de sintaxis, tema oscuro)
con fragmentos reales del proyecto, para usarlas en la presentación.

Requiere internet (carga highlight.js por CDN) y el Chrome del sistema.
Uso:  python scripts/capture_code.py
"""

import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'capturas')
os.makedirs(OUT, exist_ok=True)

SNIPPETS = [
    {
        "file": "code_engine.png",
        "name": "engine.py",
        "lang": "python",
        "code": '''import sympy as sp
from scipy.integrate import quad

# El integrando es la funcion de arriba menos la de abajo
integrando = sp.simplify(f_expr - g_expr)

# 1) Antiderivada  ->  integral indefinida  F(x)
F = sp.integrate(integrando, x)

# 2) Integral definida (area exacta)  =  F(b) - F(a)
area_exacta = sp.integrate(integrando, (x, a, b))
F_en_b = F.subs(x, b)
F_en_a = F.subs(x, a)

# 3) Verificacion numerica independiente con SciPy
area_num, _ = quad(lambda v: abs(f(v) - g(v)), a, b)''',
    },
    {
        "file": "code_bank.png",
        "name": "quiz_bank.py",
        "lang": "python",
        "code": '''# Banco de ejercicios CURADO (no se generan al azar):
# cada funcion y cada limite estan definidos a mano.

EXERCISES_FACIL = [
    {"id": "F1", "f_x": "x^2",     "g_x": "0", "a": 0, "b": 3},
    {"id": "F3", "f_x": "4-x^2",   "g_x": "0", "a": -2, "b": 2},
    {"id": "F5", "f_x": "sqrt(x)", "g_x": "0", "a": 0, "b": 4},
]

EXERCISES_MEDIO = [
    {"id": "M1", "f_x": "x^2",   "g_x": "x",   "a": None, "b": None},
    {"id": "M2", "f_x": "8-x^2", "g_x": "x^2", "a": None, "b": None},
]
# a/b en None  ->  se calculan solos con los puntos de corte''',
    },
    {
        "file": "code_docker.png",
        "name": "Dockerfile",
        "lang": "dockerfile",
        "code": '''FROM python:3.12-slim
WORKDIR /app

# Instalar librerias (Flask, SymPy, SciPy, ...)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# Servidor de produccion para el VPS
CMD gunicorn app:app --bind 0.0.0.0:$PORT --workers 2''',
    },
]

HTML = """
<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/atom-one-dark.min.css">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background:#f3f5f8; padding:34px; font-family:'Segoe UI',sans-serif; }}
  .win {{ width:920px; border-radius:14px; overflow:hidden; box-shadow:0 18px 50px rgba(20,30,55,.28);
          background:#282c34; }}
  .bar {{ height:44px; background:#21252b; display:flex; align-items:center; padding:0 16px; gap:8px; }}
  .dot {{ width:13px; height:13px; border-radius:50%; }}
  .r{{background:#ff5f57}} .y{{background:#febc2e}} .g{{background:#28c840}}
  .fname {{ color:#9aa4b2; font-size:15px; margin-left:14px; font-family:'JetBrains Mono',Consolas,monospace; }}
  pre {{ margin:0; }}
  code {{ font-family:'JetBrains Mono',Consolas,monospace; font-size:18px; line-height:1.7;
          padding:22px 26px !important; display:block; }}
</style></head>
<body>
  <div class="win" id="win">
    <div class="bar"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
      <span class="fname">{name}</span></div>
    <pre><code class="language-{lang}" id="code"></code></pre>
  </div>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
</body></html>
"""


def main():
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", headless=True)
        page = b.new_context(viewport={"width": 1000, "height": 800}, device_scale_factor=2).new_page()
        for s in SNIPPETS:
            page.set_content(HTML.format(name=s["name"], lang=s["lang"]))
            page.wait_for_timeout(400)
            page.evaluate("""(code) => {
                const el = document.getElementById('code');
                el.textContent = code;
                window.hljs.highlightElement(el);
            }""", s["code"])
            page.wait_for_timeout(500)
            page.locator("#win").screenshot(path=os.path.join(OUT, s["file"]))
            print(s["file"])
        b.close()
    print("Listo ->", OUT)


if __name__ == "__main__":
    main()
