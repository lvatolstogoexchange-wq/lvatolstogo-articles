import json, re, sys, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAD = [r'на сайті', r'на сайте', r'у telegram', r'в telegram', r'найвигідн', r'самый выгодн', r'найкращий курс', r'гаранті', r'гарантия', r'100\s?%\s?безпечн', r'без паспорт', r'без паспорта', r'без комісі[їй] для вс']
def words(h): return len(re.sub(r'<[^>]+>', ' ', h).split())
def check(path):
    errs = []
    a = json.load(open(path, encoding='utf8'))
    for k in ('slug','title','description','tag','icon','lead','body','faq','sources','ru','chk'):
        if k not in a: errs.append('нема поля ' + k)
    if errs: return errs
    for k in ('title','description','tag','lead','body','faq'):
        if k not in a['ru']: errs.append('ru: нема ' + k)
    if errs: return errs
    if not re.fullmatch(r'[a-z0-9-]{3,70}', a['slug']): errs.append('slug')
    if os.path.basename(path)[:-5] != a['slug']: errs.append('ім’я файлу не збігається зі slug')
    if len(a['sources']) < 3: errs.append('менше 3 джерел')
    for s in a['sources']:
        if not str(s.get('url','')).startswith('https://') or not s.get('title'): errs.append('джерело: ' + str(s)[:60])
    for lang, o in (('uk', a), ('ru', a['ru'])):
        if not 250 <= words(o['body']) <= 600: errs.append(lang + ': обсяг ' + str(words(o['body'])))
        if len(o['faq']) < 4: errs.append(lang + ': FAQ < 4')
        if len(o['title']) > 80: errs.append(lang + ': title довгий')
        if not 80 <= len(o['description']) <= 160: errs.append(lang + ': description ' + str(len(o['description'])))
        blob = (o['title'] + ' ' + o['lead'] + ' ' + o['body'] + ' ' + json.dumps(o['faq'], ensure_ascii=False)).lower()
        for p in BAD:
            if re.search(p, blob): errs.append(lang + ': заборонене «' + p + '»')
        if '<script' in blob: errs.append(lang + ': script')
        if not re.search(r'Скоропадськ|Скоропадск', o['body']): errs.append(lang + ': нема адреси пункту в блоці «У нашому пункті»')
    if a['chk'].get('verdict') not in ('ok', 'fixed'): errs.append('chk.verdict')
    return errs
ok = True
idx = json.load(open(os.path.join(ROOT, 'queue', 'index.json'), encoding='utf8'))
files = sorted(glob.glob(os.path.join(ROOT, 'queue', '*.json')))
slugs = [os.path.basename(f)[:-5] for f in files if not f.endswith('index.json')]
for f in files:
    if f.endswith('index.json'): continue
    e = check(f)
    if e: ok = False; print('FAIL', os.path.basename(f), '; '.join(e))
for s in idx:
    if s not in slugs: ok = False; print('FAIL index: нема файлу для', s)
for s in slugs:
    if s not in idx: print('WARN: файл не в index.json:', s)
if len(set(idx)) != len(idx): ok = False; print('FAIL index: дублі')
print('OK' if ok else 'ERRORS')
sys.exit(0 if ok else 1)
