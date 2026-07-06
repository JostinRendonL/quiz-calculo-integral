"""
Módulo de explicación paso a paso de ejercicios de cálculo.
Genera explicaciones estructuradas en LaTeX para derivadas, integrales y fracciones parciales.
"""

import sympy as sp

def format_latex_num(val):
    """Formatea números decimales para LaTeX sin ceros redundantes."""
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

def get_term_sign_and_abs(t):
    """Extrae el signo y el valor absoluto simbólico de un término para dar formato natural."""
    coeff, rest = t.as_coeff_Mul()
    if coeff < 0:
        return "-", -t
    else:
        return "+", t

def sort_terms(terms, var):
    """Ordena los términos de un polinomio por su grado en orden descendente."""
    def get_degree(term):
        if not term.has(var):
            return -1
        try:
            return int(sp.degree(term, var))
        except Exception:
            return 0
    return sorted(terms, key=get_degree, reverse=True)

def format_reconstructed_sum(terms):
    """Reconstruye una suma de términos en LaTeX respetando los signos correctos."""
    sum_parts = []
    for idx, t in enumerate(terms):
        sign, abs_t = get_term_sign_and_abs(t)
        abs_latex = sp.latex(abs_t)
        if idx == 0:
            if sign == "-":
                sum_parts.append(f"- {abs_latex}")
            else:
                sum_parts.append(abs_latex)
        else:
            sum_parts.append(f"{sign} {abs_latex}")
    return " ".join(sum_parts)

def make_eval_step_string(expr, var, val):
    """Crea una cadena LaTeX que ilustra la sustitución de una variable por un valor, sin evaluar."""
    val_str = format_latex_num(val)
    # Colocar entre paréntesis siempre para evitar ambigüedades
    display_val = f"({val_str})"
    dummy = sp.Symbol(display_val)
    substituted_expr = expr.subs(var, dummy)
    return sp.latex(substituted_expr)

