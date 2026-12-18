---
marp: true
lang: ko
size: 16:9
paginate: true
title: gov-support-proposal를 이용한 바이브 정부지원사업 제안서 작성
style: |
  section {
    font-family: "Pretendard", "Noto Sans KR", "Malgun Gothic", sans-serif;
    font-size: 26px;
    padding: 56px 72px;
    color: #1f2a37;
    background: #ffffff;
  }
  h1 { font-size: 44px; color: #0e3a5b; margin-bottom: 0.3em; }
  h2 { font-size: 34px; color: #0e3a5b; border-bottom: 3px solid #1f7a8c; padding-bottom: 8px; margin-bottom: 0.6em; }
  h3 { font-size: 26px; color: #1f7a8c; margin: 0.4em 0 0.2em; }
  strong { color: #0e3a5b; }
  code { background: #eef3f7; color: #0e3a5b; padding: 1px 6px; border-radius: 4px; font-size: 0.85em; }
  pre { background: #f4f7fa; border-left: 5px solid #1f7a8c; border-radius: 6px; font-size: 20px; }
  pre code { background: transparent; padding: 0; }
  table { font-size: 21px; border-collapse: collapse; }
  th { background: #0e3a5b; color: #fff; padding: 6px 12px; }
  td { padding: 5px 12px; border-bottom: 1px solid #d5dde5; }
  blockquote { border-left: 5px solid #e3a33b; background: #fff8ec; color: #5b4a2b; padding: 10px 18px; font-size: 22px; }
  section::after { color: #8a97a6; font-size: 16px; }
  .tag { position: absolute; top: 22px; right: 72px; font-size: 15px; color: #b5651d; background: #fff2e0; border: 1px solid #f0c48a; border-radius: 12px; padding: 2px 12px; }
  .say { background: #eef6f8; border: 2px solid #1f7a8c; border-radius: 10px; padding: 10px 18px; font-size: 22px; margin: 8px 0; }
  .say::before { content: "Code 탭에 입력 ▸ "; color: #1f7a8c; font-weight: 700; }
  .shot { border: 2px dashed #9aa9b8; border-radius: 10px; color: #6b7a8a; background: #f7f9fb; text-align: center; padding: 70px 20px; font-size: 22px; }
  .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }
  .small { font-size: 19px; color: #4b5a6a; }
  section.title { background: linear-gradient(135deg, #0e3a5b 0%, #1f7a8c 100%); color: #fff; justify-content: center; }
  section.title h1 { color: #fff; font-size: 50px; }
  section.title p { color: #d9eef2; }
  section.divider { background: #0e3a5b; color: #fff; justify-content: center; }
  section.divider h1 { color: #fff; }
  section.divider p { color: #cfe3ea; }
  section.divider strong, section.title strong { color: #ffffff; }
---

<!-- _class: title -->
<!-- _paginate: false -->

# gov-support-proposal를 이용한<br>바이브 정부지원사업 제안서 작성

Claude 데스크톱 앱(Code 탭)으로 공고 분석부터 공식 한글 양식까지

예시: 2026 초기창업패키지(일반형) × 가상 회사 '여울솔루션'의 '말로일보'

---

## 이런 분께

- 정부지원사업 사업계획서를 **처음 쓰거나**, 매번 양식과 씨름하는 대표·실무자
- 개발자가 아니어도 됩니다. **말로 시키고, 결과를 보고, 결정만** 합니다
- 사업계획서, R&D 연구개발계획서, 공급기업 신청서(AI 바우처, 스마트공장)

### 이 영상에서 끝까지 해 보는 것

공고문 넣기 → 자격 확인 → 초안 → 그림 → 점검·PDF → **모의 심사** → 고치기 → **공식 한글 양식(hwpx)**

> 예시 회사 **여울솔루션은 가상**입니다. 사업자·팀·매출·인터뷰는 지어낸 값이고, 시장·경쟁·특허는 출처가 있는 공개 자료입니다.

---

## '바이브 작성'이란

| 사람이 하는 일 | Claude가 하는 일 |
|---|---|
| 공고문과 자료를 넣는다 | 공고·양식 분석, 자격·사업비 규정 확인 |
| **결정한다**: 신청 주체, 금액, 가격, 채용, 목표 | 추천안을 만들고 물어본다 |
| 초안을 읽고 고칠 곳을 말한다 | 초안, 그림, 표, 점검, PDF |
| 한글에서 열어 확인하고 **직접 제출**한다 | 공식 양식에 채워 hwpx로 만든다 |

**원칙 두 가지**
1. 없는 사실은 쓰지 않는다 → 모르면 `[확인 필요]`, 추정은 `[가정]`
2. 숫자는 한 곳(사실 대장)에서 관리하고, 모든 문서가 같은 값을 쓴다

---

<!-- _class: divider -->

# 1부. 준비

설치 · 회사 지식베이스 · 아이템 폴더 · 공고문

---

## 준비물

| 무엇 | 왜 |
|---|---|
| **Claude 데스크톱 앱 → Code 탭** | 내 PC의 폴더와 프로그램으로 작업 |
| Python 3.10 이상 | 점검·PDF·양식 도구 |
| Node.js 20 이상 | 한글(hwp·hwpx) 변환 |
| pandoc, Chrome 또는 Edge | md → PDF, 그림 |

> 데스크톱 앱은 **Windows 환경 변수 PATH**에 있는 프로그램만 찾습니다. 새 PowerShell 창에서 `python`, `node`, `pandoc` 이 실행되는지 확인하고, PATH를 바꿨으면 앱을 다시 켭니다.

<p class="small">채팅·Cowork 화면은 클라우드에서 돌아서 내 PC의 스킬과 한글 도구를 쓰지 못합니다. <b>Code 탭</b>을 씁니다.</p>

---

## 설치: Code 탭에서 저장소를 열고 말로 설치

<div class="cols">
<div>

1. 저장소를 내려받습니다 (`git clone` 또는 ZIP)
2. Code 탭에서 **폴더 선택** → 저장소 폴더
3. 이렇게 입력합니다

<div class="say">이 저장소의 README대로 설치해 줘. 필요한 프로그램이 없으면 알려 줘.</div>

4. `/` 를 눌러 **gov-support-proposal** 이 보이면 끝

<p class="small">안 보이면 <code>python install.py --copy</code> 로 설치합니다.</p>

</div>
<div>

<video src="images/desktop-open-folder.mp4" poster="images/desktop-open-folder.png" autoplay loop muted playsinline style="width:100%;border:1px solid #d5dde5;border-radius:10px"></video>

<p class="small">Code 탭 → 메뉴 <b>파일 › 폴더 열기</b> → 저장소 폴더 선택</p>

</div>
</div>

---

## 회사 지식베이스: 회사 사실은 따로, 한 번만

<div class="say">회사 지식베이스를 만들어 줘. 영문 이름 yeoul, 회사 이름 여울솔루션. 사업자등록증명과 회사 소개서를 읽고 채워 줘.</div>

```
python install.py --new-kb yeoul --company "여울솔루션"
```

| 파일 | 내용 |
|---|---|
| `kb/01-company.md` | 사업자, 설립일, 소재지, 업종 |
| `kb/02-product-tech.md` · `03-team.md` | 제품·기술, 팀과 채용 계획 |
| `kb/04~06` · `programs.md` | 시장, 실적·증빙, 재무, 사업별 방침 |

- 모르는 칸은 `[확인 필요]` 로 남고, 확인되면 **날짜와 출처**를 함께 적습니다
- 회사 정보가 들어가므로 git으로 관리한다면 **비공개 저장소**에만 둡니다

---

## 아이템 폴더: 아이템 하나 = 폴더 하나

```
말로일보/
  README.md                  한 장 설명
  00_사실대장.md             숫자와 주장, 유형, 근거, 쓰는 곳
  01_아이템설명.md           기능, 사용 장면, 기술 구성
  02_경쟁제품_조사.md        03_시장분석_비즈니스모델.md
  04_특허_선행기술검토.md    05_고객인터뷰/    refs/
  10_초기창업패키지_신청/    ← 사업마다 하나
     00_신청전략.md  01_사업계획서.md  figures/  양식작업/  PDF  hwpx
```

- **위쪽은 어느 사업에 내든 같이 쓰는 자료**, `10_` 부터는 사업별 신청 폴더
- 회사 전체 사실은 지식베이스, **아이템에만 해당하는 조사**는 아이템 폴더

---

## 공고문은 `uploads/` 에

<div class="cols">
<div>

```
uploads/2026_초기창업패키지_일반형/
  (공고문) … 모집공고문.hwp / .pdf
  (별첨1) … 사업계획서 양식.hwp
  (별첨2) … 증빙서류 제출목록.hwp
  (별첨7) … 통합관리지침 제14차.hwp
```

- 탐색기에서 끌어다 놓기만 하면 됩니다
- `uploads/` 는 git에서 빠집니다

</div>
<div>

### 받은 파일 그대로

- hwp·hwpx·pdf 모두 읽습니다 (변환은 **이 PC 안에서만**)
- 공고문, **양식**, 지침을 함께 넣어야 비목·자부담 규정까지 확인합니다
- 지난해 공고밖에 없으면 그것으로 준비하고, 새 공고가 나오면 대조합니다

</div>
</div>

---

## 아이템 자료: 조사도 Claude와 함께

<div class="say">말로일보의 경쟁 제품과 시장 규모를 공개 자료로 조사해서 02, 03 문서로 써 줘. 숫자마다 출처를 달아 줘.</div>

| 문서 | 예시에서 나온 것 |
|---|---|
| `02_경쟁제품_조사` | 받아쓰기 앱, 현장 업무 앱·ERP, 소규모 MES **9개**, 공개 가격 |
| `03_시장분석_비즈니스모델` | 공장 보유 중소·중견 제조기업 **163,273곳** → 진입 가능 **31,753곳** |
| `04_특허_선행기술검토` | 공개 특허 **6건** 대비표, 출원 후보 |
| `05_고객인터뷰` | 질문지와 요약 (12명, **가상**) |

> 검색어에는 **일반 낱말**만 씁니다. 아이템의 핵심 아이디어를 외부 검색창에 넣지 않습니다 (출원 전 공개 방지).

---

<!-- _class: divider -->

# 2부. 실전 ①~⑨

한 단계마다 같은 순서: 입력한 말 → Claude가 한 일 → 결과

---

## ① 공고·양식 분석

<div class="say">uploads 의 2026 초기창업패키지 일반형 공고를 분석하고 신청 자격을 확인해 줘.</div>

<span class="tag">예시용 가상 회사</span>

| 확인 항목 | 결과 |
|---|---|
| 신청 주체 · 업력 | 법인, 설립 2025.03.10 → 업력 3년 이내 (2023.01.23 이후) **충족** |
| 유형 · 한도 | 일반형, 정부지원 최대 1억 원 (평균 0.5억 원) |
| 자부담 | 일반지역(창원) **25%** 이상: 현금 10% 이상, 현물 15% 이하 |
| 분량 · 블라인드 | 15쪽 내외, 성명·학교·직장명 마스킹 |
| 평가 · 마감 | 문제인식·실현가능성·성장전략·팀, 60점 미만 탈락 / 2.13(금) 16:00 |

결과는 `00_신청전략.md` 에 남습니다.

---

## ② 자료 수집과 대표의 결정

<div class="say">지식베이스와 아이템 폴더를 읽고, 내가 정해야 할 것만 추천안과 함께 물어 줘.</div>

<span class="tag">예시용 가상 회사</span>

<div class="cols">
<div>

**자료에 있는 것은 묻지 않습니다**

- 설립일, 팀, 매출, 인터뷰, 시장 숫자 → 지식베이스·아이템 폴더에서
- 숫자는 `00_사실대장.md` 에 **유형**(사실/전망/가정/목표)과 **근거**와 함께

</div>
<div>

**대표만 정할 수 있는 것만 묻습니다**

- 신청 금액: 정부 7,000만 원
- 가격: 월 15만 원, 설치 50만 원
- 채용: AI 엔지니어 '26.06
- 성과목표: 현장 정확도 90%

</div>
</div>

---

## ③ 뼈대와 한 줄 정의: 본문보다 먼저

<span class="tag">예시용 가상 회사</span>

**한 줄 정의**: 작업자 50명 미만 제조 사업장의 **작업일보 기록 부담**을 **말하면 칸이 채워지는 앱**으로 줄이는 서비스

| 기존 단점 | 말로일보의 해결 |
|---|---|
| **기록 시간**: 퇴근 전 하루 25분 | 공정마다 10초 말하기 |
| **비가동 누락**: 사유가 다음 날 사라짐 | 빠진 항목을 그 자리에서 되묻기 |
| **입력 부담**: 장갑·소음·작은 화면 | 버튼 하나로 말하기 |

- **같은 이름으로 짝**을 지어 문제 인식 → 기능 → 차별성 → 요약까지 관통
- 협약기간에 할 것 / 하지 않을 것, 평가 항목별 쪽수도 이때 정합니다

---

## ④ 본문 초안 v0.1

<div class="say">이 뼈대로 사업계획서 초안 v0.1을 써 줘.</div>

<span class="tag">예시용 가상 회사</span>

<div class="cols">
<div>

- 정본은 **`01_사업계획서.md` 하나**. 모든 수정은 여기서
- 쓰는 순서: 본문 표 → 설명 → 사업비·매출 → **요약은 맨 마지막**
- 매출은 **단가 × 수량**으로 풉니다
- 작성 메모는 본문이 아니라 끝의 **내부 메모**에

</div>
<div>

![w:520](images/draft-v0.1-pages-1.png)

</div>
</div>

---

## ⑤ 그림: 글만으로 채우지 않는다

<div class="say">계획서에 들어갈 그림을 만들어 줘.</div>

<span class="tag">예시용 가상 회사</span>

![h:430](images/figures-sheet.png)

<p class="small">그림을 만드는 스크립트(<code>figures/make_figures.py</code>)가 남아서, 숫자가 바뀌면 다시 그립니다.</p>

---

## ⑥ 점검과 PDF

<div class="say">점검 도구를 돌리고 PDF를 만들어 줘. 쪽 이미지도 확인해 줘.</div>

```
■ 01_사업계획서.md  본문 339줄, 그림 6개(캡션 기준), 합계 검산 7곳
  오류 0건
  경고 0건
■ 00_사실대장.md  항목 24개, 문서 6개, 문제 0건
  전체 13쪽, 본문 12쪽 (제한 15쪽: 충족)
```

- 합계, 그림 번호, 블라인드, 미확인 표시, 너무 긴 줄을 봅니다
- 사실 대장의 값이 **여러 문서에 똑같이** 있는지 봅니다
- 쪽 이미지를 **눈으로** 봅니다: v0.1에서 굵게 표시 깨짐 1곳, 그림 글자 겹침 1곳을 찾음

---

## ⑦ 모의 심사: 맥락 없는 새 심사위원 3명

<div class="say">심사위원 세 명으로 모의 심사를 해 줘.</div>

<span class="tag">예시용 가상 회사</span>

| 심사위원 | 가장 먼저 짚은 것 |
|---|---|
| 기술 | 정확도 81%는 **사무실** 녹음, 목표 90%는 **현장**. 출발점이 다르다 |
| 사업 | 반장이 편해지는데 돈은 대표가 낸다. **대표에게 얼마 이득**인가 |
| 정합성·규정 | 요금 상한 30명인데 파일럿 B사는 35명. 9월 파일럿, 매니저는 10월 합류 |

- 심사위원은 PDF만 봅니다. 전략 문서도 내부 메모도 모릅니다
- 지적은 **원문 인용과 쪽**이 있어야 하고, Claude가 인용이 실제로 있는지 확인합니다
- 사실이 틀린 지적은 원자료로 걸러 냅니다 (예: 전시회 참가비 비목)

---

## ⑧ 고치기: 고칠 것 / 자료가 필요한 것 / 고치지 않을 것

<div class="say">모의 심사에서 나온 것 중 고칠 것만 반영해서 v0.2로 만들어 줘. 숫자는 바꾸지 마.</div>

<span class="tag">예시용 가상 회사</span>

<div class="cols">
<div>

**v0.2에서 바뀐 것**
- 현장 기준값 측정('26.05)과 중간 목표 85%
- 사업장이 얻는 금액 표 (월 약 22만 원)
- 직접 개발 범위와 외부 API 원가
- 위험과 대응 표, 해지 반영 시 누적 수
- 요금 상한 30명 → 50명 (대표 결정)

</div>
<div>

**바꾸지 않은 것**
- 사업비 총액 9,400만 원과 비목별 금액
- 매출 계획, 성과목표 숫자

이전 판은 `_backup_20260202/` 에 둡니다. 숫자를 바꾸면 요약·본문·그림·사실 대장을 함께 고칩니다.

</div>
</div>

---

## ⑨-1 제출용 PDF: 표시가 남아 있으면 만들지 않는다

<span class="tag">예시용 가상 회사</span>

```
python -X utf8 build_pdf.py 01_사업계획서.md -o 말로일보_사업계획서_제출용.pdf --submit
```

<div class="cols">
<div>

- **내부 메모**를 빼고 만듭니다
- `[확인 필요]` `[작성 예정]` `[가정]` 이나 금칙어가 남아 있으면 **멈춥니다**
- `[가정]` 은 근거를 찾아 지우거나 "자체 추정"이라고 문장으로 밝힙니다

</div>
<div>

![w:520](images/submit-pages-1.png)

</div>
</div>

---

## ⑨-2 공식 한글 양식에 채우기

<div class="say">공식 양식(별첨1)에 채워서 hwpx로 만들어 줘.</div>

<span class="tag">예시용 가상 회사</span>

<div class="cols">
<div>

1. `prepare`: 파란 안내 상자와 작성 예시를 지운 빈 양식과 `양식_작성.md`
2. Claude가 정본 내용으로 `양식_작성.md` 를 채움 (선택 칸은 ■)
3. `fill`: 양식의 표·글꼴·여백을 그대로 두고 글, 표, 그림을 넣음
4. 남은 문제와 미리보기를 확인

<p class="small">한컴오피스 없이 이 PC 안에서 변환합니다. 새 글이 많으면 장마다 나눠 채웁니다.</p>

</div>
<div>

![w:520](images/hwpx-preview-1.png)

</div>
</div>

---

<!-- _class: divider -->

# 3부. 원칙과 내 아이템에 적용하기

---

## 숫자는 이렇게 잡는다

| 표시 | 뜻 | 제출 전에 |
|---|---|---|
| `[확인 필요]` | 아직 모르는 사실 | 확인해서 채운다 |
| `[가정]` | 추정한 숫자 (계산식을 함께 남김) | 근거를 찾거나 "자체 추정"으로 밝힌다 |
| `[작성 예정: 승낙서]` | 서면이 없는 합의 | 서류를 받거나 "협의 중"으로 쓴다 |

`00_사실대장.md` 한 줄의 모양

| 항목 | 값 | 유형 | 근거 | 쓰는 곳 |
|---|---|---|---|---|
| 진입 가능 시장 | 31,753곳 | 가정 | 163,273 × 27.2% × (1 − 28.5%) | 사업계획서, 03_시장분석 |

---

## 사람이 꼭 해야 하는 일

- **결정**: 신청 주체, 금액, 가격, 채용, 성과목표, 협력사와의 권리 관계
- **사실 확인**: 매출·인력·특허·계약은 증빙으로 확인한 것만
- **한글에서 열어 확인**: 쪽수, 줄바꿈, 표가 쪽을 넘는 자리 (미리보기 쪽수는 추정)
- **제출**: K-Startup 입력과 제출, 서명·직인

> 공고문: "사업계획서 등을 **타인이 대신 작성하여 제출하는 경우**, 작성자(대필자)와 신청자 등 관련자 전원이 사기 또는 업무방해죄 등으로 처벌될 수 있습니다."
> 이 도구는 **대표 본인이 쓰는 일을 돕는** 도구입니다. 내용과 결정은 대표 본인의 것이어야 합니다.

---

## 흔한 실수

| 실수 | 이렇게 |
|---|---|
| 지난해 공고 기준으로 한도·자부담을 씀 | 그해 공고와 양식에서 다시 확인 |
| 구두 합의를 "확보"로 씀 | 서면이 없으면 "협의 중" |
| 블라인드인데 그림 속에 회사·학교 이름 | 본문과 **그림**을 모두 확인 |
| 숫자 한 곳만 고침 | 요약·본문·그림·사실 대장을 함께 |
| 쪽수가 넘쳐 글자를 줄임 | 글자 크기는 그대로, 내용을 줄임 |
| 고치기 전에 백업 안 함 | `_backup_<날짜>/` 에 판 번호를 붙여 보관 |

---

## 결과물 둘러보기: `examples/말로일보`

<span class="tag">예시용 가상 회사</span>

<div class="cols">
<div>

| 단계 | 파일 |
|---|---|
| ①②③ | `00_신청전략.md` |
| ④ | `01_사업계획서.md` (v0.2) |
| ⑤ | `figures/` |
| ⑥ | `…_초안_v0.1.pdf`, `v0.2.pdf` |
| ⑦ | `11_모의심사_결과.md` |
| ⑨ | `…_제출용.pdf`, `…사업계획서.hwpx` |

</div>
<div>

![w:520](images/submit-pages-2.png)

</div>
</div>

---

## 내 아이템에 적용하는 순서

1. Code 탭에서 저장소 폴더 열기 → **"README대로 설치해 줘"**
2. **"회사 지식베이스를 만들어 줘"** → 사업자등록증명, 회사 소개서, 이전 계획서 주기
3. **"내 아이템 폴더를 만들어 줘"** → 아이템 설명, 인터뷰, 조사 자료 넣기
4. 공고문·양식·지침을 `uploads/` 에
5. **"공고를 분석하고 자격을 확인해 줘"** → ①부터 차례로
6. v0.1 → 모의 심사 → v0.2 … → 제출용 PDF → 공식 양식 hwpx
7. 한글에서 열어 확인하고 **직접 제출**

<p class="small">마감 전날까지 끝내는 일정으로 시작하세요. 예시 일정: 공고 분석 1일, 초안 2~3일, 심사·수정 2일, 양식 1일.</p>

---

## 저장소와 라이선스

- 저장소: **gov-support-proposal** (MIT 라이선스)
- 포함: 계획서 스킬, 점검·PDF·그림·한글 양식 도구, 회사 지식베이스 빈 틀, 이 예시
- 회사 정보는 저장소에 없습니다. 각 회사가 **자기 지식베이스**를 따로 만듭니다
- 참고한 오픈소스와 고지는 `THIRD_PARTY_NOTICES.md`

---

<!-- _class: title -->
<!-- _paginate: false -->

# 감사합니다

질문과 개선 제안은 저장소의 이슈로 남겨 주세요

<p class="small">예시의 여울솔루션과 그 사업자·팀·매출·인터뷰는 가상입니다. 시장·경쟁·특허 정보는 출처가 있는 공개 자료입니다.</p>
