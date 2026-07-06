"""
Motor de cálculo de área bajo/entre curvas.
Integración simbólica (SymPy) con verificación numérica (SciPy).

Extraído de la antigua ruta /api/calculate para poder reutilizarse
tanto desde la app Flask como desde el generador del banco de preguntas del quiz.
"""

import math
import numpy as np
import sympy as sp
from scipy.integrate import quad
from scipy.optimize import brentq
from sympy.parsing.latex import parse_latex
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor
)
import steps_explainer as se

SYMPY_TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor
)


def format_latex_num(val):
    """Formatea números decimales para LaTeX sin ceros redundantes como 2.0000 -> 2"""
    try:
        f_val = float(val)
        if f_val.is_integer():
            return str(int(f_val))
        s = f"{round(f_val, 4)}"
        if '.' in s:
            s = s.rstrip('0').rstrip('.')
        return s
    except Exception:
        return str(val)


def parse_math_expression(expr_str, var=sp.Symbol('x')):
    """
    Convierte una cadena de texto a una expresión matemática de SymPy.
    Acepta notación natural como 'x^2', '2x', 'sin(x)', etc.
    También acepta formato LaTeX enviado desde MathLive.
    """
    if not expr_str or not isinstance(expr_str, str):
        raise ValueError("La expresión está vacía o no es válida.")

    expr_str = expr_str.strip()

    if '\\' in expr_str or '{' in expr_str or '^' in expr_str:
        try:
            parsed_expr = parse_latex(expr_str)
            allowed_symbols = {var, sp.Symbol('pi'), sp.Symbol('E')}
            free_symbols = parsed_expr.free_symbols
            invalid_symbols = free_symbols - allowed_symbols
            if invalid_symbols:
                invalid_names = ", ".join([str(s) for s in invalid_symbols])
                raise ValueError(f"Variables no permitidas: {invalid_names}. Usa solo '{var.name}'.")
            return parsed_expr
        except Exception:
            pass

    try:
        parsed_expr = parse_expr(expr_str, transformations=SYMPY_TRANSFORMATIONS)
        allowed_symbols = {var, sp.Symbol('pi'), sp.Symbol('E')}
        free_symbols = parsed_expr.free_symbols
        invalid_symbols = free_symbols - allowed_symbols
        if invalid_symbols:
            invalid_names = ", ".join([str(s) for s in invalid_symbols])
            raise ValueError(f"Variables no permitidas: {invalid_names}. Usa solo '{var.name}'.")
        return parsed_expr
    except Exception as e:
        raise ValueError(f"No se pudo interpretar '{expr_str}': {str(e)}")


def find_intersections(f_expr, g_expr, var=sp.Symbol('x'), search_range=(-10.0, 10.0), num_grid_points=1000):
    """
    Encuentra los puntos donde f(var) y g(var) se cruzan.
    Usa dos métodos combinados:
    1. Resolución exacta con SymPy (álgebra simbólica)
    2. Escaneo numérico con método de Brent (para funciones complicadas)
    """
    h_expr = f_expr - g_expr
    h_func_fast = sp.lambdify(var, h_expr, modules=['numpy'])

    intersections = set()

    try:
        symbolic_roots = sp.solve(h_expr, var)
        for root in symbolic_roots:
            if root.is_Real:
                val = float(root)
                if search_range[0] <= val <= search_range[1]:
                    intersections.add(round(val, 8))
            elif root.is_number:
                val = float(root.evalf())
                if search_range[0] <= val <= search_range[1]:
                    intersections.add(round(val, 8))
    except Exception:
        pass

    x_grid = np.linspace(search_range[0], search_range[1], num_grid_points)
    y_grid = []
    valid_x = []

    try:
        y_values = h_func_fast(x_grid)
        for i, val in enumerate(y_values):
            y_real = float(np.real(val))
            if not math.isnan(y_real) and not math.isinf(y_real):
                y_grid.append(y_real)
                valid_x.append(x_grid[i])
    except Exception:
        for val in x_grid:
            try:
                y_val = float(h_expr.subs(var, val).evalf())
                if not math.isnan(y_val) and not math.isinf(y_val):
                    y_grid.append(y_val)
                    valid_x.append(val)
            except Exception:
                pass

    for i in range(len(y_grid) - 1):
        x1, x2 = valid_x[i], valid_x[i + 1]
        y1, y2 = y_grid[i], y_grid[i + 1]

        if y1 * y2 <= 0:
            try:
                if y1 == 0:
                    root = x1
                elif y2 == 0:
                    root = x2
                else:
                    root = brentq(
                        lambda v: float(h_expr.subs(var, v).evalf()),
                        x1, x2, xtol=1e-8
                    )
                intersections.add(round(root, 8))
            except Exception:
                pass

    return sorted(list(intersections))


