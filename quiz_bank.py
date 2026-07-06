"""
Banco curado de ejercicios para el Quiz de Área Bajo/Entre Curvas.

Los ejercicios NO se generan al azar: las funciones y límites están fijados
a mano en las listas de abajo. Lo único aleatorio es (a) cuáles preguntas del
banco se muestran en cada partida y (b) el orden de las 4 opciones.

Cada ejercicio se resuelve con el motor de engine.py (integración simbólica
real), así que la respuesta correcta y el procedimiento paso a paso siempre
son matemáticamente consistentes con la función y los límites definidos.
"""

import random
import math
import sympy as sp

import engine as eng

TWO_PI = 6.283185307179586
PI = 3.141592653589793


# ---------------------------------------------------------------------------
# Definiciones curadas: {id, f_x, g_x, a, b, axis}
# a/b en None => se autodetectan a partir de las intersecciones de f y g.
# g_x en '0' => área bajo una sola curva.
# ---------------------------------------------------------------------------

EXERCISES_FACIL = [
    {'id': 'F1', 'f_x': 'x^2', 'g_x': '0', 'a': 0, 'b': 3, 'axis': 'x'},
    {'id': 'F2', 'f_x': 'x^3+1', 'g_x': '0', 'a': 0, 'b': 3, 'axis': 'x'},
    {'id': 'F3', 'f_x': '4-x^2', 'g_x': '0', 'a': -2, 'b': 2, 'axis': 'x'},
    {'id': 'F4', 'f_x': 'x^2+1', 'g_x': '0', 'a': 0, 'b': 2, 'axis': 'x'},
    {'id': 'F5', 'f_x': 'sqrt(x)', 'g_x': '0', 'a': 0, 'b': 4, 'axis': 'x'},
    {'id': 'F6', 'f_x': '3x+2', 'g_x': '0', 'a': 0, 'b': 4, 'axis': 'x'},
    {'id': 'F7', 'f_x': '6x-x^2', 'g_x': '0', 'a': 0, 'b': 6, 'axis': 'x'},
    {'id': 'F8', 'f_x': 'x^2-4x+5', 'g_x': '0', 'a': 0, 'b': 4, 'axis': 'x'},
    {'id': 'F9', 'f_x': 'x^2', 'g_x': '0', 'a': 1, 'b': 4, 'axis': 'x'},
    {'id': 'F10', 'f_x': '9-x^2', 'g_x': '0', 'a': -3, 'b': 3, 'axis': 'x'},
    {'id': 'F11', 'f_x': '2x^2+1', 'g_x': '0', 'a': 0, 'b': 3, 'axis': 'x'},
    {'id': 'F12', 'f_x': 'x^3', 'g_x': '0', 'a': 0, 'b': 2, 'axis': 'x'},
]

EXERCISES_MEDIO = [
    {'id': 'M1', 'f_x': 'x^2', 'g_x': 'x', 'a': None, 'b': None, 'axis': 'x'},
    {'id': 'M2', 'f_x': '8-x^2', 'g_x': 'x^2', 'a': None, 'b': None, 'axis': 'x'},
    {'id': 'M3', 'f_x': 'sqrt(x)', 'g_x': 'x^2', 'a': 0, 'b': 1, 'axis': 'x'},
    {'id': 'M4', 'f_x': '6x-x^2', 'g_x': 'x^2-2x', 'a': None, 'b': None, 'axis': 'x'},
    {'id': 'M5', 'f_x': '4-x^2', 'g_x': 'x^2-4', 'a': None, 'b': None, 'axis': 'x'},
    {'id': 'M6', 'f_x': 'x^2', 'g_x': '4x-x^2', 'a': None, 'b': None, 'axis': 'x'},
    {'id': 'M7', 'f_x': 'x^3', 'g_x': 'x^2', 'a': 0, 'b': 1, 'axis': 'x'},
    {'id': 'M8', 'f_x': 'x', 'g_x': 'x^2-2x', 'a': None, 'b': None, 'axis': 'x'},
    {'id': 'M9', 'f_x': '2x+3', 'g_x': 'x^2', 'a': None, 'b': None, 'axis': 'x'},
    {'id': 'M10', 'f_x': 'x+2', 'g_x': 'x^2', 'a': None, 'b': None, 'axis': 'x'},
    {'id': 'M11', 'f_x': '5-x^2', 'g_x': 'x^2-3', 'a': None, 'b': None, 'axis': 'x'},
    {'id': 'M12', 'f_x': 'x^2+2x', 'g_x': '3x+2', 'a': None, 'b': None, 'axis': 'x'},
]

