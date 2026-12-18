"""사업계획서용 도식 도우미. 사용법은 references/figures.md 참고."""
import os, pathlib, shutil, subprocess, sys, tempfile

# 남색, 청록, 주황, 빨강, 초록, 옅은 바탕, 회색, 글자색
N, T, A, R, G, L, GY, K = '#0B3A5B', '#1F7A8C', '#F2A541', '#D1495B', '#3D9E68', '#EDF2F7', '#5B6876', '#1B2733'
LINE = '#CBD5DF'
DARK = {N, T, R, G, GY}


def browser():
    for p in (os.environ.get('CHROME_PATH'), 'C:/Program Files/Google/Chrome/Application/chrome.exe',
              'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
              'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'):
        if p and os.path.exists(p):
            return p
    for n in ('google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge'):
        if shutil.which(n):
            return shutil.which(n)
    sys.exit('Chrome 또는 Edge 가 필요함 (CHROME_PATH 로 지정 가능)')


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def text_width(s, size):
    return sum(size * (0.95 if ord(c) > 0x2E80 else 0.55) for c in s)


class Fig:
    def __init__(self, name, w=1000, h=300):
        self.name, self.w, self.h, self.o, self.colors, self.warn = name, w, h, [], set(), []

    def rect(self, x, y, w, h, fill=L, stroke=None, rx=10, sw=2):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke or "none"}" stroke-width="{sw}"/>')

    def text(self, x, y, s, size=18, color=K, bold=False, anchor='start'):
        """y 는 첫 줄의 글자 밑선. 줄바꿈은 \\n"""
        for i, t in enumerate(str(s).split('\n')):
            yy, w = y + i * size * 1.35, text_width(t, size)
            left = x - (w / 2 if anchor == 'middle' else w if anchor == 'end' else 0)
            if left < -2 or left + w > self.w + 2 or yy > self.h or yy < size * 0.7:
                self.warn.append(t)
            self.o.append(f'<text x="{x}" y="{yy:.1f}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{esc(t)}</text>')

    def circle(self, x, y, r, fill=T, stroke=None, sw=2):
        self.o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke or "none"}" stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, color=GY, sw=3, arrow=True, dash=None):
        self.colors.add(color)
        self.o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"'
                      + (f' stroke-dasharray="{dash}"' if dash else '') + (f' marker-end="url(#m{color[1:]})"' if arrow else '') + '/>')

    def path(self, d, fill='none', stroke=None, sw=2):
        self.o.append(f'<path d="{d}" fill="{fill}" stroke="{stroke or "none"}" stroke-width="{sw}"/>')

    def box(self, x, y, w, h, title, body='', fill=L, center=False, size=20, body_size=18):
        """제목과 설명이 있는 상자. 어두운 바탕이면 흰 글자를 쓴다"""
        dark = fill in DARK
        self.rect(x, y, w, h, fill, None if dark or fill == A else LINE)
        tx, an = (x + w / 2, 'middle') if center else (x + 16, 'start')
        gap = body_size * 1.6 + (len(title.split('\n')) - 1) * size * 1.35
        top = y + size + 14
        if center:  # 세로 가운데 맞춤
            block = size + (gap - size * 0 + (len(body.split('\n')) - 1) * body_size * 1.35 if body else 0)
            top = y + (h - block) / 2 + size * 0.88
        self.text(tx, top, title, size, '#fff' if dark else N, True, an)
        if body:
            self.text(tx, top + gap, body, body_size, '#fff' if dark else K, False, an)

    def flow(self, y, label, color, steps, hot=None, hot_color=None, h=108):
        """왼쪽에 이름표, 오른쪽에 화살표로 이어진 단계. hot 은 강조할 단계 번호(0부터)"""
        self.rect(6, y, 120, h, color)
        self.text(66, y + h / 2 + 8, label, 24, '#fff', True, 'middle')
        n, gap = len(steps), 20
        w = (self.w - 146 - 8 - gap * (n - 1)) / n
        for i, (a, b) in enumerate(steps):
            x = 146 + i * (w + gap)
            self.box(x, y, w, h, a, b, (hot_color or color) if i == hot else L, center=True)
            if i < n - 1:
                self.line(x + w + 1, y + h / 2, x + w + gap - 1, y + h / 2)

    def stacked_bars(self, labels, series, unit='', bar=120):
        """series = [(이름, 색, [값...])]. 합계는 막대 위에 표시"""
        top, bottom, left = 76, self.h - 44, 80
        x = left
        for name, c, _ in series:
            self.rect(x, 10, 20, 20, c, rx=4)
            self.text(x + 28, 27, name, 18)
            x += 28 + text_width(name, 18) + 34
        if unit:
            self.text(self.w - 10, 27, f'단위: {unit}', 18, GY, anchor='end')
        totals = [sum(v[i] for _, _, v in series) for i in range(len(labels))]
        k = (bottom - top) / (max(totals) or 1)
        self.line(left, bottom, self.w - 10, bottom, '#9AA7B4', 2, False)
        step = (self.w - left - 10) / len(labels)
        for i, lab in enumerate(labels):
            cx, y = left + step * (i + .5), bottom
            for _, c, v in series:
                if v[i]:
                    hh = v[i] * k
                    y -= hh
                    self.rect(cx - bar / 2, y, bar, max(hh - 1.5, 1), c, rx=2)
                    if hh > 22:
                        self.text(cx, y + hh / 2 + 6, f'{v[i]:g}', 18, '#fff' if c in DARK else K, True, 'middle')
            self.text(cx, y - 9, f'{totals[i]:g}', 24, N, True, 'middle')
            self.text(cx, bottom + 30, lab, 19, K, True, 'middle')

    def svg(self):
        mk = ''.join(f'<marker id="m{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for c in sorted(self.colors))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'font-family="Malgun Gothic, Apple SD Gothic Neo, Noto Sans KR, sans-serif"><defs>{mk}</defs>'
                f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>{"".join(self.o)}</svg>')


def render(figs, outdir, scale=2.4, sheet=None):
    """SVG 와 PNG 를 저장하고, 한 번에 보는 이미지를 만들어 경로를 돌려준다"""
    from PIL import Image
    out = pathlib.Path(outdir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    ims = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for f in figs:
            s, p = out / f'{f.name}.svg', out / f'{f.name}.png'
            s.write_text(f.svg(), encoding='utf-8')
            subprocess.run([browser(), '--headless=new', '--disable-gpu', '--hide-scrollbars',
                            '--user-data-dir=' + os.path.join(tmp, 'prof'), f'--force-device-scale-factor={scale}',
                            f'--window-size={f.w},{f.h}', f'--screenshot={p}', s.as_uri()], check=True, capture_output=True)
            for t in f.warn:
                print(f'  주의: {f.name} 글자가 그림 밖으로 나갈 수 있음 "{t}"')
            im = Image.open(p).convert('RGB')
            ims.append(im.resize((900, round(im.height * 900 / im.width))))
    m = Image.new('RGB', (900, sum(i.height + 14 for i in ims)), '#888')
    y = 0
    for i in ims:
        m.paste(i, (0, y))
        y += i.height + 14
    sheet = sheet or os.path.join(tempfile.gettempdir(), 'proposal_figures.png')
    m.save(sheet)
    print(f'그림 {len(figs)}개 저장: {out}\n모아 보기: {sheet}')
    return sheet
