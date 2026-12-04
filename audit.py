"""Audit CSV survey data against an explicit JSON schema (standard library only)."""
import argparse
import csv
import html
import json
import math
from pathlib import Path


def audit(path, schema):
    rules = schema['fields']
    key = schema.get('unique_key')
    if key and key not in rules:
        raise ValueError('unique_key must be a declared field')
    counts = {name: {'missing': 0, 'invalid': 0} for name in rules}
    issues = []
    seen = set()
    n = 0
    with open(path, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        if not headers or len(set(headers)) != len(headers):
            raise ValueError('Missing or duplicate CSV headers')
        absent = set(rules) - set(headers)
        if absent:
            raise ValueError('Missing columns: ' + ', '.join(sorted(absent)))
        for n, row in enumerate(reader, 1):
            if None in row or any(v is None for v in row.values()):
                issues.append({'record': n, 'field': '*', 'issue': 'malformed_row'})
            for name, rule in rules.items():
                value = (row.get(name) or '').strip()
                if not value:
                    counts[name]['missing'] += 1
                    if rule.get('required'):
                        issues.append({'record': n, 'field': name, 'issue': 'required_missing'})
                    continue
                invalid = False
                if rule.get('type') in ('integer', 'number'):
                    try:
                        number = float(value)
                        invalid = not math.isfinite(number)
                        if rule['type'] == 'integer':
                            invalid |= not number.is_integer()
                        if 'min' in rule:
                            invalid |= number < rule['min']
                        if 'max' in rule:
                            invalid |= number > rule['max']
                    except ValueError:
                        invalid = True
                if 'choices' in rule and value not in rule['choices']:
                    invalid = True
                if invalid:
                    counts[name]['invalid'] += 1
                    issues.append({'record': n, 'field': name, 'issue': 'invalid_value'})
            if key:
                value = (row.get(key) or '').strip()
                if value and value in seen:
                    issues.append({'record': n, 'field': key, 'issue': 'duplicate_key'})
                if value:
                    seen.add(value)
    return {'records': n, 'records_with_issues': len({i['record'] for i in issues}), 'fields': counts, 'issues': issues}


def render(report):
    esc = lambda s: html.escape(str(s))
    rows = ''.join(f'<tr><th>{esc(k)}</th><td>{v["missing"]}</td><td>{v["invalid"]}</td></tr>' for k,v in report['fields'].items())
    details = ''.join(f'<tr><td>{i["record"]}</td><td>{esc(i["field"])}</td><td>{esc(i["issue"])}</td></tr>' for i in report['issues'])
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Survey data quality report</title><style>body{{font:16px system-ui;margin:2rem auto;max-width:900px;padding:0 1rem;color:#183247}}table{{border-collapse:collapse;width:100%}}td,th{{padding:.7rem;border-bottom:1px solid #ccc;text-align:left}}.metric{{background:#eef5f5;padding:1rem;border-radius:8px}}caption{{text-align:left;font-weight:bold;margin:1rem 0}}</style><h1>Survey data quality report</h1><p class="metric">Records: <b>{report['records']}</b> · Records with issues: <b>{report['records_with_issues']}</b></p><p>Missing includes optional blanks; only required blanks are flagged as issues. This report does not establish scientific validity.</p><table><caption>Field summary</caption><thead><tr><th>Field</th><th>Missing</th><th>Invalid</th></tr></thead><tbody>{rows}</tbody></table><table><caption>Issue log (record numbers, not raw values)</caption><thead><tr><th>Record</th><th>Field</th><th>Issue</th></tr></thead><tbody>{details}</tbody></table></html>'''


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv'); p.add_argument('schema'); p.add_argument('--out', default='reports')
    args = p.parse_args()
    report = audit(args.csv, json.loads(Path(args.schema).read_text(encoding='utf-8')))
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    (out/'audit.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    (out/'audit.html').write_text(render(report), encoding='utf-8')
    print(f"Audited {report['records']} records; {report['records_with_issues']} with issues. Reports: {out}")

if __name__ == '__main__':
    main()