EXERCISES_DIFICIL = [
    {'id': 'D1', 'f_x': 'x^3', 'g_x': 'x', 'a': -2, 'b': 2, 'axis': 'x'},
    {'id': 'D2', 'f_x': 'sin(x)', 'g_x': '0', 'a': 0, 'b': TWO_PI, 'axis': 'x'},
    {'id': 'D3', 'f_x': 'x^3-3x', 'g_x': '0', 'a': -2, 'b': 2, 'axis': 'x'},
    {'id': 'D4', 'f_x': 'y^2', 'g_x': 'y', 'a': None, 'b': None, 'axis': 'y'},
    {'id': 'D5', 'f_x': '4-y^2', 'g_x': '0', 'a': -2, 'b': 2, 'axis': 'y'},
    {'id': 'D6', 'f_x': 'y', 'g_x': 'y^2-2y', 'a': None, 'b': None, 'axis': 'y'},
    {'id': 'D7', 'f_x': 'x^3-x', 'g_x': '0', 'a': -1, 'b': 1, 'axis': 'x'},
    {'id': 'D8', 'f_x': 'cos(x)', 'g_x': '0', 'a': 0, 'b': PI, 'axis': 'x'},
    {'id': 'D9', 'f_x': 'y^3', 'g_x': 'y', 'a': -2, 'b': 2, 'axis': 'y'},
]

ALL_EXERCISES = (
    [dict(ex, level='facil') for ex in EXERCISES_FACIL] +
    [dict(ex, level='medio') for ex in EXERCISES_MEDIO] +
    [dict(ex, level='dificil') for ex in EXERCISES_DIFICIL]
)


# ---------------------------------------------------------------------------
# Preguntas de teoría / técnicas de integración (bonus, curadas a mano,
# no requieren el motor de cómputo).
# ---------------------------------------------------------------------------

