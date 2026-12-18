"""이 저장소의 스킬을 모든 프로젝트에서 쓰도록 ~/.claude/skills 에 설치한다.

  python install.py                           스킬 전부를 연결 (저장소를 고치면 바로 반영)
  python install.py --copy                    연결 대신 복사 (저장소가 없어도 동작)
  python install.py --check                   설치 상태와 필요한 프로그램 확인
  python install.py --uninstall               연결 해제 (저장소 원본은 그대로)

회사 지식베이스 (회사 정보는 이 저장소에 두지 않고 따로 관리한다):
  python install.py --new-kb acme --company "에이크미"   빈 지식베이스 acme-kb 를 저장소 옆에 만들고 연결
  python install.py --new-kb acme --company "에이크미" --kb-dir D:\\kb   만들 위치 지정
  python install.py --link-kb D:\\git\\acme-kb          이미 있는 지식베이스 폴더를 연결
  python install.py --unlink-kb acme-kb               지식베이스 연결만 해제 (폴더는 그대로)

같은 이름의 폴더가 이미 있으면 지우지 않고 ~/.claude/skills-backup/ 으로 옮긴다.
"""
import argparse, importlib.util, os, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / ".claude" / "skills"
KB_TEMPLATE = ROOT / "templates" / "company-kb"
MARK = ".installed-from"   # --copy 로 설치한 폴더 표시


def is_link(p):
    """심볼릭 링크 또는 윈도우 정션"""
    if p.is_symlink():
        return True
    try:
        os.readlink(p)
        return True
    except (OSError, ValueError):
        return False


def same(p, src):
    return p.exists() and os.path.samefile(p, src)


def unlink(p):
    os.unlink(p) if p.is_symlink() else os.rmdir(p)   # 정션은 rmdir 로 연결만 지워진다


def link(src, dst):
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(src), str(dst))
    else:
        dst.symlink_to(src, target_is_directory=True)


def backup(p):
    """설치 자리에 있던 폴더를 지우지 않고 skills-backup 으로 옮긴다. 끊긴 연결은 그냥 지운다."""
    if is_link(p) and not p.exists():
        unlink(p)
        print("끊긴 연결을 지움:", p.name)
    elif is_link(p):
        sys.exit(f"{p} 는 다른 곳을 가리키는 연결이다. 확인하고 직접 지운 뒤 다시 실행한다")
    elif p.exists():
        b = p.parent.parent / "skills-backup" / f"{p.name}-{time.strftime('%Y%m%d-%H%M%S')}"
        b.parent.mkdir(exist_ok=True)
        shutil.move(str(p), b)
        print("기존 폴더를 옮김:", b)


def skill_name(folder):
    m = re.search(r"^name:\s*(\S+)", (folder / "SKILL.md").read_text("utf-8"), re.M)
    return m.group(1) if m else None


def link_kb(folder, dest):
    folder = Path(folder).expanduser().resolve()
    if not (folder / "SKILL.md").is_file():
        sys.exit(f"{folder} 에 SKILL.md 가 없다. 지식베이스 스킬 폴더를 지정한다")
    name = skill_name(folder)
    if not name or not name.endswith("-kb"):
        sys.exit(f"SKILL.md 의 name 이 '-kb' 로 끝나야 계획서 스킬이 찾는다 (지금: {name})")
    dest.mkdir(parents=True, exist_ok=True)
    p = dest / name
    if is_link(p) and same(p, folder):
        print("이미 연결됨:", name)
        return
    backup(p)
    link(folder, p)
    print(f"지식베이스 연결: {name} -> {folder}")


def new_kb(slug, company, where, dest):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
        sys.exit("이름은 영문 소문자, 숫자, - 만 쓴다 (예: acme)")
    name = slug if slug.endswith("-kb") else slug + "-kb"
    folder = (Path(where).expanduser() if where else ROOT.parent).resolve() / name
    if folder.exists():
        sys.exit(f"{folder} 가 이미 있다. 연결만 하려면 --link-kb {folder}")
    shutil.copytree(KB_TEMPLATE, folder)
    for f in folder.rglob("*.md"):
        f.write_text(f.read_text("utf-8").replace("{{KB_NAME}}", name).replace("{{COMPANY}}", company or slug), "utf-8")
    print("지식베이스를 만듦:", folder)
    inside = shutil.which("git") and subprocess.run(["git", "-C", str(folder.parent), "rev-parse"], capture_output=True).returncode == 0
    if shutil.which("git") and not inside:
        subprocess.run(["git", "init", "-q", str(folder)], check=False)
        print("  git 저장소로 만들었다. 회사 정보가 있으니 원격에 올린다면 비공개 저장소로만 올린다")
    link_kb(folder, dest)


