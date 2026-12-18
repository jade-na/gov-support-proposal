"""공식 한글 양식(hwp/hwpx)에 정본 내용을 채운다.

  setup                                   kordoc(MIT)을 고정 판으로 설치한다 (처음 한 번)
  read    <hwp|hwpx|pdf|docx ...> -d 폴더  공고·양식을 Markdown 으로 읽는다
  prepare <양식.hwp|hwpx> -o 폴더          안내문을 지운 빈 양식과 채울 md 를 만든다
  fill    <폴더> -o <출력.hwpx>            채운 md 를 양식에 넣고 검사한다

원본 양식은 고치지 않는다. 모든 변환은 이 컴퓨터 안에서만 한다(KORDOC_OFFLINE=1).
종료 코드: 0 정상 / 1 남은 문제 있음 / 2 실행 실패
"""
import argparse, copy, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

KORDOC_VERSION = "4.25.87"
TOOL_DIR = Path(os.environ.get("KORDOC_HOME", Path.home() / ".claude" / "tools" / "kordoc"))
CLI = TOOL_DIR / "node_modules" / "kordoc" / "dist" / "cli.js"
HP = "http://www.hancom.co.kr/hwpml/2011/paragraph"
HH = "http://www.hancom.co.kr/hwpml/2011/head"
HC = "http://www.hancom.co.kr/hwpml/2011/core"
OPF = "http://www.idpf.org/2007/opf/"
UNIT = 283.465                     # 1mm
BOLD = ("⟦", "⟧")
TOKEN = re.compile(r"\[\[그림(\d+)\]\]")
IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)(?:\{width=(\d+(?:\.\d+)?)mm\})?")
# 양식에 흔한 빈자리 표시. 채운 뒤에 남아 있으면 알린다
PLACEHOLDER = re.compile(r"O{2,}|○{2,}|(?<!\d)00(?:\.0+|년|개|명|백만원|천원)|(?<!\d)0+개×|< ?사진\(이미지\)")


def die(msg):
    print("실패:", msg, file=sys.stderr)
    sys.exit(2)


def q(ns, tag):
    return "{%s}%s" % (ns, tag)


def kordoc(*args, ok=(0,)):
    if not CLI.exists():
        die("kordoc 이 없다. 먼저 실행: python -X utf8 hwpx_form.py setup")
    env = dict(os.environ, KORDOC_OFFLINE="1")
    r = subprocess.run(["node", str(CLI), *map(str, args)], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=env)
    if r.returncode not in ok:
        die("kordoc %s: %s" % (args[0], (r.stderr or r.stdout)[-800:]))
    return r


def parse_xml(data):
    from lxml import etree
    return etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=True))


def dump_xml(root):
    from lxml import etree
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


class Hwpx:
    def __init__(self, path):
        with zipfile.ZipFile(path) as z:
            self.names = [i.filename for i in z.infolist()]
            self.data = {n: z.read(n) for n in self.names}
        self.header = parse_xml(self.data["Contents/header.xml"])
        self.sections = {n: parse_xml(self.data[n]) for n in self.names
                         if re.fullmatch(r"Contents/section\d+\.xml", n)}

    def save(self, path):
        self.data["Contents/header.xml"] = dump_xml(self.header)
        for n, root in self.sections.items():
            self.data[n] = dump_xml(root)
        order = ["mimetype"] + [n for n in self.data if n != "mimetype"]
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for n in order:
                z.writestr(n, self.data[n], zipfile.ZIP_STORED if n == "mimetype" else zipfile.ZIP_DEFLATED)

    def char_colors(self):
        return {c.get("id"): (c.get("textColor") or "").upper() for c in self.header.iter(q(HH, "charPr"))}


def is_blue(color):
    if not re.fullmatch(r"#[0-9A-F]{6}", color or ""):
        return False
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return b >= 150 and b - r >= 80 and b - g >= 80


def is_vivid(color):
    if not re.fullmatch(r"#[0-9A-F]{6}", color or ""):
        return False
    v = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    return max(v) - min(v) >= 60


def text_of(el):
    return "".join(t for e in el.iter(q(HP, "t")) for t in e.itertext())


def norm(s):
    return re.sub(r"\s+", "", s)


def reset_layout(el):
    """글이 바뀐 자리의 줄 나눔 기록을 지워 한글이 다시 짜게 한다."""
    while el is not None:
        if el.tag == q(HP, "p"):
            for s in el.findall(q(HP, "linesegarray")):
                el.remove(s)
        el = el.getparent()