BONUS_QUESTIONS = [
    {
        'id': 'T1',
        'question': r"¿Qué sustitución trigonométrica se usa para una expresión de la forma $\sqrt{a^2 - x^2}$?",
        'options': [r"$x = a\operatorname{sen}(t)$", r"$x = a\tan(t)$", r"$x = a\sec(t)$", r"$x = a\cos(t) + 1$"],
        'correct_index': 0,
        'explanation': r"Cuando aparece $\sqrt{a^2 - x^2}$ se usa $x = a\operatorname{sen}(t)$, porque así $a^2 - x^2 = a^2(1-\operatorname{sen}^2 t) = a^2\cos^2 t$, eliminando la raíz."
    },
    {
        'id': 'T2',
        'question': r"¿Qué sustitución trigonométrica se usa para una expresión de la forma $\sqrt{a^2 + x^2}$?",
        'options': [r"$x = a\operatorname{sen}(t)$", r"$x = a\tan(t)$", r"$x = a\sec(t)$", r"$x = a\csc(t)$"],
        'correct_index': 1,
        'explanation': r"Con $\sqrt{a^2 + x^2}$ se usa $x = a\tan(t)$, ya que $a^2 + a^2\tan^2 t = a^2\sec^2 t$."
    },
    {
        'id': 'T3',
        'question': r"¿Qué sustitución trigonométrica se usa para una expresión de la forma $\sqrt{x^2 - a^2}$?",
        'options': [r"$x = a\operatorname{sen}(t)$", r"$x = a\tan(t)$", r"$x = a\sec(t)$", r"$x = a\cot(t)$"],
        'correct_index': 2,
        'explanation': r"Con $\sqrt{x^2 - a^2}$ se usa $x = a\sec(t)$, porque $a^2\sec^2 t - a^2 = a^2\tan^2 t$."
    },
    {
        'id': 'T4',
        'question': r"En integración por partes, ¿cuál es la fórmula correcta?",
        'options': [
            r"$\int u\,dv = uv - \int v\,du$",
            r"$\int u\,dv = uv + \int v\,du$",
            r"$\int u\,dv = u'v - \int v\,du$",
            r"$\int u\,dv = \int u\,du - \int v\,dv$"
        ],
        'correct_index': 0,
        'explanation': r"La fórmula de integración por partes es $\int u\,dv = uv - \int v\,du$, derivada de la regla del producto."
    },
    {
        'id': 'T5',
        'question': "¿Cuál es el planteamiento correcto del área entre dos curvas f(x) y g(x) en el eje X, cuando f(x) está arriba en [a,b]?",
        'options': [
            r"$\int_{a}^{b} [f(x) - g(x)]\,dx$",
            r"$\int_{a}^{b} [g(x) - f(x)]\,dx$",
            r"$\int_{a}^{b} f(x)\cdot g(x)\,dx$",
            r"$\int_{a}^{b} [f(x) + g(x)]\,dx$"
        ],
        'correct_index': 0,
        'explanation': "El área es la integral de la función de arriba menos la de abajo: (función superior) - (función inferior)."
    },
    {
        'id': 'T6',
        'question': "¿Cuál es el planteamiento correcto del área entre dos curvas f(y) y g(y) en el eje Y, cuando f(y) está a la derecha en [c,d]?",
        'options': [
            r"$\int_{c}^{d} [f(y) - g(y)]\,dy$",
            r"$\int_{c}^{d} [g(y) - f(y)]\,dy$",
            r"$\int_{c}^{d} [f(y) - g(y)]\,dx$",
            r"$\int_{c}^{d} f(y)\,dy - d$"
        ],
        'correct_index': 0,
        'explanation': "Igual que en el eje X pero integrando respecto a y: (función a la derecha) - (función a la izquierda), en dy."
    },
    {
        'id': 'T7',
        'question': "Si dos curvas se cruzan varias veces dentro de [a,b], ¿qué se debe hacer antes de integrar?",
        'options': [
            "Encontrar todos los puntos de intersección y partir [a,b] en subintervalos (uno por cada región)",
            "Ignorar los cruces e integrar directamente en todo [a,b]",
            "Usar solamente el primer punto de cruce como límite superior",
            "Sumar las dos funciones en vez de restarlas"
        ],
        'correct_index': 0,
        'explanation': "Cada vez que las curvas se cruzan cambia cuál función está arriba, así que hay que partir el intervalo e integrar cada región (lóbulo) por separado."
    },
    {
        'id': 'T8',
        'question': r"Tras sustituir $x = a\operatorname{sen}(t)$ en $\sqrt{a^2 - x^2}$, ¿en qué se simplifica la raíz?",
        'options': [r"$a\cos(t)$", r"$a\operatorname{sen}(t)$", r"$a\tan(t)$", r"$a$"],
        'correct_index': 0,
        'explanation': r"$\sqrt{a^2 - a^2\operatorname{sen}^2 t} = \sqrt{a^2\cos^2 t} = a\cos(t)$, usando la identidad $\operatorname{sen}^2 t + \cos^2 t = 1$."
    },
]


def _far_enough(a, b, reference):
    scale = max(abs(reference), 1e-6)
    return abs(a - b) / scale > 0.03


def _safe_float(expr):
    try:
        v = float(expr.evalf())
        if math.isnan(v) or math.isinf(v):
            return None
        return v
    except Exception:
        return None


