"""
Genera quiz_bank.json a partir del banco curado en quiz_bank.py.

Ejecutar cada vez que se agreguen o cambien ejercicios:
    python scripts/build_quiz_bank.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from quiz_bank import build_bank  # noqa: E402

OUTPUT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'quiz_bank.json')


def main():
    questions = build_bank()

    by_level = {}
    for q in questions:
        by_level[q['level']] = by_level.get(q['level'], 0) + 1

    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)

    print(f"Banco generado con {len(questions)} preguntas -> {OUTPUT_PATH}")
    for level, count in sorted(by_level.items()):
        print(f"  - {level}: {count}")


if __name__ == '__main__':
    main()
