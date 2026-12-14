"""Bilingual authoring helpers for the lecture-based modules.

Every text is written once as 'uz @@ ru'. A string without the separator is
language neutral (code, formulas, numbers). Every question carries `ok`, an
independent recomputation of its answer; nothing is written when one disagrees.
"""
import hashlib
import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CONTENT = ROOT / 'backend/apps/development/content'
LECTURES = ROOT / 'curriculum_files'


def b(value):
    parts = value.split(' @@ ')
    if len(parts) > 2 or not all(part.strip() for part in parts):
        raise ValueError(f'Bad bilingual text: {value!r}')
    return {'uz': parts[0], 'ru': parts[-1]}


def n(prompt, answer, steps, error, hint, ok=None):
    """Numeric question. `ok` recomputes the number."""
    return {'prompt': b(prompt), 'answer': str(answer), 'options': [], 'steps': [b(s) for s in steps],
            'error': b(error), 'hint': b(hint), 'ok': ok}


def s(prompt, options, steps, error, hint, ok=None):
    """Single choice; the first option is correct. `ok` returns True, or the expected option text."""
    return {'prompt': b(prompt), 'options': [(b(t), b(f)) for t, f in options],
            'steps': [b(x) for x in steps], 'error': b(error), 'hint': b(hint), 'ok': ok}


def lesson(lecture, key, title, theory, example, steps, answer, questions, needs=()):
    assert len(questions) == 4, key
    return {'lecture': lecture, 'key': key, 'title': b(title), 'theory': [b(p) for p in theory],
            'example': b(example), 'steps': [b(x) for x in steps], 'answer': b(answer),
            'questions': questions, 'needs': list(needs)}


def module(key, subject, cluster, order, title, indicators, lessons, notation=()):
    assert len(lessons) == 5, key
    return {'key': key, 'subject': subject, 'cluster': cluster, 'order': order, 'title': b(title),
            'indicators': indicators, 'lessons': lessons, 'notation': [b(p) for p in notation]}


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def verify(key, question, tolerance=1e-5):
    """Return True when the answer was recomputed, False when it is reviewed by hand only."""
    ok = question['ok']
    if ok is None:
        return False
    result = ok()
    if question['options']:
        expected = question['options'][0][0]['uz']
        good = result is True or result == expected
    else:
        value = float(Fraction(question['answer']))
        good = abs(float(result) - value) <= tolerance * max(1.0, abs(value))
    if not good:
        raise AssertionError(f'{key}: authored answer disagrees with recomputation: {result!r}')
    return True


