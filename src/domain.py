import re
from collections import Counter


def prepare(context, config):
    report = context['input']['report'].replace('\r\n', '\n').strip()
    if not report:
        raise ValueError('Empty incident report')
    context['input']['report'] = report
    context['route'] = 'structured' if re.search(config['structured_pattern'], report) else 'handoff'
    return context


def finalize(context, config):
    findings = context['stages']['group']['findings']
    report = context['input']['report']
    accepted = [row for row in findings if row['evidence'] in report]
    result = {'route': context['route'], 'findings': accepted, 'unsupported_count': len(findings) - len(accepted)}
    if context['reference'] is not None:
        keys = config['comparison_fields']
        def counts(items):
            return Counter(tuple(item[key] for key in keys) for item in items)
        expected, actual = counts(context['reference']['findings']), counts(accepted)
        n = sum((expected & actual).values())
        precision = n / sum(actual.values()) if actual else float(not expected)
        recall = n / sum(expected.values()) if expected else float(not actual)
        result.update(precision=precision, recall=recall, f1=2*precision*recall/(precision+recall) if precision+recall else 0)
    if 'judge' in context['stages']:
        result['judge'] = context['stages']['judge']
        result['judge_score'] = result['judge']['score']
    context['result'] = result
    return context


operations = {'prepare': prepare, 'finalize': finalize}
