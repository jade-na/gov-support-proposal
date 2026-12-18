"""사업계획서 md → A4 PDF.

사용: python -X utf8 build_pdf.py <정본.md> -o <출력.pdf> [--title 머리글] [--limit 15]
      [--flow "5. ,6. ,붙임"] [--submit] [--banned 파일] [--preview 폴더]

- 큰 제목(##)마다 새 쪽에서 시작한다. --flow 에 적은 말로 시작하는 제목은 이어서 쓴다.
- 그림 너비: ![설명](경로 "86%"). 바로 아랫줄 *그림 N. ...* 이 캡션이 된다.
- --submit: 내부 메모를 빼고, 제출 기준 점검에서 오류가 있으면 만들지 않는다.
- 쪽별 축소 이미지를 6쪽씩 모아 저장한다. 반드시 열어서 확인한다.
"""
import argparse, html, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_proposal import check, load_banned, read, split_memo
from figkit import browser

CSS = '''@page{size:A4;margin:16mm 17mm 18mm;@bottom-center{content:counter(page) " / " counter(pages);font:9pt "Malgun Gothic";color:#666}@top-right{content:"TITLE";font:8.5pt "Malgun Gothic";color:#888}}
body{font:10.5pt/1.5 "Malgun Gothic",sans-serif;color:#111;word-break:keep-all;overflow-wrap:anywhere;margin:0}
h1{font-size:19pt;margin:0 0 10pt}
h2{font-size:14.5pt;border:2px solid #222;color:#111;padding:5px 10px;margin:0 0 8pt;break-before:page}
h1+h2,h2.flow{break-before:auto;margin-top:14pt}
h3{font-size:12pt;margin:14pt 0 5pt;color:#0B3A5B}h1,h2,h3{break-after:avoid;line-height:1.35}
p{margin:5pt 0}ul,ol{margin:4pt 0;padding-left:18pt}li{margin:1.5pt 0}hr{display:none}
table{border-collapse:collapse;width:100%;font-size:9.5pt;line-height:1.45;margin:6pt 0 10pt;overflow-wrap:normal}
th,td{border:1px solid #999;padding:3.5pt 5pt;vertical-align:top}th{background:#D9DFE7;word-break:keep-all}
thead{display:table-header-group}tr{break-inside:avoid}table.short{break-inside:avoid}
td:first-child{background:#EEF1F5}td.ar{background:#fff;text-align:center;font-weight:700;color:#1F7A8C;width:24px}
td img{display:block;width:100%;margin:3px auto}
table.feat{break-inside:avoid}table.feat th{text-align:left;font-size:10pt}table.feat td:first-child{width:62px;font-weight:700;text-align:center}
figure{margin:5pt 0 8pt;text-align:center;break-inside:avoid}figcaption{font-size:9.5pt;color:#444;margin-top:2pt}
blockquote{margin:7pt 0;padding:5pt 9pt;background:#f5f5f5;border-left:3px solid #aaa;font-size:10pt;color:#444;break-inside:avoid}
code{font:9.5pt Consolas,"Malgun Gothic"}mark{background:#fff2a8}.nw{white-space:nowrap}.g{white-space:nowrap;font-size:8.5pt}
p:has(+table),p:has(+ul),p:has(+figure),li:has(+figure){break-after:avoid}.nb{border:1.2px solid;padding:0 4pt;font-size:.85em}.memo{font-size:9.5pt;color:#333}'''