# ---------------------------------------------------------------- prepare
def clean(doc, drop_before):
    colors = doc.char_colors()
    blue = {i for i, c in colors.items() if is_blue(c)}
    removed, emptied = [], []

    for root in doc.sections.values():
        if drop_before:
            paras = root.findall(q(HP, "p"))
            hit = [n for n, p in enumerate(paras) if norm(drop_before) in norm(text_of(p))]
            if hit:
                for p in paras[:hit[-1]]:
                    removed.append(text_of(p))
                    if next(p.iter(q(HP, "secPr")), None) is None:
                        root.remove(p)
                        continue
                    # 쪽 설정이 든 첫 문단은 남기고 글과 표만 뺀다
                    for run in p.findall(q(HP, "run")):
                        for ch in list(run):
                            if ch.tag not in (q(HP, "secPr"), q(HP, "ctrl")):
                                run.remove(ch)
                    reset_layout(p)
                paras[hit[-1]].set("pageBreak", "0")
                drop_before = None

        # '※' 로 시작하는 파란 글씨 한 칸짜리 상자 = 안내 상자
        for tbl in list(root.iter(q(HP, "tbl"))):
            if tbl.getparent() is None or len(tbl.findall(".//" + q(HP, "tr"))) == 0:
                continue
            if not (tbl.get("rowCnt") == "1" and tbl.get("colCnt") == "1"):
                continue
            first = next((r for r in tbl.iter(q(HP, "run")) if norm(text_of(r))), None)
            if first is None or first.get("charPrIDRef") not in blue:
                continue
            if not norm(text_of(tbl)).startswith("※"):
                continue
            removed.append(text_of(tbl))
            run = tbl.getparent()
            run.remove(tbl)
            reset_layout(run)

        # 남은 파란 글씨 = 작성 예시. 비운다
        for run in root.iter(q(HP, "run")):
            if run.get("charPrIDRef") not in blue:
                continue
            for t in run.findall(q(HP, "t")):
                s = "".join(t.itertext())
                if s.strip():
                    emptied.append(s)
                    run.remove(t)
                    reset_layout(run)

    if drop_before:
        die("--drop-before 글을 양식에서 찾지 못했다: " + drop_before)
    # 파란 글자 모양, 그리고 글 없이 자리만 있는 색 글자 모양을 검정 바로 선 글씨로 바꾼다.
    # 이 자리에 쓰는 글이 검정으로 나온다. 글이 있는 빨간 주의문 같은 것은 그대로 둔다
    used = {run.get("charPrIDRef") for root in doc.sections.values() for run in root.iter(q(HP, "run"))
            if any("".join(t.itertext()).strip() for t in run.findall(q(HP, "t")))}
    for c in doc.header.iter(q(HH, "charPr")):
        if c.get("id") in blue or (c.get("id") not in used and is_vivid(colors[c.get("id")])):
            c.set("textColor", "#000000")
            for i in c.findall(q(HH, "italic")):
                c.remove(i)
    return removed, emptied


def box_tables(doc):
    """본문을 쓰는 상자: 한 칸짜리 큰 표 가운데 비었거나, 소제목이 두 줄 이상 든 것(※ 안내 상자 제외)."""
    def usable(t):
        lines = [x for x in (norm(text_of(p)) for p in t.iter(q(HP, "p"))) if x]
        return not lines or (len(lines) >= 2 and not any(x[0] in "※*" for x in lines)
                             and t.find(".//" + q(HP, "tbl")) is None)
    out = []
    for root in doc.sections.values():
        page = next(root.iter(q(HP, "pagePr")), None)
        body = int(page.get("width")) if page is not None else 59528
        for p in root.findall(q(HP, "p")):
            for t in p.findall(q(HP, "run") + "/" + q(HP, "tbl")):
                if t.get("rowCnt") == "1" and t.get("colCnt") == "1" and usable(t) \
                        and next(t.iter(q(HP, "pic")), None) is None \
                        and int(t.find(q(HP, "sz")).get("width")) > body * 0.5:
                    out.append((p, t))
    return out


