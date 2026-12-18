"""사업계획서 md 점검.

사용: python -X utf8 check_proposal.py <정본.md> [--banned <금칙어파일>] [--submit] [--max-len 60]

오류(E)는 고쳐야 하는 것, 경고(W)는 사람이 판단할 것이다. 오류가 있으면 종료 코드 1.
--submit 은 [확인 필요]·[작성 예정]·[가정] 표시를 오류로 본다.
금칙어는 결과에 낱말을 찍지 않고 줄 번호와 패턴 번호만 찍는다.
"""
import argparse, os, re, sys

MEMO = re.compile(r'^#{1,3} .*내부 메모')
MARK = re.compile(r'\[(확인 필요|작성 예정|가정)[^\]]*\]')
NUM = re.compile(r'^\s*(?:약\s*)?(-?[\d,]+(?:\.\d+)?)\s*(억|천만|백만|만|천)?\s*(?:원)?\s*(?:\([^)]*\))?\s*$')
TOTAL = re.compile(r'^(합\s*계|총\s*합|총\s*계|계)$')
RISKY = ['세계 최초', '국내 최초', '국내 유일', '유일한', '독보적', '완벽', '회피 설계 완료', '선도 기업', '혁신적인', '획기적']
IMG = re.compile(r'!\[[^\]]*\]\(\s*<?([^)>"]+?)>?\s*(?:"[^"]*")?\s*\)')


def read(path):
    return open(path, encoding='utf-8-sig').read().replace('\r\n', '\n')


def split_memo(text):
    """(본문 줄, 메모가 시작하는 줄 번호 또는 None)"""
    lines = text.split('\n')
    for i, l in enumerate(lines):
        if MEMO.match(l):
            return lines[:i], i + 1
    return lines, None


def load_banned(path):
    return [l.strip() for l in read(path).split('\n') if l.strip() and not l.startswith('#')] if path else []


def cells(line):
    return [re.sub(r'\*\*|`', '', c).strip() for c in re.split(r'(?<!\\)\|', line.strip().strip('|'))]


def value(c):
    """(값, 단위, 소수 자릿수). 빈칸과 — 는 0, 숫자가 아니면 None"""
    c = MARK.sub('', c).strip()
    if c in ('', '—', '-', '–'):
        return 0.0, None, 0
    m = NUM.match(c)
    if not m:
        return None
    s = m[1].replace(',', '')
    if s in ('', '-'):
        return None
    return float(s), m[2] or '', len(s.split('.')[1]) if '.' in s else 0


def tables(lines):
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith('|') and re.match(r'^\s*\|[\s:|-]+\|\s*$', lines[i + 1]):
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith('|'):
                j += 1
            yield i, cells(lines[i]), [(k, cells(lines[k])) for k in range(i + 2, j)]
            i = j
        else:
            i += 1


def near(total, parts):
    """표시 자릿수의 반올림 차이는 허용한다"""
    t, _, d = total
    used = [p for p in parts if p[1] is not None]
    tol = 0.5 * 10 ** -d + sum(0.5 * 10 ** -p[2] for p in used if p[2]) + 1e-6 if d or any(p[2] for p in used) else 1e-6
    return abs(t - sum(p[0] for p in used)) <= tol


def check_tables(lines, err, warn):
    n = 0
    for start, head, rows in tables(lines):
        for k, r in rows:
            if len(r) != len(head):
                err(k, f'표의 칸 수가 머리글과 다름 ({len(head)} / {len(r)})')
        # 세로 합계
        for at, (k, r) in enumerate(rows):
            if not (r and TOTAL.match(r[0])) or at == 0:
                continue
            for c in range(1, min(len(head), len(r))):
                t = value(r[c])
                if t is None or t[1] is None:
                    continue
                col = [value(x[c]) if c < len(x) else None for _, x in rows[:at]]
                if any(v is None for v in col) or {v[1] for v in col if v[1] is not None} - {t[1]}:
                    continue
                n += 1
                if not near(t, col):
                    err(k, f"'{head[c]}' 세로 합계가 안 맞음: 적힌 값 {t[0]:g}, 더한 값 {sum(v[0] for v in col):g}")
        # 가로 합계
        for c, h in enumerate(head):
            if not re.match(r'^(합계|총사업비|총매출)$', h) or c < 2:
                continue
            for k, r in rows:
                if c >= len(r):
                    continue
                t = value(r[c])
                if t is None or t[1] is None:
                    continue
                parts = [value(x) for x in r[:c]]
                parts = [p for p, hh in zip(parts, head) if p and p[1] == t[1] and not re.search(r'연도|번호|신규|누적|수량|대수|단가', hh)]
                if len(parts) < 2:
                    continue
                n += 1
                if not near(t, parts):
                    err(k, f"'{h}' 가로 합계가 안 맞음: 적힌 값 {t[0]:g}, 더한 값 {sum(p[0] for p in parts):g}")
        # 비중 합 100
        for c, h in enumerate(head):
            if h.startswith('비중'):
                v = [value(r[c]) for _, r in rows if c < len(r) and not TOTAL.match(r[0])]
                if v and all(v) and abs(sum(x[0] for x in v) - 100) > 0.01:
                    err(start, f'비중의 합이 100이 아님: {sum(x[0] for x in v):g}')
    return n


