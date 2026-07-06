"""
Quiz de Área Bajo/Entre Curvas
Backend Flask que sirve un banco curado de preguntas de opción múltiple
(quiz_bank.json, generado por scripts/build_quiz_bank.py con el motor
de integración simbólica de engine.py).

Proyecto de Cálculo Integral — 2° Semestre Ingeniería en Sistemas
"""

import json
import os
import random

from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

_BANK_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'quiz_bank.json')
with open(_BANK_PATH, encoding='utf-8') as f:
    QUIZ_BANK = json.load(f)

QUESTIONS_BY_ID = {q['id']: q for q in QUIZ_BANK}
GRAPH_LEVELS = ('facil', 'medio', 'dificil')


@app.route('/')
def home():
    """Página principal de la aplicación."""
    return render_template('index.html')


def _public_question(q):
    """Versión de la pregunta segura para enviar al cliente: sin el índice
    de la respuesta correcta ni el desarrollo de la solución, y con las
    opciones mezcladas en un orden distinto cada vez que se sirve."""
    options = list(q['options'])
    random.shuffle(options)

    public = {
        'id': q['id'],
        'level': q['level'],
        'type': q['type'],
        'options': options,
    }
    if q['type'] == 'graph':
        public.update({
            'axis': q['axis'],
            'statement_latex': q['statement_latex'],
            'plot_data': q['plot_data'],
            'f_latex': q['f_latex'],
            'g_latex': q['g_latex'],
            'a': q['a'],
            'b': q['b'],
        })
    else:
        public['question'] = q['question']
    return public


@app.route('/api/quiz/questions')
def quiz_questions():
    """Devuelve N preguntas al azar de un nivel, sin revelar la respuesta correcta."""
    level = (request.args.get('level') or 'mixto').lower().strip()
    try:
        count = int(request.args.get('count', 10))
    except ValueError:
        count = 10
    count = max(1, min(count, 30))

    if level == 'mixto':
        pool = [q for q in QUIZ_BANK if q['level'] in GRAPH_LEVELS]
    elif level in GRAPH_LEVELS or level == 'bonus':
        pool = [q for q in QUIZ_BANK if q['level'] == level]
    else:
        return jsonify({'error': f'Nivel desconocido: {level}'}), 400

    if not pool:
        return jsonify({'error': 'No hay preguntas disponibles para ese nivel.'}), 404

    sample = random.sample(pool, min(count, len(pool)))
    return jsonify({'questions': [_public_question(q) for q in sample]})


@app.route('/api/quiz/check', methods=['POST'])
def quiz_check():
    """Valida la respuesta elegida para una pregunta y devuelve el desarrollo paso a paso."""
    data = request.get_json() or {}
    question_id = data.get('question_id')
    selected_value = data.get('selected_value')

    q = QUESTIONS_BY_ID.get(question_id)
    if q is None:
        return jsonify({'error': 'Pregunta no encontrada.'}), 404

    correct_option = q['options'][q['correct_index']]
    correct_value = correct_option['value']

    if isinstance(correct_value, (int, float)) and isinstance(selected_value, (int, float)):
        is_correct = abs(float(selected_value) - float(correct_value)) < 1e-6
    else:
        is_correct = selected_value == correct_value

    response = {
        'correct': is_correct,
        'correct_value': correct_value,
        'correct_label': correct_option['label'],
    }

    if q['type'] == 'graph':
        response.update({
            'statement_latex': q['statement_latex'],
            'exact_area_latex': q['exact_area_latex'],
            'f_latex': q['f_latex'],
            'g_latex': q['g_latex'],
            'axis': q['axis'],
            'a': q['a'],
            'b': q['b'],
            'sub_intervals': q['sub_intervals'],
        })
    else:
        response['explanation'] = q['explanation']

    return jsonify(response)


if __name__ == '__main__':
    debug_mode = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(host='0.0.0.0', port=5000, debug=debug_mode)
