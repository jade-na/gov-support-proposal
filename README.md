# 정부지원사업 제안서 시스템

사업계획서와 연구개발계획서를 공고 분석부터 공식 한글 양식까지 만드는 Claude Code 스킬 모음입니다.

이 저장소에는 회사 정보가 없습니다. 회사 사실은 각 회사가 따로 만드는 **회사 지식베이스**(`<회사>-kb` 스킬)에 두고, 계획서 스킬이 그것을 찾아 읽습니다.

## 튜토리얼

**「gov-support-proposal를 이용한 바이브 정부지원사업 제안서 작성」**: 2026 초기창업패키지 공고로 가상 회사의 사업계획서를 처음부터 공식 한글 양식까지 만드는 과정입니다.

### 소개 영상 (6분 46초)

공고문에서 한글 양식까지 어떤 순서로 만들어지는지 설명합니다.

<a href="https://youtu.be/a-0MNran2tY"><img src="docs/tutorial/images/youtube-video.jpg" alt="튜토리얼 영상: 사업계획서, 이제 말로 씁니다 (YouTube에서 보기)" width="720"></a>

### 따라 하기 실습 영상 (10분 27초)

내려받기와 설치부터 공고문 분석, 초안, 모의 심사, 공식 한글 양식까지 16단계를 실제 화면으로 따라 합니다. 단계별 바로 가기와 복사해서 쓰는 입력문은 유튜브 영상 설명에 있습니다.

<a href="https://youtu.be/qKPsPd4Me5c"><img src="docs/tutorial/images/youtube-practice.jpg" alt="실습 영상: 사업계획서 따라 하기 실습 (YouTube에서 보기)" width="720"></a>

### 자료