def explain_derivative_steps(expr, var):
    """Genera pasos detallados para la derivada de una función."""
    steps = []
    expr_simplified = sp.simplify(expr)
    
    steps.append({
        'title': 'Planteamiento de la Derivada',
        'content': f"Se desea calcular la derivada de la función con respecto a la variable ${var.name}$:<br>"
                   f"$$\\frac{{\\mathrm{{d}}}}{{\\mathrm{{d}}{var.name}}}\\left[ {sp.latex(expr_simplified)} \\right]$$"
    })

    if isinstance(expr_simplified, sp.Add):
        terms = sort_terms(expr_simplified.args, var)
        reconstructed_latex = format_reconstructed_sum(terms)

        # Planteamiento del paso a paso de la regla de la suma
        deriv_parts = []
        for idx, t in enumerate(terms):
            sign, abs_t = get_term_sign_and_abs(t)
            abs_latex = sp.latex(abs_t)
            if idx == 0:
                if sign == "-":
                    deriv_parts.append(f"- \\frac{{\\mathrm{{d}}}}{{\\mathrm{{d}}{var.name}}}\\left[ {abs_latex} \\right]")
                else:
                    deriv_parts.append(f"\\frac{{\\mathrm{{d}}}}{{\\mathrm{{d}}{var.name}}}\\left[ {abs_latex} \\right]")
            else:
                deriv_parts.append(f"{sign} \\frac{{\\mathrm{{d}}}}{{\\mathrm{{d}}{var.name}}}\\left[ {abs_latex} \\right]")
        deriv_sum_latex = " ".join(deriv_parts)

        steps.append({
            'title': 'Regla de la Suma y Diferencia',
            'content': f"La derivada de una suma o resta de funciones es la suma o resta de sus derivadas individuales:<br>"
                       f"$$\\frac{{\\mathrm{{d}}}}{{\\mathrm{{d}}{var.name}}}\\left[ {reconstructed_latex} \\right] = {deriv_sum_latex}$$"
        })
        
        term_explanations = []
        for term in terms:
            d_term = sp.diff(term, var)
            sign, abs_term = get_term_sign_and_abs(term)
            abs_d_term = sp.diff(abs_term, var)

            if not term.has(var):
                explanation = f"&bull; <strong>Constante</strong>: La derivada del término constante ${sp.latex(term)}$ es igual a $0$."
            elif term == var or term == -var:
                explanation = f"&bull; <strong>Variable lineal</strong>: La derivada de la variable lineal ${sp.latex(term)}$ con respecto a ${var.name}$ es ${sp.latex(d_term)}$."
            else:
                # Regla de la potencia o general
                coeff, power_part = abs_term.as_coeff_Mul()
                if isinstance(power_part, sp.Pow) and power_part.base == var:
                    base = power_part.base
                    exp = power_part.exp
                    explanation = f"&bull; <strong>Regla de la potencia</strong> para ${sp.latex(term)}$:<br>" \
                                  f"Multiplicamos por el exponente original (${sp.latex(exp)}$) y restamos 1 a su potencia (quedando ${sp.latex(exp-1)}$):<br>" \
                                  f"$$\\frac{{\\mathrm{{d}}}}{{\\mathrm{{d}}{var.name}}}\\left[ {sp.latex(term)} \\right] = {sign if sign == '-' else ''} {sp.latex(coeff)} \\cdot {sp.latex(exp)} {var.name}^{{{sp.latex(exp-1)}}} = {sp.latex(d_term)}$$"
                else:
                    explanation = f"&bull; <strong>Aplicación de reglas</strong> para ${sp.latex(term)}$:<br>" \
                                  f"$$\\frac{{\\mathrm{{d}}}}{{\\mathrm{{d}}{var.name}}}\\left[ {sp.latex(term)} \\right] = {sp.latex(d_term)}$$"
            term_explanations.append(explanation)
            
        steps.append({
            'title': 'Derivando cada término por separado',
            'content': "<br><br>".join(term_explanations)
        })
        
        final_deriv = sp.diff(expr_simplified, var)
        steps.append({
            'title': 'Resultado Final de la Derivada',
            'content': f"Reuniendo todas las derivadas de los términos y simplificando la expresión:<br>"
                       f"$$\\boxed{{\\frac{{\\mathrm{{d}}}}{{\\mathrm{{d}}{var.name}}}\\left( {sp.latex(expr_simplified)} \\right) = {sp.latex(sp.simplify(final_deriv))} }}$$"
        })
    else:
        # Término único
        d_expr = sp.diff(expr_simplified, var)
        explanation = ""
        if not expr_simplified.has(var):
            explanation = f"La función es una constante, por lo que su derivada con respecto a ${var.name}$ es $0$."
        elif expr_simplified == var:
            explanation = f"La derivada de la variable lineal independiente ${var.name}$ con respecto a sí misma es $1$."
        else:
            coeff, power_part = expr_simplified.as_coeff_Mul()
            if isinstance(power_part, sp.Pow) and power_part.base == var:
                base = power_part.base
                exp = power_part.exp
                explanation = f"Aplicamos la regla de la potencia: multiplicamos el coeficiente por el exponente ${sp.latex(exp)}$ y restamos 1 al exponente:<br>" \
                              f"$$\\frac{{\\mathrm{{d}}}}{{\\mathrm{{d}}{var.name}}}\\left[ {sp.latex(expr_simplified)} \\right] = {sp.latex(coeff)} \\cdot {sp.latex(exp)} {var.name}^{{{sp.latex(exp-1)}}} = {sp.latex(sp.simplify(d_expr))}$$"
            else:
                explanation = f"Aplicando las reglas estándar de derivación para esta función:<br>" \
                              f"$$\\frac{{\\mathrm{{d}}}}{{\\mathrm{{d}}{var.name}}}\\left[ {sp.latex(expr_simplified)} \\right] = {sp.latex(sp.simplify(d_expr))}$$"
                              
        steps.append({
            'title': 'Resultado de la Derivada',
            'content': explanation
        })
        
    return steps

