"""
Pruebas de calidad (QA) del banco de preguntas del quiz.

Revisa a fondo cada pregunta buscando errores que no deben aparecer en la
presentación: LaTeX mal formado, respuestas duplicadas, distractores que
colisionan con la correcta, áreas mal calculadas, fugas de datos en la API, etc.

Uso:  python scripts/qa_check.py
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

import sympy as sp
import engine as eng
from quiz_bank import ALL_EXERCISES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_PATH = os.path.join(ROOT, 'quiz_bank.json')

errors = []
warnings = []


def err(qid, msg):
    errors.append(f"[ERROR] {qid}: {msg}")


def warn(qid, msg):
    warnings.append(f"[AVISO] {qid}: {msg}")


# Macros de LaTeX que MathJax NO reconoce por defecto y romperían el render.
# (\sen es el error clásico en español; lo correcto es \operatorname{sen}.)
BAD_LATEX_MACROS = [r'\sen', r'\tg', r'\ctg', r'\arcsen', r'\senh']


def check_latex_string(qid, field, s):
    if s is None:
        return
    if not isinstance(s, str):
        return
    for macro in BAD_LATEX_MACROS:
        # Detecta la macro solo si NO va precedida de \operatorname{
        pattern = re.compile(re.escape(macro) + r'(?![a-zA-Z])')
        for m in pattern.finditer(s):
            start = m.start()
            preceding = s[max(0, start - 15):start]
            if 'operatorname' not in preceding:
                err(qid, f"macro LaTeX inválida '{macro}' en {field}: ...{s[max(0,start-10):start+15]}...")
    # Llaves balanceadas
    if s.count('{') != s.count('}'):
        err(qid, f"llaves desbalanceadas en {field}: {s[:60]}")
    # $ balanceados (número par)
    if s.count('$') % 2 != 0:
        err(qid, f"delimitadores '$' impares en {field}: {s[:60]}")


def main():
    with open(BANK_PATH, encoding='utf-8') as f:
        bank = json.load(f)

    print(f"Revisando {len(bank)} preguntas del banco...\n")

    ids = [q['id'] for q in bank]
    dupe_ids = {i for i in ids if ids.count(i) > 1}
    if dupe_ids:
        err('GLOBAL', f"IDs duplicados: {dupe_ids}")

    for q in bank:
        qid = q['id']

        # --- 1. Estructura mínima ---
        if 'options' not in q or len(q['options']) != 4:
            err(qid, f"debe tener exactamente 4 opciones (tiene {len(q.get('options', []))})")
            continue
        ci = q.get('correct_index')
        if ci is None or not (0 <= ci < 4):
            err(qid, f"correct_index inválido: {ci}")
            continue

        # --- 2. LaTeX de todos los campos de texto ---
        for field in ('statement_latex', 'exact_area_latex', 'question', 'explanation'):
            check_latex_string(qid, field, q.get(field))
        for i, opt in enumerate(q['options']):
            check_latex_string(qid, f"opción[{i}]", opt.get('label'))

        # --- 3. Opciones distintas entre sí ---
        labels = [o['label'] for o in q['options']]
        if len(set(labels)) != 4:
            err(qid, f"opciones con etiquetas repetidas: {labels}")
        values = [o['value'] for o in q['options']]
        if len(set(map(str, values))) != 4:
            err(qid, f"opciones con valores repetidos: {values}")

        # --- 4. Preguntas de gráfica: recomputar el área y validar ---
        if q['type'] == 'graph':
            ex = next((e for e in ALL_EXERCISES if e['id'] == qid), None)
            if ex is None:
                warn(qid, "no se encontró la definición original para revalidar")
            else:
                try:
                    recomputed = eng.compute_area(
                        ex['f_x'], ex.get('g_x', '0'), ex.get('a'), ex.get('b'), ex.get('axis', 'x')
                    )
                    correct_val = q['options'][ci]['value']
                    if abs(recomputed['exact_area_decimal'] - correct_val) > 1e-3:
                        err(qid, f"área correcta ({correct_val}) no coincide con recálculo ({recomputed['exact_area_decimal']})")
                    # El área debe ser positiva
                    if correct_val <= 0:
                        err(qid, f"área correcta no positiva: {correct_val}")
                    # Los distractores deben diferir claramente de la correcta
                    for j, v in enumerate(values):
                        if j != ci and abs(v - correct_val) / max(abs(correct_val), 1e-6) < 0.02:
                            err(qid, f"distractor[{j}]={v} demasiado cerca de la correcta {correct_val}")
                    # plot_data no vacío
                    pd = q.get('plot_data', {})
                    npts = len(pd.get('x', pd.get('y', [])))
                    if npts < 10:
                        err(qid, f"plot_data casi vacío ({npts} puntos)")
                except Exception as e:
                    err(qid, f"falló el recálculo del área: {e}")

        # --- 5. Fuga de datos: correct_index NO debe viajar en la respuesta pública ---
        # (se valida por separado en check_api_leak)

    check_api_leak()

    # --- Reporte ---
    print("=" * 60)
    if errors:
        print(f"\n❌ {len(errors)} ERROR(es) encontrados:\n")
        for e in errors:
            print("  " + e)
    else:
        print("\n✅ Sin errores en el banco.")

    if warnings:
        print(f"\n⚠️  {len(warnings)} aviso(s):\n")
        for w in warnings:
            print("  " + w)

    print("\n" + "=" * 60)
    return 1 if errors else 0


def check_api_leak():
    """Verifica que /api/quiz/questions no exponga la respuesta correcta."""
    try:
        import app as A
    except Exception as e:
        warn('API', f"no se pudo importar la app para probar fugas: {e}")
        return

    client = A.app.test_client()
    for level in ('facil', 'medio', 'dificil', 'mixto', 'bonus'):
        r = client.get(f'/api/quiz/questions?level={level}&count=30')
        if r.status_code != 200:
            err('API', f"nivel {level} devolvió status {r.status_code}")
            continue
        data = r.get_json()
        for q in data.get('questions', []):
            leaked = [k for k in ('correct_index', 'correct_value', 'correct_label',
                                  'exact_area_latex', 'sub_intervals', 'explanation') if k in q]
            if leaked:
                err('API', f"pregunta {q['id']} (nivel {level}) filtra: {leaked}")


if __name__ == '__main__':
    sys.exit(main())
