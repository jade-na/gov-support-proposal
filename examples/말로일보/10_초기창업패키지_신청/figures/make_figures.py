"""말로일보 사업계획서 그림. 예시용 가상 회사(여울솔루션)의 튜토리얼 자료.

실행: python -X utf8 make_figures.py  (이 폴더에 SVG·PNG 저장)
"""
import os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "gov-support-proposal" / "scripts"))
from figkit import Fig, render, N, T, A, R, G, L, GY, K

figs = []

# 1. 지금과 도입 후
f = Fig("before_after", 1000, 270)
f.flow(10, "지금", GY, [("작업", "기록 없이 진행"), ("퇴근 전", "종이 일보 25분"), ("다음 날", "엑셀 옮기기·누락")], hot=1, hot_color=R)
f.flow(142, "도입 후", T, [("작업", "공정마다 10초 말하기"), ("자동 정리", "항목 채움·되묻기"), ("관리자", "당일 화면·엑셀")], hot=1)
figs.append(f)

# 2. 제품 구성 (우리가 만드는 것 = 청록, 외부 서비스 = 회색)
f = Fig("product", 1000, 330)
f.box(10, 70, 230, 170, "작업자 앱", "누르고 말하기\n확인·수정\n안드로이드·iOS", T, center=True)
f.box(300, 30, 400, 110, "항목 추출 서버", "말 → 일보 항목, 되묻기", T, center=True)
f.box(300, 170, 400, 110, "음성 인식 API (외부)", "현장 용어 사전 적용", GY, center=True)
f.box(760, 70, 230, 170, "관리자 웹", "일별·설비별 조회\n엑셀 내보내기", T, center=True)
f.line(240, 155, 298, 100)
f.line(240, 165, 298, 220)
f.line(500, 170, 500, 142)
f.line(700, 85, 758, 140)
f.rect(10, 300, 22, 22, T, rx=4); f.text(40, 318, "이 사업에서 개발", 18)
f.rect(230, 300, 22, 22, GY, rx=4); f.text(260, 318, "외부 서비스 이용", 18)
figs.append(f)

# 3. 앱 화면 시안 (예시 값)
f = Fig("screen", 1000, 420)
f.rect(40, 10, 260, 400, "#fff", K, rx=28, sw=4)
f.text(170, 52, "말로일보", 22, N, True, "middle")
f.rect(62, 70, 216, 150, L, rx=12)
f.text(76, 100, "설비  2호기", 18)
f.text(76, 130, "품목  브래킷", 18)
f.text(76, 160, "생산  340", 18)
f.text(76, 190, "불량  6 · 사유 ?", 18, R, True)
f.rect(62, 232, 216, 52, A, rx=12)
f.text(170, 264, "불량 사유를 말해 주세요", 17, K, True, "middle")
f.circle(170, 345, 46, T)
f.text(170, 352, "말하기", 20, "#fff", True, "middle")
f.text(350, 70, "① 말하기", 24, N, True)
f.text(350, 102, "\"2호기 브래킷 340개, 불량 6개\"", 20)
f.text(350, 170, "② 항목 자동 채움", 24, N, True)
f.text(350, 202, "설비·품목·수량·불량·비가동", 20)
f.text(350, 270, "③ 빠진 항목 되묻기", 24, N, True)
f.text(350, 302, "불량 사유가 비면 바로 질문", 20)
f.text(350, 380, "화면 시안, 값은 예시", 18, GY)
figs.append(f)

# 3-2. 목표시장 (사업장 수). 막대 길이는 비율과 다르다
f = Fig("market", 1000, 300)
rows = [("전체 시장", "공장 보유 중소·중견 제조기업", "163,273곳", GY, 980),
        ("진입 가능 시장", "소기업 중 스마트공장 미도입", "31,753곳", N, 700),
        ("1차 목표", "2029년 말 누적 유료 사업장", "200곳", T, 450)]
for i, (name, desc, n, c, w) in enumerate(rows):
    y = 10 + i * 92
    f.rect(10, y, w, 80, c)
    f.text(30, y + 34, name, 22, "#fff", True)
    f.text(30, y + 64, desc, 18, "#fff")
    f.text(w - 10, y + 50, n, 26, "#fff", True, "end")
f.text(990, 290, "막대 길이는 비율과 다름", 16, GY, anchor="end")
figs.append(f)

# 4. 매출 계획 (단위: 백만 원) — 00_사실대장 매출 계산과 같아야 한다
f = Fig("sales", 1000, 340)
f.stacked_bars(["2027년", "2028년", "2029년"],
               [("구독", T, [28.8, 108, 261]), ("설치·교육", A, [14, 30, 55])], unit="백만 원")
figs.append(f)

# 5. 로드맵
f = Fig("roadmap", 1000, 250)
steps = [("2026.4 ~ 2027.1", "협약기간", "정식판, 파일럿 3곳\n유료 전환 2곳", T),
         ("2027", "경남 확산", "누적 30곳\n전시회·지역 협회", N),
         ("2028", "영남·충청", "누적 90곳\n시드 투자", N),
         ("2029", "전국·다국어", "누적 200곳\n외국인 작업자 음성", N)]
w = 230
for i, (when, title, body, c) in enumerate(steps):
    x = 10 + i * (w + 20)
    f.text(x + w / 2, 30, when, 20, GY, True, "middle")
    f.box(x, 45, w, 190, title, body, c if i == 0 else L, center=True, size=22)
    if i < 3:
        f.line(x + w + 1, 140, x + w + 19, 140)
figs.append(f)

if __name__ == "__main__":
    render(figs, str(HERE), sheet=str(HERE / "_모아보기.png"))