def explain_integral_indef_steps(expr, var):
    """Genera pasos detallados para la integral indefinida (antiderivada)."""
    steps = []
    expr_simplified = sp.simplify(expr)
    
    steps.append({
        'title': 'Planteamiento de la Integral Indefinida',
        'content': f"Se desea encontrar la familia de antiderivadas (integral indefinida) de la función:<br>"
                   f"$$\\int \\left( {sp.latex(expr_simplified)} \\right) \\mathrm{{d}}{var.name}$$"
    })
    
    if isinstance(expr_simplified, sp.Add):
        terms = sort_terms(expr_simplified.args, var)
        reconstructed_latex = format_reconstructed_sum(terms)
        
        # Plantear la separación de integrales
        int_parts = []
        for idx, t in enumerate(terms):
            sign, abs_t = get_term_sign_and_abs(t)
            abs_latex = sp.latex(abs_t)
            if idx == 0:
                if sign == "-":
                    int_parts.append(f"- \\int {abs_latex} \\, \\mathrm{{d}}{var.name}")
                else:
                    int_parts.append(f"\\int {abs_latex} \\, \\mathrm{{d}}{var.name}")
            else:
                int_parts.append(f"{sign} \\int {abs_latex} \\, \\mathrm{{d}}{var.name}")
        int_sum_latex = " ".join(int_parts)

        steps.append({
            'title': 'Regla de la Suma de Integrales',
            'content': f"Podemos integrar cada término de la expresión por separado:<br>"
                       f"$$\\int \\left( {reconstructed_latex} \\right) \\mathrm{{d}}{var.name} = {int_sum_latex}$$"
        })
        
        term_explanations = []
        for term in terms:
            int_term = sp.integrate(term, var)
            sign, abs_term = get_term_sign_and_abs(term)
            abs_int_term = sp.integrate(abs_term, var)

            if not term.has(var):
                explanation = f"&bull; <strong>Constante</strong> $\\int {sp.latex(term)} \\, \\mathrm{{d}}{var.name}$:<br>" \
                              f"La integral de una constante $c$ es simplemente $c \\cdot {var.name}$:<br>" \
                              f"$$\\int {sp.latex(term)} \\, \\mathrm{{d}}{var.name} = {sp.latex(int_term)}$$"
            elif term == var or term == -var:
                explanation = f"&bull; <strong>Término lineal</strong> $\\int {sp.latex(term)} \\, \\mathrm{{d}}{var.name}$:<br>" \
                              f"Aplicamos la regla de la potencia para exponente $1$ (sumamos 1 al exponente y dividimos por 2):<br>" \
                              f"$$\\int {sp.latex(term)} \\, \\mathrm{{d}}{var.name} = {sign if sign == '-' else ''} \\frac{{{var.name}^2}}{{2}} = {sp.latex(int_term)}$$"
            else:
                coeff, power_part = abs_term.as_coeff_Mul()
                if isinstance(power_part, sp.Pow) and power_part.base == var:
                    base = power_part.base
                    exp = power_part.exp
                    if exp == -1:
                        explanation = f"&bull; <strong>Regla del logaritmo</strong> para $\\int {sp.latex(term)} \\, \\mathrm{{d}}{var.name}$:<br>" \
                                      f"La integral de la función recíproca $1/{var.name}$ es $\\ln|{var.name}|$:<br>" \
                                      f"$$\\int {sp.latex(term)} \\, \\mathrm{{d}}{var.name} = {sign if sign == '-' else ''} {sp.latex(coeff)} \\ln|{var.name}| = {sp.latex(int_term)}$$"
                    else:
                        explanation = f"&bull; <strong>Regla de la potencia</strong> para $\\int {sp.latex(term)} \\, \\mathrm{{d}}{var.name}$:<br>" \
                                      f"Sumamos 1 al exponente original (quedando ${sp.latex(exp+1)}$) y dividimos el término por este nuevo exponente:<br>" \
                                      f"$$\\int {sp.latex(term)} \\, \\mathrm{{d}}{var.name} = {sign if sign == '-' else ''} {sp.latex(coeff)} \\cdot \\frac{{{var.name}^{{{sp.latex(exp+1)}}}}}{{{sp.latex(exp+1)}}} = {sp.latex(int_term)}$$"
                else:
                    explanation = f"&bull; <strong>Integrando término</strong>: Aplicando las reglas de integración para ${sp.latex(term)}$, obtenemos: ${sp.latex(int_term)}$."
            term_explanations.append(explanation)
            
        steps.append({
            'title': 'Integrando término a término',
            'content': "<br><br>".join(term_explanations)
        })
        
        final_int = sp.integrate(expr_simplified, var)
        steps.append({
            'title': 'Antiderivada y Constante de Integración',
            'content': f"Agrupando los resultados de cada término y añadiendo la constante arbitraria de integración $+ C$:<br>"
                       f"$$\\boxed{{\\int \\left( {sp.latex(expr_simplified)} \\right) \\mathrm{{d}}{var.name} = {sp.latex(final_int)} + C}}$$"
        })
    else:
        # Término único
        int_expr = sp.integrate(expr_simplified, var)
        explanation = ""
        if not expr_simplified.has(var):
            explanation = f"La integral de una constante $c$ es $c \\cdot {var.name}$:<br>" \
                          f"$$\\int {sp.latex(expr_simplified)} \\, \\mathrm{{d}}{var.name} = {sp.latex(int_expr)} + C$$"
        else:
            coeff, power_part = expr_simplified.as_coeff_Mul()
            if isinstance(power_part, sp.Pow) and power_part.base == var:
                base = power_part.base
                exp = power_part.exp
                if exp == -1:
                    explanation = f"Aplicamos la regla del logaritmo para la integral de $1/{var.name}$:<br>" \
                                  f"$$\\int {sp.latex(expr_simplified)} \\, \\mathrm{{d}}{var.name} = {sp.latex(coeff)} \\ln|{var.name}| + C = {sp.latex(int_expr)} + C$$"
                else:
                    explanation = f"Aplicamos la regla de la potencia (sumar 1 al exponente y dividir por el resultado):<br>" \
                                  f"$$\\int {sp.latex(expr_simplified)} \\, \\mathrm{{d}}{var.name} = {sp.latex(coeff)} \\cdot \\frac{{{var.name}^{{{sp.latex(exp+1)}}}}}{{{sp.latex(exp+1)}}} + C = {sp.latex(int_expr)} + C$$"
            else:
                explanation = f"Aplicando las reglas estándar de integración:<br>" \
                              f"$$\\int {sp.latex(expr_simplified)} \\, \\mathrm{{d}}{var.name} = {sp.latex(int_expr)} + C$$"
                              
        steps.append({
            'title': 'Resultado y Constante de Integración',
            'content': explanation
        })
        
    return steps