def mark_boxes(doc):
    """본문 상자 앞에 [[본문n]] 과 [[/본문n]] 문단을 넣는다. 그 사이에 쓴 것은 fill 이 상자 안으로 옮긴다."""
    from lxml import etree
    ids = []
    for n, (p, t) in enumerate(box_tables(doc), 1):
        src = next(t.iter(q(HP, "p")))
        run = src.find(q(HP, "run"))
        cp = run.get("charPrIDRef") if run is not None else "0"
        parent, at = p.getparent(), p.getparent().index(p)
        own = "".join("".join(x.itertext()) for x in p.findall(q(HP, "run") + "/" + q(HP, "t")))
        at += 1 if own.strip() else 0
        para = clone_prop(doc, "paraProperties", src.get("paraPrIDRef"),
                          lambda c: [(h.set("type", "NONE"), h.set("idRef", "0")) for h in c.iter(q(HH, "heading"))])
        kept = [x for x in src.getparent().findall(q(HP, "p")) if norm(text_of(x))]
        auto = {c.get("id") for c in doc.header.iter(q(HH, "paraPr"))
                if any(h.get("type") == "NUMBER" for h in c.iter(q(HH, "heading")))}
        for k, x in enumerate(kept, 1):
            # 자동 번호는 사이에 본문이 끼면 자리가 흐트러질 수 있어 글자 번호로 바꾼다
            if x.get("paraPrIDRef") in auto:
                first = next(x.iter(q(HP, "t")))
                first.text = "%d. %s" % (k, first.text or "")
                x.set("paraPrIDRef", para)
        own_lines = [norm(text_of(x)) for x in kept]
        if kept:
            # 소제목은 표시 사이로 꺼내 md 에서 보이게 한다. 새 본문은 굵지 않게 쓴다
            cp = clone_prop(doc, "charProperties", cp, lambda c: [c.remove(x) for x in c.findall(q(HH, "bold"))])
            blank_p = copy.deepcopy(kept[0])
            for x in blank_p.iter(q(HP, "run")):
                for ch in list(x):
                    x.remove(ch)
            src.getparent().insert(0, blank_p)
        for k, label in enumerate(("[[본문%d]]" % n, "[[/본문%d]]" % n)):
            el = etree.Element(q(HP, "p"), {"id": "0", "paraPrIDRef": para, "styleIDRef": "0",
                                           "pageBreak": "0", "columnBreak": "0", "merged": "0"})
            etree.SubElement(etree.SubElement(el, q(HP, "run"), charPrIDRef=cp), q(HP, "t")).text = label
            parent.insert(at, el)
            at += 1
            for x in kept if k == 0 else ():
                parent.insert(at, x)
                at += 1
        ids.append({"n": n, "tbl": t.get("id"), "para": para, "char": cp, "own": own_lines})
    return ids


def fill_boxes(doc, boxes):
    """표시 사이의 문단을 상자 안으로 옮기고, 빈 상자 번호를 돌려준다."""
    empty, dash = [], {}

    def indent(p):
        for m in p.iter(q(HH, "margin")):
            for c in m:
                if c.tag.rsplit("}", 1)[1] == "left":
                    c.set("value", str(int(c.get("value") or 0) + 1000))
    for b in boxes:
        a, z = "[[본문%d]]" % b["n"], "[[/본문%d]]" % b["n"]
        for root in doc.sections.values():
            paras = root.findall(q(HP, "p"))
            txt = [norm(text_of(p)) for p in paras]
            if a not in txt or z not in txt:
                continue
            i, j = txt.index(a), txt.index(z)
            box = next((t for t in root.iter(q(HP, "tbl")) if t.get("id") == b["tbl"]), None)
            if box is None or j < i:
                die("본문 상자 %d 을 찾지 못했다" % b["n"])
            move = [p for p in paras[i + 1:j] if norm(text_of(p)) or p.find(".//" + q(HP, "tbl")) is not None]
            root.remove(paras[i]), root.remove(paras[j])
            if not move:
                empty.append(b["n"])
                break
            tc = next(box.iter(q(HP, "tc")))
            sub = tc.find(q(HP, "subList"))
            for old in sub.findall(q(HP, "p")):
                sub.remove(old)
            limit = int(tc.find(q(HP, "cellSz")).get("width")) - 1100
            for p in move:
                tbl = p.find(".//" + q(HP, "tbl"))
                if norm(text_of(p)) in b["own"]:
                    p.set("pageBreak", "0")
                    for seg in p.findall(q(HP, "linesegarray")):
                        p.remove(seg)
                    sub.append(p)
                    continue
                p.set("paraPrIDRef", b["para"])
                if tbl is None:
                    for run in p.findall(q(HP, "run")):
                        run.set("charPrIDRef", b["char"])
                    if text_of(p).lstrip().startswith(("-", "–", "·")):
                        if b["para"] not in dash:
                            dash[b["para"]] = clone_prop(doc, "paraProperties", b["para"], indent)
                        p.set("paraPrIDRef", dash[b["para"]])
                else:
                    sz = tbl.find(q(HP, "sz"))
                    if int(sz.get("width")) > limit:
                        rate = limit / int(sz.get("width"))
                        sz.set("width", str(limit))
                        for c in tbl.iter(q(HP, "cellSz")):
                            c.set("width", str(int(int(c.get("width")) * rate)))
                p.set("pageBreak", "0")
                sub.append(p)
            # 여러 쪽에 걸치는 본문이 잘리지 않게 칸 단위로 쪽을 넘긴다
            sub.set("vertAlign", "TOP")
            box.set("pageBreak", "CELL")
            pos = box.find(q(HP, "pos"))
            if pos is not None:
                pos.set("treatAsChar", "0")
                pos.set("flowWithText", "1")
            reset_layout(box)
            break
    return empty