def compile_module(m, sources):
    """Build the Uzbek source manifest and its Russian overlay."""
    cluster = m['cluster']
    meta = {'key': m['key'], 'version': 1, 'order': m['order'], 'title_uz': m['title']['uz'],
            'title_ru': m['title']['ru'], 'content_language': 'uz', 'indicator_keys': m['indicators'],
            'status': 'draft', 'review_status': 'internally_checked',
            'diagnostic_coverage_note_uz': 'Diagnostika savollari bilan xarita hali tasdiqlanmagan. Boshlang‘ich tekshiruv mavzu bo‘yicha dastlabki dalil beradi.'}
    data = {'schema_version': cluster, 'sources': sources, 'module': meta,
            'skills': [], 'lessons': [], 'exercises': [], 'diagnostic_links': [],
            'blueprint': {'precheck_order': [], 'practice_order': [], 'postcheck_order': [],
                          'matched_pairs': [], 'unseen_postcheck_sets': 1,
                          'comparison_note_uz': 'Ko‘nikma va tahririy qiyinlik bo‘yicha juftlangan; statistik tenglashtirish va umumiy qobiliyat o‘sishi da’vosi yo‘q.',
                          'exhaustion_note_uz': 'Bitta mustaqil yakuniy tekshiruv to‘plami bor. Yangi bank bo‘lmasa qayta o‘sish o‘lchovi olinmaydi.'}}
    ru = {'module_key': m['key'], 'version': 1, 'language': 'ru', 'title': m['title']['ru'],
          'skills': {}, 'lessons': {}, 'exercises': {}}
    if cluster == 2:
        meta.update(cluster=2, topic_number=f"2.{m['order']}")
        data['notation_uz'] = [p['uz'] for p in m['notation']]
        ru['notation'] = [p['ru'] for p in m['notation']]
        ru['projects'] = {}

    checked = 0
    for index, item in enumerate(m['lessons']):
        key, source = item['key'], f"lecture-{item['lecture']:02d}"
        data['skills'].append({'key': key, 'title_uz': item['title']['uz'],
                               'indicator_keys': m['indicators'], 'prerequisite_keys': item['needs']})
        ru['skills'][key] = item['title']['ru']
        lk = f'{key}-lesson'
        data['lessons'].append({'key': lk, 'skill_key': key, 'title_uz': item['title']['uz'],
                                'theory_uz': [t['uz'] for t in item['theory']],
                                'worked_example': {'prompt_uz': item['example']['uz'],
                                                   'solution_steps_uz': [x['uz'] for x in item['steps']],
                                                   'answer_uz': item['answer']['uz']}})
        ru['lessons'][lk] = {'title': item['title']['ru'], 'theory': [t['ru'] for t in item['theory']],
                             'worked_example': {'prompt': item['example']['ru'],
                                                'solution_steps': [x['ru'] for x in item['steps']],
                                                'answer': item['answer']['ru']}}
        pair = {}
        for j, q in enumerate(item['questions']):
            purpose = ['practice', 'practice', 'precheck', 'postcheck'][j]
            qk = f'{key}-{purpose}' + (f'-{j + 1}' if j < 2 else '')
            pair[purpose] = qk
            checked += verify(qk, q)
            if j == 3 and not q['options'] and q['answer'] == item['questions'][2]['answer']:
                raise AssertionError(f'{qk}: precheck and postcheck share one answer')
            options, roptions = [], {}
            if q['options']:
                choices = list(enumerate(q['options']))
                offset = (index + j) % len(choices)
                for k, (original, (label, feedback)) in enumerate(choices[offset:] + choices[:offset]):
                    oid = chr(97 + k)
                    options.append({'id': oid, 'text_uz': label['uz'], 'feedback_uz': feedback['uz']})
                    roptions[oid] = {'text': label['ru'], 'feedback': feedback['ru']}
                    if original == 0:
                        answer = {'option_id': oid}
                assert len({o['text_uz'] for o in options}) == len(options), qk
            else:
                answer = {'value': q['answer']}
            data['exercises'].append({'key': qk, 'skill_key': key, 'purpose': purpose,
                                      'format': 'single' if options else 'numeric',
                                      'difficulty': 'easy' if j == 0 else 'medium',
                                      'prompt_uz': q['prompt']['uz'], 'options': options, 'answer_key': answer,
                                      'solution_steps_uz': [x['uz'] for x in q['steps']],
                                      'common_error_uz': q['error']['uz'],
                                      'hint_uz': q['hint']['uz'] if purpose == 'practice' else None,
                                      'source': {'id': source, 'origin': 'authored', 'locator': f'{source}/{key}'}})
            ru['exercises'][qk] = {'prompt': q['prompt']['ru'], 'options': roptions,
                                   'solution_steps': [x['ru'] for x in q['steps']],
                                   'common_error': q['error']['ru'],
                                   'hint': q['hint']['ru'] if purpose == 'practice' else None}
            data['blueprint'][purpose + '_order'].append(qk)
        data['blueprint']['matched_pairs'].append({'skill_key': key, 'difficulty': 'medium',
                                                  'precheck_key': pair['precheck'], 'postcheck_key': pair['postcheck']})
    # Two practice passes so that the readiness window covers every skill.
    data['blueprint']['practice_order'] = [f"{x['key']}-practice-{j}" for j in (1, 2) for x in m['lessons']]
    ru['source_hash'] = digest(data)
    return data, ru, checked


def lecture_sources(m):
    sources = []
    for item in m['lessons']:
        name = f"{m['subject']}-1-{item['lecture']:02d}.pdf"
        sources.append({'id': f"lecture-{item['lecture']:02d}", 'filename': name,
                        'sha256': hashlib.sha256((LECTURES / name).read_bytes()).hexdigest()})
    return sources


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