def explain_integral_def_steps(expr, var, a, b):
    """Genera pasos pedagógicos sumamente detallados para la integral definida (regla de Barrow)."""
    steps = []
    expr_simplified = sp.simplify(expr)
    
    # Paso 1: Planteamiento de la integral definida
    steps.append({
        'title': 'Planteamiento de la Integral Definida',
        'content': f"Se desea evaluar la integral definida de la función en el intervalo $[{format_latex_num(a)},\\, {format_latex_num(b)}]$:<br>"
                   f"$$\\int_{{{format_latex_num(a)}}}^{{{format_latex_num(b)}}} \\left( {sp.latex(expr_simplified)} \\right) \\mathrm{{d}}{var.name}$$"
    })
    
    # Paso 2: Obtener antiderivada
    antideriv = sp.integrate(expr_simplified, var)
    antideriv_simplified = sp.simplify(antideriv)
    
    # Agregar los pasos de cómo se obtiene esa antiderivada
    antideriv_explanation = explain_integral_indef_steps(expr_simplified, var)
    # Extraemos el paso de integración término a término si existe para enriquecer el flujo
    detailed_antideriv_steps = ""
    for step in antideriv_explanation:
        if "término a término" in step['title'].lower() or "resultado" in step['title'].lower():
            detailed_antideriv_steps += f"<strong>{step['title']}:</strong><br>{step['content']}<br><br>"
            
    steps.append({
        'title': 'Cálculo de la Antiderivada General',
        'content': f"Encontramos la función antiderivada $F({var.name})$:<br>"
                   f"$$F({var.name}) = {sp.latex(antideriv_simplified)}$$<br>"
                   f"<details><summary style='color: var(--cyan); cursor: pointer;'>Ver desarrollo de la antiderivada</summary>"
                   f"<div style='margin-top: 10px; padding: 10px; background: rgba(255,255,255,0.02); border-left: 3px solid var(--cyan); border-radius: 4px;'>"
                   f"{detailed_antideriv_steps}"
                   f"</div></details>"
    })

    # Paso 3: Evaluar límites con números en la fórmula
    sa_sym = sp.nsimplify(sp.Rational(a).limit_denominator(10000), rational=True)
    sb_sym = sp.nsimplify(sp.Rational(b).limit_denominator(10000), rational=True)
    
    eval_b = sp.simplify(antideriv_simplified.subs(var, sb_sym))
    eval_a = sp.simplify(antideriv_simplified.subs(var, sa_sym))
    
    # Generar cadena de reemplazo numérico (ej. 2^3 / 3...)
    plugin_b_latex = make_eval_step_string(antideriv_simplified, var, sb_sym)
    plugin_a_latex = make_eval_step_string(antideriv_simplified, var, sa_sym)
    
    steps.append({
        'title': 'Evaluación en el Límite Superior',
        'content': f"Evaluamos la antiderivada $F({var.name})$ en el límite superior ${var.name} = {format_latex_num(b)}$:<br>"
                   f"$$F({format_latex_num(b)}) = {plugin_b_latex}$$"
                   f"$$F({format_latex_num(b)}) = {sp.latex(eval_b)} \\approx {format_latex_num(float(eval_b.evalf()))}$$"
    })

    steps.append({
        'title': 'Evaluación en el Límite Inferior',
        'content': f"Evaluamos la antiderivada $F({var.name})$ en el límite inferior ${var.name} = {format_latex_num(a)}$:<br>"
                   f"$$F({format_latex_num(a)}) = {plugin_a_latex}$$"
                   f"$$F({format_latex_num(a)}) = {sp.latex(eval_a)} \\approx {format_latex_num(float(eval_a.evalf()))}$$"
    })
    
    # Paso 4: Teorema fundamental (Barrow)
    result_expr = sp.simplify(eval_b - eval_a)
    result_latex = sp.latex(result_expr)
    result_decimal = float(result_expr.evalf())
    
    steps.append({
        'title': 'Aplicación de la Regla de Barrow',
        'content': f"Restamos la evaluación del límite inferior a la del límite superior ($F(b) - F(a)$):<br>"
                   f"$$\\int_{{{format_latex_num(a)}}}^{{{format_latex_num(b)}}} \\left( {sp.latex(expr_simplified)} \\right) \\mathrm{{d}}{var.name} = F({format_latex_num(b)}) - F({format_latex_num(a)})$$"
                   f"$$= \\left( {sp.latex(eval_b)} \\right) - \\left( {sp.latex(eval_a)} \\right)$$"
                   f"$$= {result_latex} \\approx {format_latex_num(result_decimal)}$$"
    })

    steps.append({
        'title': 'Resultado Final',
        'content': f"Por lo tanto, el valor exacto de la integral definida es:<br>"
                   f"$$\\boxed{{\\int_{{{format_latex_num(a)}}}^{{{format_latex_num(b)}}} \\left( {sp.latex(expr_simplified)} \\right) \\mathrm{{d}}{var.name} = {result_latex} \\approx {format_latex_num(result_decimal)} }}$$"
    })
    
    return steps