def extract(hwpx, md):
    kordoc(hwpx, "--keep-layout-tables", "--keep-empty-cols", "-o", md, "--silent")


def cmd_prepare(a):
    src, out = Path(a.form), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    work = out / "양식_작성.md"
    if work.exists() and not a.force:
        die("%s 가 이미 있다. 쓰던 내용을 지우지 않으려고 멈췄다 (--force 면 덮어쓴다)" % work)
    orig = out / "양식_원본.hwpx"
    if src.suffix.lower() == ".hwp":
        kordoc("to-hwpx", src, "-o", orig)
    else:
        shutil.copyfile(src, orig)
    extract(orig, out / "양식_원본.md")
    doc = Hwpx(orig)
    removed, emptied = clean(doc, a.drop_before)
    boxes = mark_boxes(doc)
    blank = out / "양식_빈칸.hwpx"
    doc.save(blank)
    kordoc("validate", blank)
    extract(blank, out / "양식_빈칸.md")
    shutil.copyfile(out / "양식_빈칸.md", work)
    (out / "양식_안내문.json").write_text(
        json.dumps({"source": src.name, "removed": removed, "examples": emptied, "boxes": boxes}, ensure_ascii=False, indent=1), "utf-8")
    print("안내 상자·목차 %d개 삭제, 파란 예시 %d개 비움" % (len(removed), len(emptied)))
    if boxes:
        print("본문 상자 %d개: [[본문n]] 과 [[/본문n]] 사이에 쓴다" % len(boxes))
    print("안내문과 예시는 양식_원본.md 에서 본다. 채울 파일:", work)


# ---------------------------------------------------------------- fill
def stage_images(md, base):
    """그림 문법을 자리표시로 바꾼다. 양식에 원래 있던 그림은 건드리지 않는다."""
    pics = []

    def sub(m):
        p = (base / m.group(2)).resolve()
        if not p.exists():
            return m.group(0)
        pics.append({"path": p, "alt": m.group(1), "mm": float(m.group(3)) if m.group(3) else None})
        return "[[그림%d]]" % len(pics)
    return IMG.sub(sub, md), pics


def mark_bold(md, blank_md):
    """새로 쓴 줄의 **굵게** 를 표시 글자로 바꾼다. 양식에 원래 있던 줄은 그대로 둔다."""
    old = set(blank_md.splitlines())
    return "\n".join(x if x in old else re.sub(r"\*\*(\S(?:.*?\S)?)\*\*", BOLD[0] + r"\1" + BOLD[1], x)
                     for x in md.splitlines()) + "\n"


def clone_prop(doc, group, ref, change):
    """header 의 모양 하나를 복제해 고치고 새 번호를 돌려준다."""
    props = next(doc.header.iter(q(HH, group)))
    src = next(p for p in props if p.get("id") == ref)
    new = copy.deepcopy(src)
    new.set("id", str(max(int(p.get("id")) for p in props) + 1))
    change(new)
    props.append(new)
    props.set("itemCnt", str(len(props)))
    return new.get("id")


