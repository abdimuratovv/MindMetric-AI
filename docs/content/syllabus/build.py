"""Regenerate the lecture-based modules: python docs/content/syllabus/build.py [module ...]

Needs the lecture PDFs in curriculum_files/ (not in git). Writes the source
manifests and Russian overlays, then validates both with the platform's rules.
"""
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / 'backend')]

from apps.development.translations import validate_translation  # noqa: E402
from apps.development.validation import validate_content  # noqa: E402
from authoring import CONTENT, compile_module, lecture_sources, write_json  # noqa: E402

MODULES = ['prog1', 'prog2', 'prog3', 'calc1', 'calc2', 'calc3', 'calc4']


def main(names):
    for name in names or [x for x in MODULES if (HERE / f'{x}.py').exists()]:
        m = importlib.import_module(name).build()
        data, ru, checked = compile_module(m, lecture_sources(m))
        validate_content(data)
        validate_translation(data, ru)
        write_json(CONTENT / f"cluster{m['cluster']}" / f"{m['key']}.v1.json", data)
        write_json(CONTENT / 'translations' / f"{m['key']}.v1.ru.json", ru)
        print(f"{name}: {m['key']} - {len(data['exercises'])} questions, {checked} recomputed")


if __name__ == '__main__':
    main(sys.argv[1:])