def to_html(md, base, title, flow):
    # 표 앞에 빈 줄이 없으면 pandoc 이 표로 읽지 못한다
    out = []
    for l in md.split('\n'):
        if l.startswith('|') and out and out[-1].strip() and not out[-1].lstrip().startswith('|'):
            out.append('')
        out.append(l)
    md = '\n'.join(out)
    md = re.sub(r'^---$', '', md, flags=re.M)
    md = re.sub(r'(!\[[^\]]*\]\([^)]+\))\n\*(.+)\*', r'\1\n\n@@\2@@', md)
    # gfm 의 ~ 취소선은 "27.1~4" 같은 기간 표기를 깨뜨리므로 끈다
    h = subprocess.run(['pandoc', '-f', 'gfm-strikeout', '-t', 'html', '--wrap=none'],
                       input=md.encode(), capture_output=True, check=True).stdout.decode()

    def src(m):
        p = html.unescape(m[1])
        if re.match(r'(https?|data|file):', p):
            return m[0]
        from urllib.parse import unquote
        f = pathlib.Path(base, unquote(p)).resolve()
        if not f.exists():
            sys.exit(f'그림 파일이 없음: {p}')
        return f'src="{f.as_uri()}"'
    h = re.sub(r'src="([^"]+)"', src, h)

    def width(tag, default):
        m = re.search(r'title="(\d+)%"', tag)
        return int(m[1]) if m else default
    img = lambda m, d: f'<img {re.search(r'src="[^"]*"', m)[0]} style="width:{width(m, d)}%">'
    h = re.sub(r'<p>(<img[^>]*>)</p>\s*<p>@@(.*?)@@</p>',
               lambda m: f'<figure>{img(m[1], 92)}<figcaption>{m[2]}</figcaption></figure>', h, flags=re.S)
    h = re.sub(r'<img(?![^>]*style=)[^>]*>', lambda m: img(m[0], 100), h)
    h = h.replace('@@', '')

    h = re.sub(r'<colgroup>.*?</colgroup>', '', h, flags=re.S)
    h = re.sub(r'<a href="(?!https?:)[^"]*"[^>]*>(.*?)</a>', r'\1', h, flags=re.S)
    h = re.sub(r'<code>(\[(?:확인 필요|가정|작성 예정).*?\])</code>', r'<mark>\1</mark>', h)

    def table(m):
        t = m[0]
        if re.match(r'<table>\s*<thead>\s*<tr[^>]*>\s*<th[^>]*>(?:기능|기술) \d', t):
            return t.replace('<table>', '<table class="feat">', 1)
        return t.replace('<table>', '<table class="short">', 1) if t.count('<tr') <= 14 else t
    h = re.sub(r'<table>.*?</table>', table, h, flags=re.S)

    def cell(m):
        x = html.unescape(re.sub('<[^>]+>', '', m[3])).strip()
        c = 'ar' if x == '→' else 'g' if re.search('[□■].*[□■]', x) or re.match(r'\d차년도 \d', x) else \
            'nw' if x and (re.fullmatch(r'[\d,.~%억 ()≥≤:-]+', x) or len(x) <= 6) else ''
        return f'<{m[1]}{m[2]}{f" class={chr(34)}{c}{chr(34)}" if c else ""}>{m[3]}</{m[1]}>'
    h = re.sub(r'<(td|th)((?: [^>]*)?)>(.*?)</\1>', cell, h, flags=re.S)
    h = re.sub(r'<h2([^>]*)>(.*?)</h2>', lambda m: '<h2%s%s>%s</h2>' % (
        m[1], ' class="flow"' if any(re.sub('<[^>]+>', '', m[2]).startswith(q) for q in flow) else '', m[2]), h, flags=re.S)
    memo = re.search(r'<h[123][^>]*>[^<]*내부 메모', h)
    if memo:
        h = h[:memo.start()] + '<div class="memo">' + h[memo.start():] + '</div>'
    # 한글 양식의 네모 번호(사용자 정의 영역 글자)는 글꼴에 없으므로 상자로 그린다
    h = re.sub('[\U000f02b1-\U000f02b9]', lambda m: f'<span class="nb">{ord(m[0]) - 0xF02B0}</span>', h)
    t = html.escape(title)
    css = CSS.replace('TITLE', title.replace('\\', '').replace('"', "'"))
    return f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>{t}</title><style>{css}</style><body>{h}</body></html>'