def apply_bold(doc):
    from lxml import etree
    ids = {}

    def bold(c):
        if c.find(q(HH, "bold")) is None:
            before = [k for k, ch in enumerate(c) if ch.tag.rsplit("}", 1)[1] in
                      ("fontRef", "ratio", "spacing", "relSz", "offset", "italic")]
            c.insert(before[-1] + 1 if before else 0, etree.Element(q(HH, "bold")))
    for root in doc.sections.values():
        for run in list(root.iter(q(HP, "run"))):
            if not any(BOLD[0] in "".join(t.itertext()) or BOLD[1] in "".join(t.itertext()) for t in run.findall(q(HP, "t"))):
                continue
            ref = run.get("charPrIDRef")
            if ref not in ids:
                ids[ref] = clone_prop(doc, "charProperties", ref, bold)
            parent, at, on, new = run.getparent(), run.getparent().index(run), False, []

            def piece():
                el = etree.Element(q(HP, "run"), charPrIDRef=ids[ref] if on else ref)
                new.append(el)
                return el
            for ch in list(run):
                if ch.tag != q(HP, "t"):
                    piece().append(ch)
                    continue
                t = etree.SubElement(piece(), q(HP, "t"))
                seq = [ch.text or ""]
                for k in list(ch):
                    tail, k.tail = k.tail or "", None
                    seq += [k, tail]
                for x in seq:
                    if not isinstance(x, str):
                        t.append(x)
                        continue
                    for part in re.split("([%s%s])" % BOLD, x):
                        if part in BOLD:
                            on = part == BOLD[0]
                            t = etree.SubElement(piece(), q(HP, "t"))
                        elif len(t):
                            t[-1].tail = (t[-1].tail or "") + part
                        else:
                            t.text = (t.text or "") + part
            parent.remove(run)
            new = [e for e in new if len(e) and (e[0].tag != q(HP, "t") or len(e[0]) or e[0].text)]
            for k, e in enumerate(new):
                parent.insert(at + k, e)


def fix_checkbox(doc):
    """□ 가 글머리표인 선택 칸에 ■ 를 쓰면 □■ 가 된다. 글머리표를 끈다."""
    bullet = {p.get("id") for p in doc.header.iter(q(HH, "paraPr"))
              if any(h.get("type") == "BULLET" for h in p.iter(q(HH, "heading")))}
    ids = {}

    def off(p):
        for h in p.iter(q(HH, "heading")):
            h.set("type", "NONE")
    for root in doc.sections.values():
        for p in root.iter(q(HP, "p")):
            ref = p.get("paraPrIDRef")
            if ref in bullet and text_of(p).strip() in ("■", "☑", "√", "✔"):
                if ref not in ids:
                    ids[ref] = clone_prop(doc, "paraProperties", ref, off)
                p.set("paraPrIDRef", ids[ref])


def style_new_tables(doc, blank):
    """양식에 없던 새 표의 머리행을 회색 바탕, 가운데 맞춤으로 만든다."""
    from lxml import etree
    old = {t.get("id") for r in blank.sections.values() for t in r.iter(q(HP, "tbl"))}
    fills, centers, n = {}, {}, 0

    def shade(b):
        for f in b.findall(q(HC, "fillBrush")):
            b.remove(f)
        f = etree.SubElement(b, q(HC, "fillBrush"))
        etree.SubElement(f, q(HC, "winBrush"), faceColor="#D9D9D9", hatchColor="#000000", alpha="0")
    for root in doc.sections.values():
        for t in root.iter(q(HP, "tbl")):
            if t.get("colCnt") == "1" or t.get("id") in old:
                continue
            n += 1
            for tc in t.find(q(HP, "tr")).findall(q(HP, "tc")):
                ref = tc.get("borderFillIDRef")
                if ref not in fills:
                    fills[ref] = clone_prop(doc, "borderFills", ref, shade)
                tc.set("borderFillIDRef", fills[ref])
                for p in tc.iter(q(HP, "p")):
                    pr = p.get("paraPrIDRef")
                    if pr not in centers:
                        centers[pr] = center_para(doc, pr)
                    p.set("paraPrIDRef", centers[pr])
    return n


def center_para(doc, ref):
    props = next(doc.header.iter(q(HH, "paraProperties")))
    src = next((p for p in props if p.get("id") == ref), props[0])
    new = copy.deepcopy(src)
    nid = str(max(int(p.get("id")) for p in props) + 1)
    new.set("id", nid)
    for al in new.iter(q(HH, "align")):
        al.set("horizontal", "CENTER")
    for m in new.iter(q(HH, "margin")):
        for c in m:
            if c.tag.rsplit("}", 1)[1] in ("intent", "left", "right"):
                c.set("value", "0")
    for h in new.iter(q(HH, "heading")):
        h.set("type", "NONE")
    for ls in new.iter(q(HH, "lineSpacing")):
        ls.set("type", "PERCENT"), ls.set("value", "100")
    props.append(new)
    props.set("itemCnt", str(len(props)))
    return nid


