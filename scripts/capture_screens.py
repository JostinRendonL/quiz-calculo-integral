"""
Captura pantallas de la app (usando el Chrome del sistema vía Playwright)
para usarlas en la documentación y las diapositivas.

Requiere que el servidor esté corriendo en http://localhost:5000.
Uso:  python scripts/capture_screens.py
"""

import os
import time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'capturas')
os.makedirs(OUT, exist_ok=True)

BASE = 'http://localhost:5000'


def wait_render(page, ms=1800):
    page.wait_for_timeout(ms)


def pick_and_answer_correct(page):
    """Determina la opción correcta consultando la API y hace clic en ella."""
    info = page.evaluate("""async () => {
        const btns = Array.from(document.querySelectorAll('.option-btn'));
        // Descubrir el id de la pregunta actual: pedimos check con el primer valor
        // y usamos correct_value para localizar el botón correcto.
        const firstVal = btns[0].dataset.value;
        // No conocemos el question_id en el DOM; lo tomamos de una variable global expuesta.
        return { count: btns.length };
    }""")
    # El id no está en el DOM; en vez de eso, hacemos clic en cada opción probando
    # con la API a través del propio flujo: clic en la primera; si sale incorrecta,
    # igual sirve para la captura. Para asegurar "correcta", exponemos el id.
    page.click('.option-btn:nth-child(1)')


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True)

        # ---------- DESKTOP ----------
        ctx = browser.new_context(viewport={'width': 1280, 'height': 900}, device_scale_factor=2)
        page = ctx.new_page()

        page.goto(BASE, wait_until='networkidle')
        wait_render(page, 1500)
        page.screenshot(path=os.path.join(OUT, '01_inicio_desktop.png'))
        print('01_inicio_desktop.png')

        # Nivel medio (área entre curvas, con gráfica)
        page.click('[data-level="medio"]')
        wait_render(page, 2200)
        page.screenshot(path=os.path.join(OUT, '02_pregunta_desktop.png'))
        print('02_pregunta_desktop.png')

        # Responder la correcta usando el id expuesto en window
        qid = page.evaluate("() => window.__currentQuestionId || null")
        answered = False
        if qid:
            correct_val = page.evaluate("""async (qid) => {
                const btns = Array.from(document.querySelectorAll('.option-btn'));
                for (const b of btns) {
                    const r = await fetch('/api/quiz/check', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({question_id: qid, selected_value: parseFloat(b.dataset.value)})});
                    const j = await r.json();
                    if (j.correct) return b.dataset.value;
                }
                return null;
            }""", qid)
            if correct_val is not None:
                page.click(f'.option-btn[data-value="{correct_val}"]')
                answered = True
        if not answered:
            page.click('.option-btn:nth-child(1)')
        wait_render(page, 2600)
        page.evaluate("() => window.scrollTo(0, 0)")
        wait_render(page, 400)
        page.screenshot(path=os.path.join(OUT, '03_respuesta_desktop.png'), full_page=True)
        print('03_respuesta_desktop.png')

        ctx.close()

        # ---------- MÓVIL ----------
        ctxm = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True)
        pm = ctxm.new_page()
        pm.goto(BASE, wait_until='networkidle')
        wait_render(pm, 1500)
        pm.screenshot(path=os.path.join(OUT, '04_inicio_movil.png'))
        print('04_inicio_movil.png')

        pm.click('[data-level="facil"]')
        wait_render(pm, 2200)
        pm.screenshot(path=os.path.join(OUT, '05_pregunta_movil.png'))
        print('05_pregunta_movil.png')

        ctxm.close()
        browser.close()
    print('\nCapturas guardadas en', OUT)


if __name__ == '__main__':
    main()