def report(pdf, preview, limit, images):
    import pymupdf
    from PIL import Image
    d = pymupdf.open(pdf)
    heads, memo_page = [], None
    for i, p in enumerate(d, 1):
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                x = ''.join(s['text'] for s in l['spans']).strip()
                if x and max(s['size'] for s in l['spans']) > 13.5:
                    heads.append((i, x))
                    if '내부 메모' in x:
                        memo_page = memo_page or i
                elif re.match(r'\(\d\) ', x) and l['spans'][0]['size'] > 11.5:
                    heads.append((i, '  ' + x))
    body = memo_page - 1 if memo_page else len(d)
    print(f'■ {pdf}\n  전체 {len(d)}쪽, 본문 {body}쪽' + (f' (제한 {limit}쪽: {"초과" if body > limit else "충족"})' if limit else ''))
    for i, x in heads:
        print(f'  {i:>3}쪽  {x[:60]}')
    drawn = sum(x['width'] > 40 for p in d for x in p.get_image_info())  # 깨진 그림 아이콘은 작다
    if drawn < images:
        sys.exit(f'  오류: 그림 {images}개 중 {drawn}개만 PDF 에 들어감. 그림 파일을 확인할 것')
    print(f'  그림 {drawn}개')
    for i, p in enumerate(d, 1):
        if not p.get_images() and len(p.get_text().strip()) < 120:
            print(f'  주의: {i}쪽이 거의 비어 있음')
    os.makedirs(preview, exist_ok=True)
    stem = pathlib.Path(pdf).stem
    for old in pathlib.Path(preview).glob(glob_escape(stem) + '_pages_*.png'):
        old.unlink()
    ims = []
    for p in d:
        x = p.get_pixmap(dpi=80)
        ims.append(Image.frombytes('RGB', (x.width, x.height), x.samples))
    w, hh = ims[0].size
    for q in range(0, len(ims), 6):
        part = ims[q:q + 6]
        m = Image.new('RGB', (w * 3, hh * (1 if len(part) <= 3 else 2)), 'gray')
        for i, x in enumerate(part):
            m.paste(x, (i % 3 * w, i // 3 * hh))
        f = os.path.join(preview, f'{stem}_pages_{q // 6 + 1}.png')
        m.save(f)
        print('  확인용 이미지:', f)
    return body


def glob_escape(s):
    import glob
    return glob.escape(s)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = argparse.ArgumentParser(description='사업계획서 md → PDF')
    a.add_argument('md')
    a.add_argument('-o', '--out', required=True)
    a.add_argument('--title', default='')
    a.add_argument('--limit', type=int, help='본문 쪽수 제한')
    a.add_argument('--flow', default='붙임', help='새 쪽에서 시작하지 않을 ## 제목의 앞부분, 쉼표로 구분')
    a.add_argument('--submit', action='store_true')
    a.add_argument('--banned')
    a.add_argument('--preview', help='확인용 이미지 폴더 (기본: 임시 폴더)')
    o = a.parse_args()
    if not shutil.which('pandoc'):
        sys.exit('pandoc 이 필요함')
    md = read(o.md)
    if o.submit:
        errs, _ = check(o.md, load_banned(o.banned), submit=True, quiet=True)
        if errs:
            print(f'제출본을 만들지 않음: 오류 {len(errs)}건')
            for i, m in sorted(errs):
                print(f'  {i}줄  {m}')
            sys.exit(1)
        md = '\n'.join(split_memo(md)[0])
    title = o.title or pathlib.Path(o.out).stem
    page = to_html(md, os.path.dirname(os.path.abspath(o.md)), title, [x.strip() for x in o.flow.split(',') if x.strip()])
    out = os.path.abspath(o.out)
    before = os.path.getmtime(out) if os.path.exists(out) else None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        f = pathlib.Path(tmp, 'doc.html')
        f.write_text(page, encoding='utf-8')
        new = os.path.join(tmp, 'out.pdf')
        subprocess.run([browser(), '--headless=new', '--disable-gpu', '--allow-file-access-from-files',
                        '--user-data-dir=' + os.path.join(tmp, 'prof'), '--no-pdf-header-footer',
                        '--virtual-time-budget=15000', '--print-to-pdf=' + new, f.as_uri()], check=True, capture_output=True)
        if not os.path.exists(new):
            sys.exit('브라우저가 PDF 를 만들지 못함')
        try:
            shutil.copyfile(new, out)
        except PermissionError:
            sys.exit(f'PDF 가 다른 프로그램에서 열려 있어 쓸 수 없음: {out}')
    if before:
        print('기존 PDF 를 덮어씀')
    body = report(out, o.preview or os.path.join(tempfile.gettempdir(), 'proposal_preview'), o.limit, page.count('<img '))
    if o.limit and body > o.limit:
        sys.exit(2)


if __name__ == '__main__':
    main()