def pic_xml(item, oid, w, h, pw, ph, alt):
    # 요소 구성은 yoorrard/hangeul-gosu (MIT, (c) 2026 유영재) engine/hwpx.py 를 참고했다
    from xml.sax.saxutils import escape
    m = lambda n: '<hc:%s e1="1" e2="0" e3="0" e4="0" e5="1" e6="0"/>' % n
    return parse_xml((
        f'<hp:pic xmlns:hp="{HP}" xmlns:hc="{HC}" id="{oid}" zOrder="{oid}" numberingType="PICTURE" '
        f'textWrap="TOP_AND_BOTTOM" textFlow="BOTH_SIDES" lock="0" dropcapstyle="None" href="" groupLevel="0" '
        f'instid="{oid + 500000}" reverse="0"><hp:offset x="0" y="0"/><hp:orgSz width="{w}" height="{h}"/>'
        f'<hp:curSz width="{w}" height="{h}"/><hp:flip horizontal="0" vertical="0"/>'
        f'<hp:rotationInfo angle="0" centerX="{w // 2}" centerY="{h // 2}" rotateimage="1"/>'
        f'<hp:renderingInfo>{m("transMatrix")}{m("scaMatrix")}{m("rotMatrix")}</hp:renderingInfo>'
        f'<hc:img binaryItemIDRef="{item}" bright="0" contrast="0" effect="REAL_PIC" alpha="0"/>'
        f'<hp:imgRect><hc:pt0 x="0" y="0"/><hc:pt1 x="{w}" y="0"/><hc:pt2 x="{w}" y="{h}"/><hc:pt3 x="0" y="{h}"/></hp:imgRect>'
        f'<hp:imgClip left="0" right="{pw * 75}" top="0" bottom="{ph * 75}"/><hp:inMargin left="0" right="0" top="0" bottom="0"/>'
        f'<hp:imgDim dimwidth="{pw * 75}" dimheight="{ph * 75}"/><hp:effects/>'
        f'<hp:sz width="{w}" widthRelTo="ABSOLUTE" height="{h}" heightRelTo="ABSOLUTE" protect="0"/>'
        f'<hp:pos treatAsChar="1" affectLSpacing="0" flowWithText="1" allowOverlap="0" holdAnchorAndSO="0" '
        f'vertRelTo="PARA" horzRelTo="COLUMN" vertAlign="TOP" horzAlign="LEFT" vertOffset="0" horzOffset="0"/>'
        f'<hp:outMargin left="0" right="0" top="0" bottom="0"/><hp:shapeComment>{escape(alt or "그림")}</hp:shapeComment></hp:pic>'
    ).encode("utf-8"))


def insert_pictures(doc, pics):
    from PIL import Image
    if not pics:
        return 0
    done, centers = 0, {}
    manifest = parse_xml(doc.data["Contents/content.hpf"])
    items = next(manifest.iter(q(OPF, "manifest")))
    used = {i.get("id") for i in items}
    for root in doc.sections.values():
        page = next(root.iter(q(HP, "pagePr")), None)
        body = 48190
        if page is not None:
            mg = page.find(q(HP, "margin"))
            body = int(page.get("width")) - int(mg.get("left")) - int(mg.get("right"))
        for p in list(root.iter(q(HP, "p"))):
            own = [t for r in p.findall(q(HP, "run")) for t in r.findall(q(HP, "t"))]
            joined = "".join("".join(t.itertext()) for t in own)
            marks = TOKEN.findall(joined)
            if not marks:
                continue
            limit, tc = body, p.getparent()
            while tc is not None and tc.tag != q(HP, "tc"):
                tc = tc.getparent()
            if tc is not None:
                limit = int(tc.find(q(HP, "cellSz")).get("width")) - 1100
            run = own[0].getparent()
            rest = TOKEN.sub("", joined).strip()
            for t in own[1:]:
                t.getparent().remove(t)
            for ch in list(own[0]):
                own[0].remove(ch)
            own[0].text = rest
            at = run.index(own[0])
            if not rest:
                run.remove(own[0])
            each = limit // len(marks)
            for k, no in enumerate(marks):
                pic = pics[int(no) - 1]
                with Image.open(pic["path"]) as im:
                    pw, ph = im.size
                    fmt = (im.format or "").lower()
                if fmt not in ("png", "jpeg", "gif", "bmp"):
                    die("PNG·JPG·GIF·BMP 만 넣을 수 있다: %s" % pic["path"])
                w = min(int(pic["mm"] * UNIT) if pic["mm"] else each, each)
                h = w * ph // pw
                top = int(225 * UNIT)
                if h > top:
                    w, h = w * top // h, top
                ext = "jpg" if fmt == "jpeg" else fmt
                n = 1
                while "image%d" % n in used:
                    n += 1
                item = "image%d" % n
                used.add(item)
                name = "BinData/%s.%s" % (item, ext)
                doc.data[name] = pic["path"].read_bytes()
                el = parse_xml(('<opf:item xmlns:opf="%s" id="%s" href="%s" media-type="image/%s" isEmbeded="1"/>'
                                % (OPF, item, name, "jpeg" if ext == "jpg" else ext)).encode())
                items.append(el)
                run.insert(at + k, pic_xml(item, 1900000000 + done, w, h, pw, ph, pic["alt"]))
                done += 1
            if not rest:
                ref = p.get("paraPrIDRef")
                if ref not in centers:
                    centers[ref] = center_para(doc, ref)
                p.set("paraPrIDRef", centers[ref])
            reset_layout(run)
    doc.data["Contents/content.hpf"] = dump_xml(manifest)
    return done


