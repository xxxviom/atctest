import re, json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
topics, cur, q = [], None, None
for ln in (root / 'questions.txt').read_text(encoding='utf-8').splitlines():
    if ln.startswith('ТЕМА:'):
        cur = {'name': ln[5:].strip(), 'q': []}; topics.append(cur); q = None; continue
    m = re.match(r'^(\d+)\. (.*)', ln)
    if m:
        q = {'n': int(m.group(1)), 't': m.group(2), 'o': []}; cur['q'].append(q); continue
    m = re.match(r'^\[img\] (.+)$', ln)
    if m and q is not None:
        q['i'] = m.group(1).strip(); continue
    m = re.match(r'^\[([+\-?])\] (.*)', ln)
    if m and q is not None:
        q['o'].append([m.group(2), 1 if m.group(1) == '+' else 0])
out = root / 'app/src/main/assets/data.js'
out.write_text('window.DATA=' + json.dumps(topics, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
print(sum(len(t['q']) for t in topics), 'questions')