- 발표자료: [웹에서 보기](https://jade-na.github.io/gov-support-proposal/tutorial/slides.html) (화면 녹화가 움직임) · [PDF](docs/tutorial/slides.pdf) · 원본 [slides.md](docs/tutorial/slides.md) (Marp)
- 완성 예시: [examples/말로일보](examples/말로일보/), 예시 회사 지식베이스 [examples/yeoul-kb](examples/yeoul-kb/)

> 예시의 회사(여울솔루션)는 가상입니다. 사업자·팀·매출·인터뷰는 지어낸 값이고, 시장·경쟁·특허 정보는 출처가 있는 공개 자료입니다.

## 구성

| 위치 | 내용 | 회사 정보 |
|---|---|:-:|
| `.claude/skills/gov-support-proposal/` | 작성 방법, 템플릿, 점검 도구, 한글 양식 채우기 | 없음 |
| `templates/company-kb/` | 회사 지식베이스의 빈 틀: 사업자, 제품, 팀, 시장, 실적, 재무, 사업별 방침 | 없음 |
| `install.py` | 모든 프로젝트에서 쓰도록 설치, 회사 지식베이스 만들기·연결 | |
| `uploads/` | 받은 공고문과 양식 (git 제외) | |
| `examples/` | 가상 회사로 만든 완성 예시 | 가상 |
| `docs/tutorial/` | 발표자료와 녹화 가이드 | |

계획서 정본은 여기에 두지 않고 아이템별 폴더에 둡니다.

## 설치

필요한 것: Python 3.10 이상, Node.js 20 이상, pandoc, Chrome 또는 Edge.

```
git clone <저장소 주소> gov-support-proposal
cd gov-support-proposal
pip install -r requirements.txt
python install.py
python -X utf8 .claude/skills/gov-support-proposal/scripts/hwpx_form.py setup
```

`install.py` 는 스킬을 복사하지 않고 **연결**합니다. `git pull` 하면 바로 새 내용이 적용됩니다. Claude Code는 새로 시작해야 스킬 목록을 다시 읽습니다.

### 회사 지식베이스 만들기

회사 사실(사업자, 제품, 팀, 실적, 재무)은 이 저장소 밖의 지식베이스에 둡니다. 처음 한 번 만듭니다.

```
python install.py --new-kb acme --company "에이크미"
```

저장소 옆에 `acme-kb` 폴더가 생기고 Claude Code에 연결됩니다. 빈칸은 `[확인 필요]` 로 되어 있습니다. Claude에게 "지식베이스를 채우자"고 하고 사업자등록증명, 이전 계획서, 회사 소개서를 주면 됩니다.

> 지식베이스에는 회사 정보가 들어갑니다. git으로 관리한다면 **비공개 저장소**에만 올립니다.

이미 만든 지식베이스가 있다면(다른 PC, 팀 공유 저장소) 연결만 합니다.

```
python install.py --link-kb D:\git\acme-kb
```

| 하고 싶은 일 | 명령 |
|---|---|
| 지식베이스 위치 지정 | `python install.py --new-kb acme --company "에이크미" --kb-dir D:\kb` |
| 저장소 없이 쓰도록 복사 | `python install.py --copy` |
| 지식베이스 연결만 해제 | `python install.py --unlink-kb acme-kb` |
| 상태 확인 | `python install.py --check` |
| 해제 | `python install.py --uninstall` |

### Claude 데스크톱 앱에서 쓰기

터미널 없이 **Claude 데스크톱 앱의 Code 탭**에서 쓸 수 있습니다. Code 탭은 이 PC에 설치한 스킬(`~/.claude/skills`)을 읽고 이 PC의 Python·Node로 도구를 실행합니다. 채팅·Cowork 화면은 클라우드에서 돌아서 이 스킬의 한글 양식 도구를 쓸 수 없습니다.

1. Code 탭에서 이 저장소 폴더를 엽니다.
2. "README대로 설치해 줘"라고 요청합니다.
3. `/` 를 눌러 `gov-support-proposal` 이 목록에 보이는지 확인합니다. 보이지 않으면 `python install.py --copy` 로 설치합니다.

데스크톱 앱은 Windows 환경 변수 PATH에 있는 프로그램만 찾습니다. 새 PowerShell 창에서 `python`, `node`, `pandoc` 이 실행되는지 확인하고, PATH를 바꿨으면 앱을 다시 켭니다.

## 쓰는 법

아이템마다 폴더 하나를 만듭니다. 위쪽에 어느 사업에 내든 함께 쓰는 자료를, 아래에 사업별 신청 폴더를 둡니다. [examples/말로일보](examples/말로일보/) 가 그 모양입니다.

```
<아이템>/
  README.md  00_사실대장.md  01_아이템설명.md  02_경쟁제품_조사.md
  03_시장분석_비즈니스모델.md  04_특허_선행기술검토.md  05_고객인터뷰/  refs/
  10_<사업명>_신청/   (00_신청전략.md, 01_사업계획서.md, figures/, 양식작업/, PDF, hwpx)
```

Claude Code(터미널 또는 데스크톱 Code 탭)에서 평소처럼 요청합니다.

- "디딤돌 공고문을 분석하고 자격을 확인해 줘"
- "이 계획서를 모의 심사해 줘"
- "공식 양식에 채워서 hwpx로 만들어 줘"
- "특허 출원번호가 나왔어. 지식베이스에 적어 줘"

## 고친 뒤 확인

```
python install.py --check
python -X utf8 .claude/skills/gov-support-proposal/scripts/check_proposal.py <계획서.md>
python -X utf8 .claude/skills/gov-support-proposal/scripts/check_facts.py <00_사실대장.md>
```

한글 양식 도구를 고쳤으면 창업형과 R&D형 공식 양식 하나씩으로 prepare와 fill을 다시 해 봅니다.

## 출처

참고한 오픈소스와 라이선스는 [sources.md](.claude/skills/gov-support-proposal/references/sources.md)에, 필요한 고지는 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)에 있습니다.

## 라이선스

[MIT](LICENSE)