def preview(hwpx, dpi=70):
    """미리보기 PDF 와 축소 이미지. 쪽수는 한글과 다를 수 있다."""
    import pymupdf
    from PIL import Image
    cands = [os.environ.get("CHROME_PATH"),
             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
             shutil.which("google-chrome"), shutil.which("chromium"),
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    chrome = next((c for c in cands if c and Path(c).exists()), None)
    if not chrome:
        print("알림: Chrome/Edge 가 없어 미리보기를 만들지 않았다")
        return None
    hwpx = Path(hwpx).resolve()
    pdf = hwpx.with_name(hwpx.stem + "_미리보기.pdf")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        html = Path(td) / "p.html"
        kordoc("render", hwpx, "--format", "html", "-o", html, "--silent")
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--user-data-dir=" + str(Path(td) / "c"), "--print-to-pdf=" + str(pdf), html.as_uri()],
                       capture_output=True, timeout=120)
    if not pdf.exists():
        print("알림: 미리보기 PDF 를 만들지 못했다")
        return None
    sheets = []
    with pymupdf.open(pdf) as d:
        n = len(d)
        ims = []
        for pg in d:
            x = pg.get_pixmap(dpi=dpi)
            ims.append(Image.frombytes("RGB", (x.width, x.height), x.samples))
    for s in range(0, n, 6):
        part = ims[s:s + 6]
        w, h = max(i.width for i in part), max(i.height for i in part)
        sheet = Image.new("RGB", (w * 3 + 20, h * ((len(part) + 2) // 3) + 10), "gray")
        for k, im in enumerate(part):
            sheet.paste(im, ((k % 3) * (w + 10), (k // 3) * (h + 10)))
        out = hwpx.with_name("%s_미리보기_%d.png" % (hwpx.stem, s // 6 + 1))
        sheet.save(out)
        sheets.append(out)
    print("미리보기: %d쪽 (추정, 한글에서 확정) %s" % (n, pdf))
    for s in sheets:
        print("  ", s)
    return n


def cmd_fill(a):
    d = Path(a.dir)
    blank, work, out = d / "양식_빈칸.hwpx", d / "양식_작성.md", Path(a.out)
    for p in (blank, work):
        if not p.exists():
            die("%s 가 없다. prepare 를 먼저 한다" % p)
    if out.resolve() in {blank.resolve(), (d / "양식_원본.hwpx").resolve()}:
        die("출력이 양식 파일과 같다")
    md, pics = stage_images(work.read_text("utf-8"), work.parent)
    out.parent.mkdir(parents=True, exist_ok=True)
    problems = []
    with tempfile.TemporaryDirectory() as td:
        staged, patched = Path(td) / "s.md", Path(td) / "p.hwpx"
        blank_md = (d / "양식_빈칸.md").read_text("utf-8")
        staged.write_text(mark_bold(md, blank_md), "utf-8")
        r = kordoc("patch", blank, staged, "-o", patched, "--json", "--silent", ok=(0, 2))
        try:
            res = json.loads(r.stdout)
        except ValueError:
            die("채우기 결과를 읽지 못했다: " + (r.stderr or r.stdout)[-500:])
        if not res.get("success") or not patched.exists():
            die("채우기 실패: " + r.stdout[-500:])
        for s in res.get("skipped", []):
            problems.append("반영 안 됨 (%s): %s" % (s.get("reason"), (s.get("after") or s.get("before") or "")[:70].replace("\n", " ")))
        doc = Hwpx(patched)
    guide = json.loads((d / "양식_안내문.json").read_text("utf-8"))
    empty = fill_boxes(doc, guide.get("boxes", []))
    if empty:
        problems.append("빈 본문 상자: " + ", ".join(map(str, empty)) + "번")
    apply_bold(doc)
    fix_checkbox(doc)
    style_new_tables(doc, Hwpx(blank))
    n = insert_pictures(doc, pics)
    # 미리보기 그림은 빈 양식 것이라 지운다 (한글이 저장할 때 다시 만든다)
    full = "\n".join(text_of(r) for r in doc.sections.values())
    doc.save(out)
    if n != len(pics):
        problems.append("그림 %d개 중 %d개만 들어갔다" % (len(pics), n))
    if TOKEN.search(full) and n == 0:
        problems.append("그림 자리표시가 글로 남았다")
    v = kordoc("validate", out, ok=(0, 1, 2))
    if v.returncode:
        problems.append("구조 검증 실패: " + (v.stdout + v.stderr)[-200:])

    para = [text_of(p) for r in doc.sections.values() for p in r.iter(q(HP, "p")) if p.find(".//" + q(HP, "tbl")) is None]
    known = {norm(s) for s in guide["examples"] if len(norm(s)) >= 6}
    for s in para:
        if norm(s) in known:
            problems.append("예시 문구가 남음: " + s.strip()[:60])
        elif PLACEHOLDER.search(s):
            problems.append("빈자리 표시가 남음: " + s.strip()[:60])
        if re.search(r"\[(확인 필요|작성 예정|가정)", s):
            problems.append("미확인 표시가 남음: " + s.strip()[:60])
    if a.banned:
        # check_proposal.py 와 같은 파일: 한 줄에 정규식 하나. 낱말은 찍지 않는다
        pats = [x.strip() for x in Path(a.banned).read_text("utf-8-sig").splitlines() if x.strip() and not x.startswith("#")]
        for k, w in enumerate(pats, 1):
            if re.search(w, full) or re.search(w, norm(full)):
                problems.append("금칙어 패턴 %d번에 걸림" % k)
    print("반영 %d건, 그림 %d개 → %s" % (res.get("applied", 0), n, out))
    if not a.no_preview:
        preview(out)
    if problems:
        print("\n남은 문제 %d건" % len(problems))
        for s in dict.fromkeys(problems):
            print(" -", s)
        sys.exit(1)
    print("남은 문제 없음. 한글에서 열어 쪽수와 줄바꿈을 확인한다")


def cmd_read(a):
    out = Path(a.dir)
    out.mkdir(parents=True, exist_ok=True)
    for f in map(Path, a.files):
        t = out / (f.stem + ".md")
        if t.exists() and not a.force:
            print("건너뜀(이미 있음):", t)
            continue
        kordoc(f, "-o", t, "--silent")
        print(t)


def cmd_setup(_):
    if CLI.exists():
        cur = json.loads((CLI.parent.parent / "package.json").read_text("utf-8"))["version"]
        if cur == KORDOC_VERSION:
            print("이미 설치됨: kordoc", cur, TOOL_DIR)
            return
    npm = shutil.which("npm")
    if not npm:
        die("Node.js 20 이상이 필요하다")
    TOOL_DIR.mkdir(parents=True, exist_ok=True)
    (TOOL_DIR / "package.json").write_text('{"name":"kordoc-local","private":true}', "utf-8")
    r = subprocess.run([npm, "install", "kordoc@" + KORDOC_VERSION, "--save-exact", "--ignore-scripts", "--omit=optional",
                        "--registry", "https://registry.npmjs.org/"], cwd=TOOL_DIR)
    if r.returncode or not CLI.exists():
        die("설치 실패")
    print("설치함: kordoc", KORDOC_VERSION, TOOL_DIR)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("setup").set_defaults(f=cmd_setup)
    p = sp.add_parser("read"); p.add_argument("files", nargs="+"); p.add_argument("-d", "--dir", required=True)
    p.add_argument("--force", action="store_true"); p.set_defaults(f=cmd_read)
    p = sp.add_parser("prepare"); p.add_argument("form"); p.add_argument("-o", "--out", required=True)
    p.add_argument("--drop-before", help="이 글이 든 문단 앞을 모두 지운다 (작성 목차 쪽 등)")
    p.add_argument("--force", action="store_true"); p.set_defaults(f=cmd_prepare)
    p = sp.add_parser("fill"); p.add_argument("dir"); p.add_argument("-o", "--out", required=True)
    p.add_argument("--banned"); p.add_argument("--no-preview", action="store_true"); p.set_defaults(f=cmd_fill)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