def check(path, banned=(), submit=False, max_len=60, quiet=False):
    text = read(path)
    body, memo = split_memo(text)
    E, W = [], []
    err = lambda i, m: E.append((i + 1, m))
    warn = lambda i, m: W.append((i + 1, m))
    base = os.path.dirname(os.path.abspath(path))

    marks = {}
    for i, l in enumerate(body):
        for m in MARK.finditer(l):
            marks.setdefault(m[1], []).append(i + 1)
            if submit:
                err(i, f'{m[0]} 표시가 남아 있음')
        for m in re.finditer(r'\{[^{}]{0,40}\}', l):
            err(i, f'템플릿의 빈칸이 남아 있음: {m[0]}')
        if re.search(r'TODO|TBD|XXX|OOO', l):
            err(i, '임시 표시가 남아 있음')

    caps = []
    for i, l in enumerate(body):
        for m in IMG.finditer(l):
            if not re.match(r'https?:', m[1]) and not os.path.exists(os.path.join(base, m[1])):
                err(i, f'그림 파일이 없음: {m[1]}')
            if l.strip() == m[0] and not (i + 1 < len(body) and re.match(r'^\*[^*].*\*\s*$', body[i + 1])):
                warn(i, '그림 바로 아래에 캡션(*그림 N. ...*)이 없음')
        m = re.match(r'^\*그림 (\d+)\.', l)
        if m:
            caps.append((i, int(m[1])))
    for want, (i, got) in enumerate(caps, 1):
        if got != want:
            err(i, f'그림 번호가 순서와 다름: 그림 {got} (순서대로면 {want})')
            break
    for i, l in enumerate(body):
        if not l.startswith('*그림'):
            for m in re.finditer(r'그림 (\d+)(?!\d|개|장|\.\d)', l):
                if int(m[1]) not in {g for _, g in caps}:
                    err(i, f'없는 그림을 가리킴: 그림 {m[1]}')

    sums = check_tables(body, err, warn)

    for i, l in enumerate(text.split('\n') if not submit else body):
        for n, p in enumerate(banned, 1):
            if re.search(p, l):
                (err if memo is None or i + 1 < memo else warn)(i, f'금칙어 패턴 {n}번에 걸림')

    for i, l in enumerate(body):
        if l.lstrip().startswith('|') and re.search(r'외부\s*전문기술|연구활동비', cells(l)[0]) and re.search(r'특허[^|/]{0,6}(출원|등록|유지)', l):
            warn(i, '특허 출원·등록·유지비는 직접비가 아니라 간접비 (budget-rnd.md)')
        for w in RISKY:
            if w in l:
                warn(i, f"단정하거나 빈 표현: '{w}'")
        if re.search(r'(습니다|합니다|됩니다|입니다)[.\s*)]*$', l.rstrip('|').strip()):
            warn(i, '개조식이 아닌 문장')
        for part in re.split(r'<br>|\|', l):
            s = re.sub(r'\*\*|`|!?\[([^\]]*)\]\([^)]*\)', r'\1', part).strip(' -•◎')
            if len(s) > max_len and not s.startswith(('*그림', '[')):
                warn(i, f'{len(s)}자: 나누거나 줄이기 "{s[:24]}…"')
    if memo is None and not submit:
        warn(len(body) - 1, "'## 내부 메모 (제출본에서 삭제)' 절이 없음")

    if not quiet:
        print(f'■ {os.path.basename(path)}  본문 {len(body)}줄, 그림 {len(caps)}개(캡션 기준), 합계 검산 {sums}곳')
        for k, v in marks.items():
            print(f'  [{k}] {len(v)}개: 줄 {", ".join(map(str, sorted(set(v))))}')
        for name, rows in (('오류', E), ('경고', W)):
            print(f'  {name} {len(rows)}건')
            for i, m in sorted(rows):
                print(f'    {i}줄  {m}')
    return E, W


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(description='사업계획서 md 점검')
    a.add_argument('md')
    a.add_argument('--banned', help='금칙어 파일 (한 줄에 정규식 하나, 저장소 밖에 둘 것)')
    a.add_argument('--submit', action='store_true', help='제출 기준으로 점검')
    a.add_argument('--max-len', type=int, default=60)
    o = a.parse_args()
    e, _ = check(o.md, load_banned(o.banned), o.submit, o.max_len)
    sys.exit(1 if e else 0)