def explain_partial_fractions_steps(expr, var):
    """Genera pasos pedagógicos para la descomposición en fracciones parciales."""
    steps = []
    expr_simplified = sp.simplify(expr)
    
    steps.append({
        'title': 'Planteamiento de Fracciones Parciales',
        'content': f"Se desea descomponer la función racional en fracciones parciales simples:<br>"
                   f"$$\\frac{{P({var.name})}}{{Q({var.name})}} = {sp.latex(expr_simplified)}$$"
    })
    
    num, den = sp.fraction(expr_simplified)
    den_factored = sp.factor(den)
    
    steps.append({
        'title': 'Factorización del Denominador',
        'content': f"Factorizamos completamente el denominador $Q({var.name})$ para identificar la forma de las fracciones parciales:<br>"
                   f"$$Q({var.name}) = {sp.latex(den_factored)}$$"
    })
    
    decomp = sp.apart(expr_simplified)
    decomp_latex = sp.latex(decomp)
    
    factors = den_factored.args if isinstance(den_factored, sp.Mul) else [den_factored]
    linear_factors = [f for f in factors if f.has(var)]
    
    # Caso clásico factorizable lineal simple de 2 factores
    if len(linear_factors) == 2 and all(isinstance(f, (sp.Add, sp.Symbol)) for f in linear_factors):
        f1, f2 = linear_factors[0], linear_factors[1]
        
        steps.append({
            'title': 'Propuesta de Fracciones Parciales',
            'content': f"Planteamos la descomposición correspondiente a factores lineales distintos, asignando coeficientes constantes $A$ y $B$:<br>"
                       f"$$\\frac{{{sp.latex(num)}}}{{{sp.latex(den_factored)}}} = \\frac{{A}}{{{sp.latex(f1)}}} + \\frac{{B}}{{{sp.latex(f2)}}}$$"
        })
        
        roots = []
        for f in [f1, f2]:
            try:
                r = sp.solve(f, var)[0]
                roots.append(r)
            except Exception:
                roots.append(None)
                
        r1, r2 = roots[0], roots[1]
        
        steps.append({
            'title': 'Ecuación Fundamental de Numeradores',
            'content': f"Multiplicamos ambos lados de la ecuación por el denominador común $Q({var.name})$ para obtener la relación lineal de los numeradores:<br>"
                       f"$${sp.latex(num)} = A \\cdot \\left( {sp.latex(f2)} \\right) + B \\cdot \\left( {sp.latex(f1)} \\right)$$"
        })
        
        sol_explanations = []
        if r1 is not None:
            # Reemplazar r1
            val_num = num.subs(var, r1)
            val_f2 = f2.subs(var, r1)
            A_val = val_num / val_f2
            sol_explanations.append(
                f"&bull; <strong>Para hallar $A$</strong>: Evaluamos la ecuación en el valor que anula el factor de $B$ (es decir, en ${var.name} = {sp.latex(r1)}$):<br>"
                f"$${sp.latex(val_num)} = A \\cdot \\left( {sp.latex(val_f2)} \\right) + B \\cdot (0)$$"
                f"$$A \\cdot \\left( {sp.latex(val_f2)} \\right) = {sp.latex(val_num)} \\implies A = {sp.latex(A_val)}$$"
            )
            
        if r2 is not None:
            # Reemplazar r2
            val_num = num.subs(var, r2)
            val_f1 = f1.subs(var, r2)
            B_val = val_num / val_f1
            sol_explanations.append(
                f"&bull; <strong>Para hallar $B$</strong>: Evaluamos la ecuación en el valor que anula el factor de $A$ (es decir, en ${var.name} = {sp.latex(r2)}$):<br>"
                f"$${sp.latex(val_num)} = A \\cdot (0) + B \\cdot \\left( {sp.latex(val_f1)} \\right)$$"
                f"$$B \\cdot \\left( {sp.latex(val_f1)} \\right) = {sp.latex(val_num)} \\implies B = {sp.latex(B_val)}$$"
            )
            
        steps.append({
            'title': 'Determinación de Coeficientes',
            'content': "<br><br>".join(sol_explanations)
        })
        
        steps.append({
            'title': 'Descomposición Final Obtenida',
            'content': f"Sustituyendo los valores hallados para $A$ y $B$ en la ecuación propuesta, obtenemos la descomposición final:<br>"
                       f"$$\\boxed{{ {sp.latex(expr_simplified)} = {decomp_latex} }}$$"
        })
    else:
        steps.append({
            'title': 'Resolución de Coeficientes',
            'content': f"Aplicando la igualación de términos semejantes y resolviendo el sistema lineal de coeficientes indeterminados, obtenemos:<br>"
                       f"$$\\boxed{{ {sp.latex(expr_simplified)} = {decomp_latex} }}$$"
        })
        
    return steps