def compute_area(f_str, g_str='0', a=None, b=None, axis='x'):
    """
    Calcula el área entre f(var) y g(var) en [a, b] (var = x o y).

    Si g_str es '0', equivale a "área bajo una sola curva".
    Si a/b son None, se autodetectan a partir de las intersecciones de f y g.

    Devuelve un dict con: el área exacta (símbolica y decimal), la verificación
    numérica con SciPy, la partición por lóbulos con el desarrollo paso a paso
    de cada uno (antiderivada + Regla de Barrow), y los datos para graficar.

    Lanza ValueError con un mensaje legible si las funciones/límites no son válidos.
    """
    axis = (axis or 'x').lower().strip()
    if axis not in ('x', 'y'):
        axis = 'x'
    var = sp.Symbol(axis)

    f_str = (f_str or '').strip()
    g_str = (g_str or '0').strip()
    if not f_str:
        raise ValueError(f'Ingresa la función f({axis.upper()})')

    f_expr = parse_math_expression(f_str, var)
    g_expr = parse_math_expression(g_str, var)
    f_simplified = sp.simplify(f_expr)
    g_simplified = sp.simplify(g_expr)

    detected_intersections = find_intersections(f_expr, g_expr, var)

    auto_detected = False
    if a is None or b is None:
        if len(detected_intersections) < 2:
            raise ValueError(
                f'Solo se encontró {len(detected_intersections)} intersección(es): {detected_intersections}. '
                'Se necesitan al menos 2 puntos de cruce para calcular el área.'
            )
        a_val = detected_intersections[0]
        b_val = detected_intersections[-1]
        auto_detected = True
    else:
        a_val = float(a)
        b_val = float(b)
        if a_val >= b_val:
            raise ValueError('El límite inferior debe ser menor que el superior.')

    def eval_f(val):
        try:
            res = complex(f_expr.subs(var, val).evalf())
            if abs(res.imag) > 1e-9:
                raise ValueError()
            return float(res.real)
        except Exception:
            raise ValueError(f"f({axis}) no está definida en {axis} = {val}")

    def eval_g(val):
        try:
            res = complex(g_expr.subs(var, val).evalf())
            if abs(res.imag) > 1e-9:
                raise ValueError()
            return float(res.real)
        except Exception:
            raise ValueError(f"g({axis}) no está definida en {axis} = {val}")

    mid_roots = [r for r in detected_intersections if a_val + 1e-5 < r < b_val - 1e-5]
    sub_intervals_endpoints = [a_val] + mid_roots + [b_val]

    sub_intervals_data = []
    total_exact_area = sp.Integer(0)
    total_decimal_area = 0.0

    eval_f(a_val)
    eval_f(b_val)
    eval_g(a_val)
    eval_g(b_val)

    for i in range(len(sub_intervals_endpoints) - 1):
        sa = sub_intervals_endpoints[i]
        sb = sub_intervals_endpoints[i + 1]

        smid = (sa + sb) / 2.0
        val_f = eval_f(smid)
        val_g = eval_g(smid)

        f_is_above = val_f >= val_g

        if f_is_above:
            integrand = f_expr - g_expr
            above_label = "f(y) está a la derecha" if axis == 'y' else "f(x) está arriba"
            above_var_label, below_var_label = ("f(y)", "g(y)") if axis == 'y' else ("f(x)", "g(x)")
        else:
            integrand = g_expr - f_expr
            above_label = "g(y) está a la derecha" if axis == 'y' else "g(x) está arriba"
            above_var_label, below_var_label = ("g(y)", "f(y)") if axis == 'y' else ("g(x)", "f(x)")

        integrand_simplified = sp.simplify(sp.expand(integrand))

        has_exact = False
        exact_area = None
        antideriv_expr = None
        eval_at_b = None
        eval_at_a = None
        eval_at_b_plugin = None
        eval_at_a_plugin = None

        try:
            antideriv_expr = sp.integrate(integrand_simplified, var)

            sa_sym = sp.nsimplify(sp.Rational(sa).limit_denominator(10000), rational=True)
            sb_sym = sp.nsimplify(sp.Rational(sb).limit_denominator(10000), rational=True)

            exact_area = sp.simplify(sp.integrate(integrand_simplified, (var, sa_sym, sb_sym)))

            eval_at_b = sp.simplify(antideriv_expr.subs(var, sb_sym))
            eval_at_a = sp.simplify(antideriv_expr.subs(var, sa_sym))

            eval_at_b_plugin = se.make_eval_step_string(antideriv_expr, var, sb_sym)
            eval_at_a_plugin = se.make_eval_step_string(antideriv_expr, var, sa_sym)

            decimal_area = float(exact_area.evalf())

            if math.isnan(decimal_area) or math.isinf(decimal_area):
                raise ValueError("Resultado no finito")

            has_exact = True
        except Exception:
            diff_func = lambda v, ef=eval_f, eg=eval_g: (ef(v) - eg(v)) if f_is_above else (eg(v) - ef(v))
            decimal_area, _ = quad(diff_func, sa, sb, limit=100)

        if has_exact:
            total_exact_area += exact_area
        total_decimal_area += decimal_area

        sub_intervals_data.append({
            'start': round(sa, 6),
            'end': round(sb, 6),
            'above': above_var_label,
            'below': below_var_label,
            'above_label': above_label,
            'integrand_latex': sp.latex(integrand_simplified),
            'has_exact': has_exact,
            'antiderivative_latex': sp.latex(antideriv_expr) if antideriv_expr is not None else None,
            'eval_at_b_latex': sp.latex(eval_at_b) if eval_at_b is not None else None,
            'eval_at_a_latex': sp.latex(eval_at_a) if eval_at_a is not None else None,
            'eval_at_b_plugin_latex': eval_at_b_plugin,
            'eval_at_a_plugin_latex': eval_at_a_plugin,
            'exact_area_latex': sp.latex(exact_area) if exact_area is not None else None,
            'exact_area_decimal': round(decimal_area, 8),
        })

    scipy_area, _ = quad(lambda v: abs(eval_f(v) - eval_g(v)), a_val, b_val, limit=100)

    total_exact_simplified = sp.simplify(total_exact_area) if total_exact_area != 0 else total_exact_area
    total_exact_latex = sp.latex(total_exact_simplified)
    total_exact_decimal = float(total_exact_simplified.evalf()) if total_exact_simplified != 0 else total_decimal_area

    is_fraction = total_exact_simplified != sp.Float(total_exact_decimal)

    f_latex = sp.latex(f_simplified)
    g_latex = sp.latex(g_simplified)

    diff_var_latex = f"\\mathrm{{d}}{var.name}"
    general_latex_setup = (
        r"\text{Área} = \int_{" + format_latex_num(a_val) + r"}^{" + format_latex_num(b_val) + r"} "
        r"\left| \left(" + f_latex + r"\right) - \left(" + g_latex + r"\right) \right| " + diff_var_latex
    )

    if len(sub_intervals_data) > 1:
        sum_latex_parts = []
        for interval in sub_intervals_data:
            sum_latex_parts.append(
                r"\int_{" + format_latex_num(interval['start']) + r"}^{" + format_latex_num(interval['end']) + r"} "
                r"\left(" + interval['integrand_latex'] + r"\right) " + diff_var_latex
            )
        general_latex_setup += " = " + " + ".join(sum_latex_parts)

    padding = max(1.0, (b_val - a_val) * 0.3)
    plot_start = a_val - padding
    plot_end = b_val + padding

    grid_plot = np.linspace(plot_start, plot_end, 600)

    if axis == 'y':
        y_plot, x_f_plot, x_g_plot = [], [], []
        for val in grid_plot:
            try:
                x_f_plot.append(eval_f(val))
                x_g_plot.append(eval_g(val))
                y_plot.append(float(val))
            except Exception:
                pass

        intersection_points = []
        for iy in detected_intersections:
            if plot_start <= iy <= plot_end:
                try:
                    intersection_points.append({'x': round(eval_f(iy), 6), 'y': round(iy, 6)})
                except Exception:
                    pass

        plot_response = {
            'y': y_plot,
            'x_f': x_f_plot,
            'x_g': x_g_plot,
            'intersections': intersection_points,
            'a_limit': a_val,
            'b_limit': b_val
        }
    else:
        x_plot, y_f_plot, y_g_plot = [], [], []
        for val in grid_plot:
            try:
                y_f_plot.append(eval_f(val))
                y_g_plot.append(eval_g(val))
                x_plot.append(float(val))
            except Exception:
                pass

        intersection_points = []
        for ix in detected_intersections:
            if plot_start <= ix <= plot_end:
                try:
                    intersection_points.append({'x': round(ix, 6), 'y': round(eval_f(ix), 6)})
                except Exception:
                    pass

        plot_response = {
            'x': x_plot,
            'y_f': y_f_plot,
            'y_g': y_g_plot,
            'intersections': intersection_points,
            'a_limit': a_val,
            'b_limit': b_val
        }

    return {
        'success': True,
        'integration_axis': axis,
        'f_latex': f_latex,
        'g_latex': g_latex,
        'general_latex': general_latex_setup,
        'a': round(a_val, 6),
        'b': round(b_val, 6),
        'auto_detected': auto_detected,
        'exact_area_latex': total_exact_latex,
        'exact_area_decimal': round(total_exact_decimal, 8),
        'is_fraction': is_fraction,
        'scipy_area': round(scipy_area, 8),
        'sub_intervals': sub_intervals_data,
        'plot_data': plot_response
    }