def generate_distractors(ex_def, computed, n=3):
    """
    Genera n respuestas incorrectas plausibles a partir de errores típicos
    de estudiante, reutilizando las mismas funciones/límites del ejercicio:
      1. Olvidar el valor absoluto/partición: integrar f-g de un tirón.
      2. Invertir el orden: integrar g-f de un tirón.
      3. Olvidar sumar el último lóbulo (cuando hay partición).
      4. Invertir los límites de integración.
    Si no alcanzan valores suficientemente distintos, rellena con
    perturbaciones numéricas del valor correcto.
    """
    axis = computed['integration_axis']
    var = sp.Symbol(axis)
    f_expr = eng.parse_math_expression(ex_def['f_x'], var)
    g_expr = eng.parse_math_expression(ex_def.get('g_x', '0') or '0', var)
    a_val = computed['a']
    b_val = computed['b']
    correct = computed['exact_area_decimal']

    candidates = []

    try:
        naive = sp.integrate(f_expr - g_expr, (var, a_val, b_val))
        v = _safe_float(naive)
        if v is not None:
            candidates.append(v)
    except Exception:
        pass

    try:
        naive_rev = sp.integrate(g_expr - f_expr, (var, a_val, b_val))
        v = _safe_float(naive_rev)
        if v is not None:
            candidates.append(v)
    except Exception:
        pass

    sub_intervals = computed.get('sub_intervals', [])
    if len(sub_intervals) > 1:
        partial = sum(s['exact_area_decimal'] for s in sub_intervals[:-1])
        candidates.append(partial)

    try:
        swapped = sp.integrate(f_expr - g_expr, (var, b_val, a_val))
        v = _safe_float(swapped)
        if v is not None:
            candidates.append(v)
    except Exception:
        pass

    chosen = []
    for c in candidates:
        if _far_enough(c, correct, correct) and all(_far_enough(c, e, correct) for e in chosen):
            chosen.append(c)
        if len(chosen) == n:
            break

    fallback_factors = [1.25, 0.75, 1.5, 0.5, -1.0, 2.0]
    i = 0
    while len(chosen) < n and i < len(fallback_factors):
        candidate = correct * fallback_factors[i] if correct != 0 else fallback_factors[i]
        if _far_enough(candidate, correct, correct) and all(_far_enough(candidate, e, correct) for e in chosen):
            chosen.append(candidate)
        i += 1

    return chosen[:n]


def _build_graph_question(ex_def):
    computed = eng.compute_area(
        ex_def['f_x'], ex_def.get('g_x', '0'),
        ex_def.get('a'), ex_def.get('b'), ex_def.get('axis', 'x')
    )
    correct_value = round(computed['exact_area_decimal'], 4)
    distractors = generate_distractors(ex_def, computed, n=3)

    option_values = [correct_value] + [round(d, 4) for d in distractors]
    indices = list(range(4))
    random.shuffle(indices)
    shuffled_values = [option_values[i] for i in indices]
    correct_index = shuffled_values.index(correct_value)

    options = [{'label': eng.format_latex_num(v), 'value': v} for v in shuffled_values]

    return {
        'id': ex_def['id'],
        'level': ex_def['level'],
        'type': 'graph',
        'axis': computed['integration_axis'],
        'statement_latex': computed['general_latex'],
        'plot_data': computed['plot_data'],
        'f_latex': computed['f_latex'],
        'g_latex': computed['g_latex'],
        'a': computed['a'],
        'b': computed['b'],
        'options': options,
        'correct_index': correct_index,
        'exact_area_latex': computed['exact_area_latex'],
        'sub_intervals': computed['sub_intervals'],
    }


def _build_theory_question(q_def):
    return {
        'id': q_def['id'],
        'level': 'bonus',
        'type': 'theory',
        'question': q_def['question'],
        'options': [{'label': opt, 'value': opt} for opt in q_def['options']],
        'correct_index': q_def['correct_index'],
        'explanation': q_def['explanation'],
    }


def build_bank():
    """
    Construye el banco completo de preguntas (ejercicios de gráfica +
    preguntas de teoría). Cualquier ejercicio que falle al calcularse
    (función mal definida, integral sin forma cerrada, etc.) se reporta
    en la consola y se omite del banco final.
    """
    questions = []
    for ex_def in ALL_EXERCISES:
        try:
            questions.append(_build_graph_question(ex_def))
        except Exception as e:
            print(f"[AVISO] Se omitió el ejercicio {ex_def['id']}: {e}")

    for q_def in BONUS_QUESTIONS:
        questions.append(_build_theory_question(q_def))

    return questions
