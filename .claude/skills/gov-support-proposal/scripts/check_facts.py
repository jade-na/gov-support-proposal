"""사실 대장 점검: 대장에 적은 값이 각 문서에 그대로 있는지, 근거가 빠지지 않았는지 본다.

사용: python -X utf8 check_facts.py <사실대장.md> [--root 폴더]

대장은 머리글에 '항목, 값, 유형, 근거, 쓰는 곳' 이 있는 md 표다 (references/facts.md).
종료 코드: 0 정상 / 1 어긋남 있음 / 2 읽기 실패
"""
import argparse, re, sys
from pathlib import Path

NEED = ["항목", "값", "유형", "근거", "쓰는 곳"]
KINDS = {"사실", "전망", "가정", "가설", "목표"}


def cells(line):
    return [re.sub(r"\*\*|`", "", c).strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def norm(s):
    return re.sub(r"[\s,*`]", "", s)


def found(value, text):
    """숫자로 시작하거나 끝나는 값은 더 큰 숫자의 일부로 잡지 않는다 (27대 ≠ 127대)"""
    v = norm(value)
    return re.search(("(?<![\\d.])" if v[:1].isdigit() else "") + re.escape(v) + ("(?![\\d.]\\d|\\d)" if v[-1:].isdigit() else ""), text)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("ledger")
    a.add_argument("--root", help="'쓰는 곳' 경로의 기준 폴더 (없으면 대장이 있는 폴더)")
    o = a.parse_args()
    path = Path(o.ledger)
    if not path.exists():
        print("파일이 없다:", path), sys.exit(2)
    root = Path(o.root) if o.root else path.parent
    lines = path.read_text("utf-8-sig").splitlines()
    bad, n, texts = [], 0, {}
    head = None
    for i, l in enumerate(lines, 1):
        if not l.lstrip().startswith("|"):
            head = None
            continue
        c = cells(l)
        if head is None:
            head = c if all(k in c for k in NEED) else []
            continue
        if not head or re.fullmatch(r"[\s:|-]+", l):
            continue
        if len(c) != len(head):
            bad.append((i, "표의 칸 수가 머리글과 다름"))
            continue
        r = dict(zip(head, c))
        n += 1
        name = r["항목"]
        if r["유형"] not in KINDS:
            bad.append((i, f"{name}: 유형은 {'·'.join(sorted(KINDS))} 가운데 하나"))
        if r["근거"] in ("", "-", "—") or "확인 필요" in r["근거"]:
            bad.append((i, f"{name}: 근거가 없음"))
        for f in filter(None, (x.strip() for x in re.split(r"<br>|;", r["쓰는 곳"]))):
            p = root / f
            if f not in texts:
                texts[f] = norm(p.read_text("utf-8-sig")) if p.is_file() else None
                if texts[f] is None:
                    bad.append((i, f"파일이 없음: {f}"))
            if texts[f] is not None and not any(found(v, texts[f]) for v in r["값"].split(" / ")):
                bad.append((i, f"{name}: '{r['값']}' 이(가) {f} 에 없음"))
    if not n:
        print("대장 표를 찾지 못했다. 머리글:", ", ".join(NEED)), sys.exit(2)
    print(f"■ {path.name}  항목 {n}개, 문서 {len(texts)}개, 문제 {len(bad)}건")
    for i, m in bad:
        print(f"    {i}줄  {m}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