def unlink_kb(name, dest):
    p = dest / name
    if not is_link(p):
        sys.exit(f"{p} 는 연결이 아니다. 복사본이나 다른 폴더는 직접 확인한다")
    unlink(p)
    print("지식베이스 연결 해제:", name, "(원본 폴더는 그대로)")


def check(dest, names):
    ok = True
    for n in names:
        p = dest / n
        state = "연결됨" if is_link(p) and same(p, SRC / n) else "복사본" if (p / MARK).exists() else "다른 폴더가 있음" if p.exists() else "없음"
        ok &= state in ("연결됨", "복사본")
        print(f"  {n}: {state}")
    kbs = sorted(p for p in dest.glob("*-kb") if is_link(p) or (p / "SKILL.md").exists()) if dest.exists() else []
    for p in kbs:
        if is_link(p) and not p.exists():
            ok = False
            print(f"  {p.name}: 연결이 끊김 (python install.py --link-kb <새 위치>)")
        else:
            print(f"  {p.name}: 회사 지식베이스" + (f" -> {p.resolve()}" if is_link(p) else ""))
    if not kbs:
        print("  회사 지식베이스 없음: python install.py --new-kb <영문이름> --company <회사이름>")
    for m, pip in (("lxml", "lxml"), ("PIL", "Pillow"), ("pymupdf", "pymupdf")):
        if not importlib.util.find_spec(m):
            ok = False
            print(f"  파이썬 패키지 없음: pip install {pip}")
    for exe, why in (("node", "한글 양식 채우기 (20 이상)"), ("pandoc", "PDF 만들기")):
        if not shutil.which(exe):
            ok = False
            print(f"  프로그램 없음: {exe} - {why}")
    return ok


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--only", nargs="+", metavar="스킬")
    a.add_argument("--dest", default=str(Path.home() / ".claude" / "skills"), help="설치할 위치")
    g = a.add_mutually_exclusive_group()
    for f in ("--copy", "--check", "--uninstall"):
        g.add_argument(f, action="store_true")
    g.add_argument("--new-kb", metavar="영문이름", help="빈 회사 지식베이스를 만들고 연결")
    g.add_argument("--link-kb", metavar="폴더", help="이미 있는 회사 지식베이스를 연결")
    g.add_argument("--unlink-kb", metavar="이름", help="회사 지식베이스 연결 해제 (예: acme-kb)")
    a.add_argument("--company", help="--new-kb 와 함께: 문서에 쓸 회사 이름")
    a.add_argument("--kb-dir", help="--new-kb 와 함께: 만들 위치 (기본: 이 저장소 옆)")
    o = a.parse_args()
    if o.new_kb or o.link_kb or o.unlink_kb:
        dest = Path(o.dest)
        if o.new_kb:
            new_kb(o.new_kb, o.company, o.kb_dir, dest)
        elif o.link_kb:
            link_kb(o.link_kb, dest)
        else:
            unlink_kb(o.unlink_kb, dest)
        return
    allnames = sorted(p.parent.name for p in SRC.glob("*/SKILL.md"))
    names = o.only or allnames
    if set(names) - set(allnames):
        sys.exit("없는 스킬: " + ", ".join(sorted(set(names) - set(allnames))))
    dest = Path(o.dest)
    if dest.resolve() == SRC:
        sys.exit("저장소 자신에는 설치할 수 없다")
    if not o.check:
        dest.mkdir(parents=True, exist_ok=True)
        for n in names:
            p = dest / n
            ours = is_link(p) and same(p, SRC / n)
            if o.uninstall:
                if ours:
                    unlink(p), print("연결 해제:", n)
                elif (p / MARK).exists() and not is_link(p):
                    shutil.rmtree(p), print("복사본 삭제:", n)
                continue
            if ours and not o.copy:
                continue
            if ours:
                unlink(p)
            else:
                backup(p)
            if o.copy:
                shutil.copytree(SRC / n, p, ignore=shutil.ignore_patterns("__pycache__"))
                (p / MARK).write_text(str(SRC / n), "utf-8")
            else:
                link(SRC / n, p)
            print("설치:", n)
    if not o.uninstall and not check(dest, names):
        sys.exit(1)


if __name__ == "__main__":
    main()
