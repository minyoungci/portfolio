# CLAUDE.md — Minyoung KIM Portfolio

퍼스널 브랜딩·아카이브용 포트폴리오 사이트. 영문 골격(섹션명·메타·라벨) + 국문 본문.
이 문서의 독자는 둘이다. **포트폴리오 매니저**(콘텐츠를 넣는 사람)는 1·2절, **개발자**(코드를 바꾸는 사람)는 1·3절을 본다.
사실이 코드와 어긋나면 코드가 정본이고, 이 문서를 고친다. (마지막 대조: 2026-12-15, 심사 중 원고 4편과 논문 연구 노트(`content/papers/`) 반영)

---

## 1. 공통

### 1-1. 한눈에 보기

| 항목 | 값 |
|------|----|
| 스택 | Next.js 16 (App Router, dev·build 모두 Turbopack), React 19, TypeScript, Tailwind CSS v4 (`@theme` in CSS, config 파일 없음). 첫 방문 오프닝은 Blender로 미리 렌더한 영상(3D 런타임 없음), 아코디언은 CSS grid |
| 폰트 | Fraunces(디스플레이 세리프) · Inter(라틴 UI) · Pretendard(한글, unicode-range 분할) · JetBrains Mono(메타). 전부 npm 패키지에서 셀프 호스팅(`next/font/local`, Google 요청 없음) |
| 테마 | 다크 하나("밤의 연구실"). 첫 화면이 오프닝 영상 속 모니터 화면이기도 해서 OS 라이트 설정을 따르지 않는다 |
| 데이터 | `data/*.json` + 얇은 `.ts` 래퍼(`raw as Type`). DB·런타임 검증 없음. **빌드 시 번들에 구워지므로 배포 후 바꾸려면 재배포** |
| 콘텐츠 편집 | JSON 직접 편집, 또는 `/admin` (Projects · Papers · Research · Piece 탭만) |
| 배포 | Vercel. `master` push → 프로덕션, 다른 브랜치 push → 프리뷰 URL. 정적 export 아님 |
| 로컬 | `npm run dev` (3000). 워크트리에서는 `.claude/launch.json`이 3005로 띄움(`.claude/`는 gitignore) |

### 1-2. 문서 지도

| 파일 | 역할 |
|------|------|
| `PROFILE-INTAKE.md` | 콘텐츠 입력 시트. 여기 답을 `data/*.json`으로 옮긴다. 12절이 확정된 정보 구조 |
| `docs/design-audit.md` | 1~5절은 이전 디자인(흑백 편집형)의 기록, 6절이 현재 레퍼런스 리디자인. 현재 수치는 6절과 코드만 믿는다 |
| `SPEC.md` | 최초 명세(2026-02). 비목표에 admin·static export·로그인/인증이 있으나 셋 다 뒤집힘. 참고용 |
| `DEPLOY.md` | Vercel 최초 연결·도메인 절차. 2026-09에 브랜치(`master`)·env·`next.config.ts`로 갱신 |
| `SCRATCHPAD.md` | 작업 로그. 세션 끝에 손으로 갱신. 2026-02 기록의 `.claude/commands/*`, `docs/design-system.md` 등은 현재 없다 |
| `README.md` | create-next-app 보일러플레이트 그대로 (정리 대상) |
| `SKILL.md` (루트) | 논문 첨삭용 개인 스킬 파일. 이 사이트와 무관하니 읽거나 고치지 않는다 |

### 1-3. 홈 구조 (한 번만 이해하면 되는 규칙)

- 첫 방문(데스크톱)에는 **오프닝**이 먼저 나온다: 밤의 연구실 책상 → 클릭·스크롤·Enter → 모니터 안으로 들어가며 홈 첫 화면으로 이어진다. 7일 안에 다시 오면, 화면이 작거나(900×520 미만) 모션 줄이기·데이터 절약이 켜져 있거나, `#섹션` 주소로 들어오면 건너뛴다. Skip·Esc로 언제든 끝나고, 푸터의 `Replay opening`(`/?opening`)으로 다시 볼 수 있다. 자세한 건 3-9.
- 홈 첫 화면(HERO): 이름(세리프) → 역할(`tagline`) + 자격 줄(`position · affiliation`) → 한 줄 정체성(국문) → 근거 줄(게재 논문 수·제1/공동제1저자 수·수상. `papers.json`·`awards.json`에서 계산하고 Publications로 연결) → 버튼. 오른쪽에 섹션 목차(Index, 항목 수), 아래에 지역과 현재 시각. **이 화면이 영상 속 모니터에 그대로 비친다.** 히어로를 크게 바꾸면 오프닝을 다시 렌더해야 이어짐이 맞는다(3-9). 마지막 렌더는 2026-12-15 저녁(심사 중 원고 4편이 들어가 목차가 Publications 14인 히어로). 논문 수 같은 숫자만 바뀌는 정도는 다시 렌더하지 않아도 마지막 페이드가 덮는다.
- 섹션 순서: Publications & Awards → Projects → Research → Post → About → Contact. **근거(논문·수상)를 히어로 바로 뒤에 둔다.** 각 섹션 머리는 번호(01…) + 세리프 제목 + 오른쪽 한 줄 설명. Publications는 수상 카드 + 상태별(Published / Under review / Preprints) 목록(연도 내림차순, 같은 해 안에서는 제1·공동제1저자 먼저, 저자 목록에서 본인 이름 굵게), Projects는 2열 카드, Research는 펼치는 행, Post는 날짜·제목·요약·태그 행.
- **`/lab`**: 연구 밖의 작업. `projects.json`에서 `lab: true`인 프로젝트(개인 도구)와 Piece(3열 타일 + 라이트박스)가 여기 있고 홈·nav·목차에는 없다. 푸터의 `Lab` 링크로만 들어간다. 이 프로젝트들의 상세 페이지는 "← Lab"으로 돌아가고 이전/다음도 lab 안에서만 움직인다.
- **표시 여부·nav·번호의 정본은 `lib/sections.ts`의 `ORDER`.** 데이터가 빈 섹션(Publications·Projects·Research·Post)은 페이지·nav·목차에서 함께 사라지고 번호가 당겨진다. About·Contact는 항상 보인다.
- 항목 순서는 각 JSON 배열의 순서(논문만 상태별로 묶은 뒤 연도 내림차순). 썸네일 없는 프로젝트는 번호·분류·제목이 적힌 "인덱스 카드"로 나온다. `id`·`featured`는 화면에 쓰지 않는다.

---

## 2. 포트폴리오 매니저 가이드

### 2-1. 무엇을 어디에

| 콘텐츠 | 파일 | 편집 | 반영되는 곳 |
|--------|------|------|-------------|
| 이름·태그라인·과정·소속·한 줄 정체성·bio·링크·Contact 문구 | `data/profile.json` | JSON | hero, About, `/about`, Contact, 상단 nav 워드마크, 페이지 제목·메타·OG |
| 학력·경력·연구비·수상·장학·활동 | `data/timeline.json` | JSON | About(홈), `/about` |
| 프로젝트 | `data/projects.json` | admin 또는 JSON | 홈 Projects(`lab: true`면 `/lab`), `/projects/[slug]` |
| 글 | `data/posts.json` + `content/posts/<slug>.md` | JSON + md | 홈 Post 행(`cover`가 썸네일), `/posts/[slug]` |
| 시각 작업 | `data/pieces.json` (+ 업로드) | admin 또는 JSON | `/lab`의 Piece 타일 + 라이트박스 |
| 연구 | `data/research.json` | admin 또는 JSON | Research 카드 (비면 숨김) |
| 논문 · 수상 | `data/papers.json`, `data/awards.json` (+ 선택: `content/papers/<slug>.md`) | papers는 admin 또는 JSON, awards는 JSON만, 연구 노트는 md | Publications & Awards 섹션 (둘 다 비면 숨김), `/papers/[slug]` |

필드 정의의 정본은 `types/index.ts`. JSON에 필드를 추가할 때는 타입부터 고친다.

### 2-2. 프로필 · 타임라인 (`profile.json`, `timeline.json`)

- `identity`: 직함이 아니라 하는 일. 10~15 단어(국문). `identityEn`은 보조 문장이면서 **검색·공유 미리보기 설명(meta/OG description)** 으로도 쓰인다. 비우면 화면에서 숨고 메타는 `identity`로 대체된다.
- `tagline`: 역할 한 줄(지금 "Medical AI Researcher — Brain MRI · Epidemiology"). hero 이름 바로 아래, 기본 `<title>`(`이름, tagline`), OG 이미지, `/about` 상단. `name`이 hero 제목과 nav 워드마크에 그대로 쓰인다. `nameLines`는 OG 이미지 줄바꿈에만 쓰인다.
- **OG 이미지(`app/opengraph-image.tsx`)는 내장 라틴 폰트만 쓴다.** `tagline`·`nameLines`·`email`에 한글을 넣지 않는다. 한글 이름은 `nameKo`(`/about`에만 표시).
- `bio[]`: 국문 문단 배열. 3문단(지금 / 왜 / 어디로) 권장. 홈 About과 `/about`에 같은 전체가 나온다(요약본 없음). `bioEn[]`(선택)은 영문 bio로 `/about`의 "In English" 블록에만 표시.
- `links[]`: `label`은 서로 다르게 한두 단어(칸이 좁아 `Scholar`처럼 짧게), `handle`이 화면 표기(raw URL 노출 금지), `mailto:` 외 링크는 새 탭.
- `position`(예: `Integrated M.S.–Ph.D. student`)과 `affiliation`(예: `Department of MetaBioHealth, Sungkyunkwan University`): hero의 자격 줄에 `·`로 이어져 역할 바로 아래 나온다. 학교·학과가 첫 화면에서 보여야 하므로 하단 소문구에 두지 않는다. `location`: hero 하단(현재 시각 옆)과 `/about` 상단. `contactTitle`·`contactLine`: Contact 섹션.
- 타임라인 `kind`: `career` · `education` · `grant` · `award` · `scholarship` · `activity`. 같은 kind끼리 묶여 이 순서로 나오고(라벨 Career / Education / Grants / Awards / Scholarships / Activities, 정본은 `components/AboutSection.tsx`), **kind 안에서는 연도로 정렬하지 않으니 최신 항목을 배열 앞에** 둔다. `year`는 문자열(`"2022–2024"`, `"2025–"`, 이 길이를 넘기지 않는다). `org`·`description` 선택.

### 2-3. 프로젝트 추가 (`projects.json`)

1. admin → Projects → `+ New`. 제목, 한 줄(subtitle), 연도(숫자, 비우면 0이 저장되니 항상 채운다), 카테고리(쉼표 구분), 스택(쉼표 구분), 설명, 썸네일, 링크(GitHub/Demo/Paper), featured. 연구와 무관한 개인 도구는 JSON에서 `"lab": true`를 넣어 `/lab`으로 보낸다(admin 폼에는 없지만 저장할 때 보존된다).
2. **slug는 최초 저장 때 제목에서 만들어지며 영문 소문자·숫자·하이픈만 남는다.** 한글 제목만 쓰면 slug가 비거나(`한글제목` → `""`) 하이픈만 남아(`한글 제목` → `-`) 링크가 깨지고 다른 항목과 겹친다. 영문 제목을 쓰거나 저장 후 JSON에서 `slug`를 직접 넣는다. 한 번 정해진 slug는 이후 admin 저장에서도 유지된다(제목을 바꿔도 URL이 안 끊긴다).
3. 썸네일: admin의 `파일 선택`으로 올린다. 이미지는 `public/uploads/`(경로 `/uploads/...`), 영상(mp4/webm/mov)은 R2로 올라가 URL이 들어간다. 직접 URL을 넣을 때 외부 이미지는 `next.config.ts`의 `images.remotePatterns`에 있는 호스트(unsplash, picsum, `*.r2.dev`)만 된다. 그 밖의 호스트는 페이지가 죽는다.
4. 썸네일은 홈 카드와 상세 상단 모두 16:10으로 잘린다. 가로형을 쓰고 핵심을 가운데 둔다. 썸네일이 없으면 번호·분류·제목이 적힌 인덱스 카드가 대신 나온다. 연구 프로젝트 3개(Cardiac Output·GBD·Brain MRI)의 썸네일은 사이트 토큰으로 새로 그린 그림이다(`tools/figures/project_thumbnails.py` → `public/images/projects/<슬러그>/thumb.webp`). 뇌는 MNI ICBM 2009c 평균 템플릿(nilearn 휠에 들어 있음), 세계지도는 Natural Earth, 파형은 합성 모양이라 참여자 자료가 없다. 고칠 때는 스크립트를 고쳐 다시 돌린다(입력 경로는 스크립트 머리말).
5. `description`은 마크다운이 아니라 **줄바꿈이 유지되는 일반 텍스트**. `category[0]`이 카드의 대표 분류이고 상세에서는 전체가 쉼표로 이어진다. `subtitle`은 카드 캡션과 상세 페이지 meta description에 쓰이니 한 문장으로. `featured`는 아직 화면에 쓰이지 않는다.
6. **연구의 근거 연결**: `relatedPapers`(papers.json의 slug 배열)와 `relatedPosts`(posts.json의 slug 배열)를 JSON으로 넣는다(admin 폼에는 없지만 저장할 때 보존된다). 프로젝트 상세에 **Publications**·**Writing** 목록으로, 홈 카드에 `4 papers`·`2 posts`로, 논문 상세에는 `Project` 행, 글 상세에는 `Part of` 줄로 거꾸로도 이어진다. 연결의 정본은 프로젝트 쪽 하나다(논문·글에는 아무것도 넣지 않는다). slug 오타는 화면에서 조용히 빠지고 dev·빌드 로그에 `[related]` 경고로만 남는다. 지금 연결: GBD Epidemiology ← GBD 자료를 쓴 논문 5편, Brain MRI Foundation Models & Morphometry(slug `brain-mri-foundation-model`) ← 심사 중 원고 4편과 MRI 글 2편.
7. `images[]`는 상세 페이지 맨 아래 **Screens 갤러리**로 나온다. 원소는 `{ "src": "/images/projects/<슬러그>/x.png", "caption": "..." }` 꼴이고 `caption`은 선택이다(이미지 아래 12px 회색 글씨). 파일은 `public/images/projects/<슬러그>/`에 넣는다 — admin 업로드(`public/uploads/`)와 달리 손으로 커밋하는 자리다. 본문 폭(672px)에 꽉 차게 나오니 가로형을 쓰고, `next/image`가 알아서 줄여 서빙한다(1280px PNG 800KB → 약 70KB).

### 2-4. 글(Post) 추가 (`posts.json` + `content/posts/*.md`)

1. `content/posts/<slug>.md`를 쓴다. slug는 자동 생성이 없다. 영문 소문자·숫자·하이픈으로 직접 정하고 **md 파일명과 대소문자까지 똑같이** 맞춘다(Vercel은 Linux라 구분한다). md만 있으면 목록에 안 뜨고, JSON만 있으면 상세가 404다.
2. 이미지는 `public/images/articles/<폴더>/`에 넣고 `/images/articles/...`로 참조한다. 본문 이미지는 본문 폭(최대 760px)에 꽉 차고 높이 제한이 없으니 가로형(폭 1500px 안팎)을 쓴다.
3. `data/posts.json`에 메타를 추가한다: `id`(고유 숫자), `slug`, `title`, `date`(`YYYY-MM-DD`), `summary`(상세 헤더와 meta description에 쓰임, 한 문장), `tags[]`(`tags[0]`이 목록 행의 대표 태그), `cover`(선택, 이미지만. 목록 썸네일과 상세 상단에 표시되고 없으면 제목 카드). `content`는 빈 문자열로 둔다(본문은 md에서 읽는다).
4. 렌더러는 자체 파서(`components/MarkdownArticle.tsx`)라 **지원 문법이 제한적**이다.
   - 제목: `#` → 대제목(h2, 상단 괘선), `##` → 소제목(h3), `###` → 라벨(h4). `####` 이상은 글자 그대로 보인다. 글 제목은 `posts.json`의 `title`이 h1로 나오므로 md 첫 줄에 다시 쓰지 않는다.
   - 블록: 문단, `> 인용`, `- 목록`, `1. 번호 목록`(`1)`도 가능), `---` 구분선, 한 줄 단독 `![캡션](src)`(alt가 캡션).
   - 인라인: `**굵게**`, `` `코드` ``, `[텍스트](url)`.
   - **미지원**: 코드 블록(```), 표, 중첩 목록, 기울임, `* ` 불릿, `***` 구분선, HTML 태그(글자로 노출). 문단 안의 줄바꿈은 공백으로 이어 붙으므로 문단을 나누려면 빈 줄을 넣는다.
5. admin에 Post 탭은 없다. 2-8의 순서로 커밋해서 배포한다.

### 2-5. Piece 추가 (`pieces.json`)

- admin → Piece → `+ New`: **이미지/영상 URL과 프롬프트가 둘 다 있어야 저장**된다(없으면 저장 버튼 비활성). `파일 선택`으로 이미지(→ `public/uploads/`)나 영상(→ R2)을 올리면 URL이 자동으로 채워진다. 제목 선택, 날짜는 `YYYY-MM`(검증 없음, 이번 달이 기본).
- 영상은 주소가 `.mp4`/`.webm`/`.mov`로 끝날 때만 영상으로 재생된다. 확장자가 없는 주소는 이미지로 취급돼 깨진다.
- 모든 피스가 `/lab`의 Piece 타일에 오르고, 누르면 라이트박스에서 원본과 프롬프트를 본다. `featured`는 현재 쓰이지 않는다(admin 저장 시 기존 값은 보존).

### 2-6. Publications & Awards · Research 추가 (`papers.json`, `awards.json`, `research.json`)

- Papers: admin → Papers → `+ New`. `authors`는 한 줄 문자열(예: `Kim M., Lee S.`), `journal`, `year`(숫자), `abstract`(선택), 링크 arXiv/PDF/DOI(선택). 목록에는 제목·국문 병기·`authors — journal, note`가 보이고(본인 이름은 `profile.name`과 정확히 같을 때 굵게), 누르면 `/papers/[slug]`로 간다.
- 논문의 선택 필드는 JSON으로만 넣는다(admin 폼에 없다): `titleKo`(국문 병기), `status`(`published` 기본 · `in-press` 게재 확정·온라인 전 · `preprint` · `under-review`), `role`(`first` · `co-first` · `contributing` → 배지 First author / Co-first author / Co-author, 앞 둘만 강조. 동등기여 제1저자는 저자 순서가 1번이어도 `co-first`), `note`(권·호·쪽 또는 투고일). 묶음은 In press → Published → Under review → Preprints 순이다. 히어로의 "동료평가 논문"과 머리말의 "제1·공동제1저자"는 **동료평가를 통과한 논문(published + in-press)만** 센다(`lib/papers.ts`의 `isPeerReviewed`). in-press 논문은 DOI가 아직 열리지 않으므로(doi.org 404) 온라인 게재 후 `links.doi`를 넣고 `status`를 `published`로 바꾼다.
- 논문 첫 면 캡처는 쓰지 않는다(2026-12-15 삭제). 출판사 지면에는 공저자 이메일·전화번호가 찍혀 있다. 근거는 DOI 링크로 둔다.
- **연구 노트(선택)**: `content/papers/<slug>.md`가 있으면 논문 상세의 Summary 아래에 그대로 나온다(파일 이름이 slug와 같아야 한다). 지금은 심사 중 4편에 있다. 구성은 `# Question`(또는 Problem) → `# Approach` → `# Results` → `# Limits`, 문법은 글과 같은 자체 파서(2-4). 그림은 `public/images/papers/<slug>/`에 두고 한 줄 `![캡션](src)`로 넣는다. 본문 글은 680px 칸이지만 그림은 페이지 폭(최대 912px)으로 넓어지고, 누르면 원본이 새 탭에서 열린다. 그림은 가로 1600px 안팎으로 줄여 넣는다.
- **그림 규칙**: 참여자 개인의 MRI(와 그로부터 계산한 지도)가 들어간 그림은 올리지 않는다. 구조도에 들어 있으면 그 칸을 회색 자리표시로 바꾸고 캡션에 적는다(ChronoDisMorph 그림 1). 원고 숫자로 새로 그린 결과 그림은 `tools/figures/paper_charts.py`로 다시 만든다(숫자가 바뀌면 이 파일을 고쳐 `python tools/figures/paper_charts.py`).
- **이중맹검 심사 중인 원고**(지금 2편): 실제 제목·학회명·원고 그림을 올리지 않는다. `title`은 내용을 설명하는 다른 문장, `journal`은 `Conference (double-blind review)`, `note`에 "제목·학회는 심사가 끝난 뒤 공개"를 적고 연구 노트 첫머리에 같은 안내를 둔다. 결과가 나오면 실제 제목·학회로 바꾸고 안내를 지운다. `authors`는 비워 둔다(익명 원고라 저자 목록이 없다).
- 비공개 국내 코호트는 기관명을 쓰지 않고 "국내 코호트", "국내 기억클리닉 코호트"로 적는다.
- 논문마다 `slug`가 필요하다(`/papers/[slug]`). admin으로 추가하면 제목에서 영문 소문자·숫자·하이픈만 남겨 만들고, 한글만 있는 제목이면 `paper-<id>`로 대체된다. 한 번 정해진 slug는 이후 저장에서도 유지된다.
- Awards: `data/awards.json`을 직접 편집한다(admin 탭 없음). `title`(과제명) `titleEn` `event`(대회) `organizer` `year` `prize`(상격) `team` `role` `description` `metrics[]`(`label`·`value`·`note` — 2열 격자 숫자 카드). Awards가 섹션 맨 위에 온다.
- 이 섹션은 About 타임라인의 `award` 항목과 별개다. 타임라인은 한 줄 CV 요약, 이 섹션이 상세 기록이다.
- Research: admin → Research → `+ New`. `status`는 `ongoing` / `completed` 둘 중 하나(그 외 값은 completed로 표시). `tags[]`는 제목 아래 칩, `description`은 펼쳐야 보인다.
- 항목이 하나라도 생기면 섹션과 nav 항목이 자동으로 나타난다.

### 2-7. admin 사용

- 홈 우하단의 옅은 `⌗` 버튼 → `/admin` → 세션이 없으면 `/admin/login`으로 이동 → 비밀번호 입력. 탭: Projects · Papers · Research · Piece. 우측 `로그아웃`으로 세션 종료.
- 인증은 서버에서 한다(`lib/adminAuth.ts`). 비밀번호는 환경 변수 `ADMIN_PASSWORD`(12자 이상), 세션은 `ADMIN_SESSION_SECRET`(16자 이상, 32자 권장)과 비밀번호에서 파생한 키로 서명한 httpOnly 쿠키(8시간). `/admin` 페이지와 저장·업로드 API 모두 쿠키를 검증하고, **두 변수 중 하나라도 없거나 짧으면 로그인이 503으로 막힌다**(Vercel과 `.env.local` 양쪽에 넣어야 한다).
- **Vercel에서 환경 변수를 바꾸면 재배포해야 반영된다**(코드 수정은 불필요). 비밀번호를 바꾸고 재배포하면 이미 발급된 세션도 모두 무효가 된다. 로그아웃은 브라우저 쿠키만 지우므로, 세션이 새어 나갔다고 의심되면 비밀번호나 시크릿을 바꾸고 재배포한다. 외부 링크(메일·슬랙)로 `/admin`을 열면 로그인 화면이 잠깐 보였다가 유효한 세션이면 자동으로 들어간다.
- Vercel에 배포된 사이트에서 저장 = 목록 전체를 GitHub `master`에 커밋(`[admin] update <type>`) → 프로덕션 자동 재배포(1~2분). **프리뷰 URL에서 저장해도 `master`(프로덕션)가 바뀐다.** 실험은 로컬(`npm run dev`, `data/*.json`에 직접 씀)에서만 한다.
- 저장은 페이지를 연 시점의 목록 전체를 통째로 다시 쓴다. 재배포가 끝나기 전에 admin을 새로고침하면 이전 목록이 보이고, 그 상태에서 다시 저장하면 직전 변경이 덮어써진다. 연속 편집은 새로고침 없이 한 화면에서 끝내거나 저장마다 재배포를 기다린다. JSON을 직접 고쳐 push한 직후도 마찬가지.
- 삭제는 확인 창 없이 즉시 저장되고, 업로드 파일(`public/uploads/`, R2)은 남는다. 안 쓰는 파일은 직접 지운다.
- 업로드 규칙: 확장자로만 판별(jpg/jpeg/png/gif/webp/avif, mp4/webm/mov). 파일명은 `<타임스탬프>-원본명`이 되고 한글·공백은 `_`로 바뀌니 영문 파일명을 쓴다. 용량 검사는 없지만 프로덕션은 Vercel 함수 한도(약 4.5MB)를 넘으면 실패한다. 프로덕션 이미지 업로드는 별도 커밋이라 재배포 전에는 `/uploads/...`가 404다(정상). 로컬에서 올린 파일은 `public/uploads/`에만 생기므로 JSON과 함께 커밋해야 한다.
- 저장·업로드가 `Error ✗`로 끝나면 원인은 화면에 안 나온다. 프로덕션이면 Vercel 환경 변수(`GITHUB_TOKEN`, 영상이면 `R2_*`), 로컬이면 `.env.local`부터 확인한다.

### 2-8. JSON 직접 편집 순서 (프로필·타임라인·글·featured)

1. JSON/md 편집. 배열 필드(`category` `stack` `images` `tags` `bio` `links`)는 비어도 `[]`, 프로젝트 `links`는 `{}`. 프로젝트·논문 `year`는 숫자, 날짜류는 문자열.
2. `npm run dev`로 홈·`/about`·해당 상세를 실제로 연다. 래퍼가 타입 캐스트만 하므로 필드 오타·누락은 `tsc`도 빌드도 못 잡고 화면에서만 빠진다. JSON 문법 오류 하나는 빌드 전체를 막는다(배포 실패 시 이전 버전이 그대로 남는다).
3. 새 파일(업로드 이미지 포함)까지 `git add`해서 `[DATA] ...`로 커밋, `master`에 push. 먼저 보고 싶으면 다른 브랜치에 push해 프리뷰 URL로 확인.

### 2-9. 작성 원칙

- 섹션명·메타·라벨은 영문, 본문은 국문. 혼용 문장에서 라틴 문자는 Inter(세리프 자리는 Fraunces), 한글은 Pretendard로 자동 페어링된다.
- 수치·연도는 있는 그대로. 없는 숫자를 만들지 않는다.
- 플레이스홀더는 `[대괄호]` 표기. 배포 전에 `[`가 남은 곳을 확인한다.

---

## 3. 개발자 가이드

### 3-1. 구조

```
app/
  layout.tsx             폰트(next/font/local), 메타, 오프닝 부트 스크립트(<head> 인라인), Navigation
  page.tsx               홈 조립: Opening + Hero + 섹션들. 번호·표시 여부는 lib/sections.ts, 렌더 순서는 이 파일의 JSX 순서
  about/page.tsx         프로필 상세 (profile + timeline, AboutSection의 groupTimeline 재사용)
  lab/page.tsx           연구 밖의 작업: lab 프로젝트(Tools) + Piece. 푸터 링크로만 들어온다
  projects/[slug]/       프로젝트 상세. 썸네일은 이미지/영상 분기
  posts/[slug]/          아티클. 본문은 fs로 content/posts/*.md 읽음
  papers/[slug]/         논문 상세. 기여·상태 배지, 서지 dl(+ 연결된 Project), 핵심 결과, 연구 노트(content/papers/*.md, 있으면), DOI, 이전/다음
  admin/                 자체 CMS. page.tsx(서버, 쿠키 검증·리다이렉트) → AdminClient(client, ssr:false) → AdminWrapper. login/은 로그인 폼
  api/admin/login|logout 세션 쿠키 발급·삭제 (lib/adminAuth.ts)
  api/save-content/      GET/POST data/{projects,papers,research,pieces}.json (세션 필수. VERCEL: GitHub 커밋 / 로컬: 파일 쓰기)
  api/upload/            이미지 → public/uploads (VERCEL: GitHub 커밋 / 로컬: 파일 쓰기), 영상 → R2 (환경 무관). 세션 필수
  opengraph-image.tsx    OG 이미지 (next/og, 내장 라틴 폰트)
  globals.css            토큰, 오프닝, 홈·상세 컴포넌트 스타일(@layer components), .article-body
  not-found.tsx          커스텀 404
  sitemap.ts, robots.ts  검색엔진용 (lib/site.ts의 siteUrl)
components/
  Hero, SectionHeading, ProjectsSection, PostsSection, PublicationsSection, PaperRow(논문 한 줄, 홈·프로젝트 상세 공용), Authors,
  AboutSection(TimelineGroup·groupTimeline export),
  ContactSection(+푸터), Button(Button·ButtonLink), PageTransition, MarkdownArticle, AdminAccess, Collapse   ← 서버
  Opening(방 오프닝), Navigation, LocalClock, PieceShelf(타일 + 라이트박스), ResearchSection, RevealObserver,
  CopyButton, ProjectVideo, ImageUploadButton, app/admin/*(page.tsx 제외)                                   ← 'use client'
data/        *.json + 래퍼 .ts. export 이름: projects · posts · pieces · papers · awards · researchItems(← research 아님) · profile · timeline
lib/         sections.ts(섹션 정본, homeProjects·labProjects) papers.ts(논문 라벨·정렬) related.ts(프로젝트↔논문·글 연결) opening.ts(오프닝 에셋·부트 스크립트) site.ts(siteUrl·이미지 판정·hasHangul) utils.ts(cn) adminAuth.ts adminFetch.ts github.ts r2.ts
types/index.ts   모든 데이터 타입 (Project Post Piece Paper ResearchItem Profile TimelineEntry)
content/posts/   글 본문 md          content/papers/  논문 연구 노트 md(선택)          public/uploads/  admin 업로드 이미지
public/images/articles/  글 이미지          public/images/projects/<슬러그>/  프로젝트 화면 캡처(Screens 갤러리)          public/images/papers/<slug>/  연구 노트 그림
public/opening/  오프닝 영상(1920·1280 intro/enter mp4)과 정지 화면(first·idle jpg)
tools/opening/   오프닝을 만드는 Blender 장면 스크립트·인코더·렌더 배치 (3-9)
tools/figures/   연구 노트의 결과 그림(paper_charts.py, 2-6)과 연구 프로젝트 썸네일(project_thumbnails.py, 2-3)을 그리는 스크립트
```

이름이 층마다 다르니 그대로 따른다: 홈 섹션 id·앵커는 `publications` `projects` `research` `post` `about` `contact`(Post 단수), `/lab`의 섹션 id는 `tools` `piece`, nav 라벨은 `Publications`인데 섹션 제목은 `Publications & Awards`, admin API `type`은 `projects` `papers` `research` `pieces`.

### 3-2. 데이터 흐름

- json → `data/*.ts`(`raw as Type`) → 서버 컴포넌트가 직접 import. 클라이언트 컴포넌트에는 직렬화 가능한 props만 넘긴다(`Navigation`은 `profile`을 직접 import하지만 정적 JSON이라 허용).
- JSON은 빌드 시 번들에 구워지고 `/projects/[slug]`·`/posts/[slug]`는 `generateStaticParams`로 정적 생성된다. 동적 라우트는 `/api/*`와 `/admin`뿐. 로컬 dev에서는 JSON 저장이 HMR로 즉시 반영된다.
- `lib/sections.ts`가 nav·히어로 목차·섹션 번호·표시 여부를 만든다. **홈 섹션을 추가·제거·재배열할 때는 세 곳을 함께 고친다**: ① `ORDER`(id·label·count·visible), ② `app/page.tsx`의 JSX 블록(순서 포함), ③ 섹션 컴포넌트의 `<section id="…">`(ORDER의 id와 같아야 nav 앵커·활성 표시·`scroll-margin`이 동작).
- 동적 라우트의 `params`는 Next 16에서 `Promise`다: `const { slug } = await params`. 시그니처가 틀리면 빌드의 타입 검증에서 실패한다.

### 3-3. 디자인 시스템 ("밤의 연구실", 2026-12)

> 2026-12-11 전면 개편. 이전 기록(코버플로우 선반, Liquid Glass 버튼)은 `docs/design-*.md`에 남아 있지만 현재 코드에는 없다. 3D 로봇·파티클 히어로 기록은 2026-12-15에 지웠다(git 기록에만 있음). 현재 규칙은 이 절과 코드가 정본이다.

- 컨셉: 밤의 연구실 책상, 그 위 모니터에 켜진 화면. 사이트는 그 화면이다. 따뜻한 검정 바탕, 종이색 글자, **스탠드 불빛 호박색(`--accent`) 하나**가 강조색. 달빛 파랑(`--moon`)은 상태 점(현재 시각, ongoing)에만.
- 토큰(`app/globals.css` `:root` → `@theme inline`): `--background --foreground --card --muted --muted-foreground --faint --border --border-strong --accent --moon --ring --shadow-card` → `bg-background` `text-foreground` `bg-card` `text-muted-foreground` `text-faint` `border-border` 등. **사이트 UI에서 색은 이 토큰만 쓴다**(admin 화면은 예외). 다크 하나라 라이트 세트는 없다.
- 타이포: 이름·섹션 제목·큰 문장은 Fraunces(`font-serif`, 얇은 330 안팎, 강조는 이탤릭). 항목 제목·본문은 Inter/Pretendard(`font-sans`, 제목 540~560). 번호·날짜·라벨·메타는 JetBrains Mono(`font-mono`, 11~12px, 대문자 라벨은 자간 0.06~0.14em). **한글은 세리프 자리에서도 Pretendard로 떨어진다** — 한글 제목(글·수상명)은 세리프 클래스를 쓰지 않는다. 데이터에서 오는 제목(상세 h1, 글의 `#` 대제목)은 `lib/site.ts`의 `hasHangul()`로 `.has-hangul`을 붙여 산세리프로 바꾼다. 화면 라벨(배지·dt·그룹명)은 영문으로 쓴다.
- 레이아웃: 컨테이너 `.site-container` = 최대 1320px, 좌우 여백 `--gutter`. 섹션 머리 `.section-head`(번호 · 제목 · 설명 3열, 위 괘선). 목록형 섹션은 7.5rem 날짜/연도 열 + 본문 열의 행. 카드는 모서리 10~14px, 괘선은 `inset box-shadow 1px var(--border)`.
- 컴포넌트 클래스는 전부 `globals.css`의 `@layer components`에 있다(`.hero-*` `.work-*` `.note-*` `.pub-*` `.award*` `.piece-*` `.lab-*` `.timeline-*` `.contact*`). Tailwind 유틸은 상세 페이지·admin처럼 국소적인 곳에 쓴다.
- 버튼: `components/Button.tsx`의 `Button`/`ButtonLink`(`variant`: 기본 테두리 · `solid` 종이색 · `quiet` 글자만). hover는 호박색.
- 모션: 오프닝(3-9), 섹션 스크롤 등장(`[data-reveal]` + `RevealObserver`, JS 전에는 숨기지 않음), 카드 이미지 hover 확대(1s), 페이지 페이드(`.page-enter`), 아코디언 CSS grid. **전부 `prefers-reduced-motion`을 존중한다.** 새 모션도 같은 규칙.
- **진입 애니메이션에 `animation-fill-mode: both`를 쓰지 않는다.** transform 키프레임이 남으면 그 요소가 `position: fixed` 자손(라이트박스)의 containing block이 된다. `backwards`를 쓴다.
- 배경: `body::before`의 호박색·파랑 radial 빛 + `body::after`의 SVG 노이즈(그레인, opacity 0.05). 그레인 층은 `pointer-events: none`이라 클릭을 막지 않는다.
- 이미지: `next/image`(`fill` + `sizes`)는 `lib/site.ts`의 `isOptimizableImage`가 허용하는 소스에만. 그 밖의 원격 URL·라이트박스는 `<img loading="lazy">` + `eslint-disable-next-line @next/next/no-img-element`. 영상 썸네일은 그리드에서 `thumbnailPoster`가 있으면 포스터만 보여준다.

### 3-4. 컨벤션

- 컴포넌트 파일 `PascalCase` + default export(보조 export는 named). 훅 `use*`, 유틸 `camelCase`, 페이지 `page.tsx`. props 타입은 `interface`.
- import 순서: React/Next → 외부 라이브러리 → 타입/데이터(`@/types` `@/data` `@/lib`) → 내부 컴포넌트(`@/components`).
- 서버 컴포넌트가 기본. `'use client'`는 상태·이벤트·framer-motion이 필요할 때만(목록은 3-1). `AboutSection`은 헬퍼를 export하므로 서버로 둔다.
- 데이터 필드 추가 순서: `types/index.ts` → JSON → 사용처 → admin 탭의 `EMPTY`·`fromX`·`toX`. `toX`는 `...existing`을 먼저 펼쳐 폼에 없는 필드를 보존한다(이 규칙을 깨면 admin 저장이 필드를 지운다).
- `id`는 고유 식별자로만 쓴다(admin이 `Date.now()`로 생성). 화면 번호는 항상 index에서 파생.
- 폰트는 `app/layout.tsx`의 `next/font/local`(npm `@fontsource-variable/*`의 woff2) + `pretendard` 패키지의 dynamic-subset CSS 하나뿐이다. `globals.css`는 `--sans --serif --mono` 스택을 `:root`에 두고 `@theme inline`이 `--font-sans/serif/mono`로 노출한다(`@theme inline` 변수는 CSS 변수로 출력되지 않으므로 일반 CSS에서는 `var(--serif)`처럼 `:root` 이름을 쓴다). 외부 폰트 CSS·Google 폰트를 쓰지 않는다(로컬·CI에서 빌드가 네트워크에 의존하지 않게). 새 토큰은 `:root`와 `@theme inline` 두 곳에 함께 넣는다.
- 절대 URL이 필요하면 `lib/site.ts`의 `siteUrl`을 쓴다(layout 메타, sitemap, robots가 공유).
- 커밋 접두사: `[FEAT]` `[FIX]` `[STYLE]` `[DATA]` `[DOCS]`. admin의 자동 커밋은 `[admin]`.

### 3-5. 환경 변수

| 이름 | 용도 |
|------|------|
| `ADMIN_PASSWORD`(12자 이상), `ADMIN_SESSION_SECRET`(16자 이상, 32자 임의 문자열 권장) | admin 로그인과 세션 쿠키 서명. 없거나 짧으면 admin 전체가 잠긴다. 바꾸면 재배포 필요 |
| `GITHUB_TOKEN`, `GITHUB_OWNER`(기본 `minyoungci`), `GITHUB_REPO`(기본 `portfolio`) | admin 저장·이미지 업로드를 GitHub Contents API로 커밋 |
| `R2_ACCOUNT_ID` `R2_BUCKET_NAME` `R2_PUBLIC_URL` `R2_ACCESS_KEY_ID` `R2_SECRET_ACCESS_KEY` | 영상 업로드 (Cloudflare R2). 로컬에서도 영상은 R2로 가므로 시험하려면 `.env.local`에 필요 |
| `NEXT_PUBLIC_SITE_URL` | 커스텀 도메인 연결 후 OG 절대 URL. 없으면 `VERCEL_PROJECT_PRODUCTION_URL`, 그것도 없으면 localhost |

GitHub 커밋 경로 판정은 `process.env.VERCEL` 유무(코드 이름은 `IS_PROD`지만 **프리뷰 배포에도 설정**된다). `putFile`은 브랜치를 지정하지 않으므로 커밋은 항상 기본 브랜치 `master`로 간다. `.env*`는 gitignore 대상. 로컬 admin을 쓰려면 `.env.local`에 최소 `ADMIN_PASSWORD`와 `ADMIN_SESSION_SECRET`이 있어야 한다.

### 3-6. 검증

```bash
npx next typegen && npx tsc --noEmit && npm run lint && npm run build
```

- 새 클론·새 워크트리에서는 `next-env.d.ts`가 `.next/types`를 참조하므로 `typegen`(또는 dev/build 1회) 뒤에 `tsc`를 돌려야 한다.
- `next build`는 타입 검사는 하지만 **ESLint는 돌리지 않는다.** lint 오류가 있어도 Vercel 배포는 성공하므로 로컬에서 반드시 돌린다. error로 실패하는 규칙: `react-hooks/rules-of-hooks`, React Compiler 계열(`set-state-in-effect` `refs` `immutability` `purity` `static-components` 등), `@next/next/no-html-link-for-pages`(내부 경로는 `next/link`). `no-img-element`·`exhaustive-deps`는 warning.
- UI 변경은 1440px과 375px에서 실제로 보고 끝낸다(브라우저 패널). dev 산출물은 `.next/dev/`라 dev 서버를 띄운 채 `build`를 돌려도 된다.

### 3-7. 하지 말 것

- `npx shadcn@latest init/add` — `globals.css`의 `@theme` 토큰을 oklch 세트로 덮어쓴다. shadcn 계열은 소스를 `components/ui/`에 직접 붙이고 `cn`은 `lib/utils.ts`.
- `next.config.ts`에 `output: 'export'`나 `webpack` 설정 추가 — API 라우트·OG 이미지·fs 읽기가 있어 정적 export가 성립하지 않고, Turbopack이 기본이다.
- 생성 파일 편집: `next-env.d.ts`, `.next/`, `*.tsbuildinfo`. `package-lock.json`은 npm 명령으로만.
- 사용자 확인 없는 `git checkout .` / `git stash` / `git clean` / `git reset --hard`.
- 프리뷰 URL의 admin에서 저장·업로드(→ 프로덕션 데이터가 바뀐다).

### 3-8. 알려진 이슈 · 남은 작업

- admin 로그인 시도 제한은 인스턴스 메모리 카운터라 서버리스에서는 느슨하다. 비밀번호를 충분히 길게 둔다.
- admin에 Profile · Timeline · Post 탭이 없다 → JSON 직접 편집(2-8).
- 마크다운 파서: 코드 블록·표 미지원.
- `README.md` 보일러플레이트.
- 심사 중 원고 4편(CMIG, NeuroImage, 이중맹검 학회 2편)은 결과가 나오면 `status`·제목·학회·DOI를 고친다(2-6). NeuroImage 원고는 저자 목록이 아직 비어 있다.
- 오프닝은 데스크톱 전용(16:9 영상). 모바일 세로 화면용 렌더는 아직 없다.
- admin 화면은 예전 밝은 스타일 클래스(`border-black` 등)를 그대로 쓴다. 다크 하나로 바뀐 뒤 대비를 아직 손보지 않았다.
- `public/uploads/1772027226814-grok_2.jpg`는 어디에서도 참조되지 않는 고아 파일.

### 3-9. 오프닝 (방 영상) 다시 만들기

오프닝은 실시간 3D가 아니라 Blender Cycles로 미리 렌더한 영상 두 개다. 브라우저는 영상과 정지 화면만 받는다.

- 흐름: `<head>`의 인라인 스크립트(`lib/opening.ts`의 `OPENING_BOOT_SCRIPT`)가 첫 페인트 전에 `<html data-opening="on">`을 붙일지 정한다 → CSS가 그 속성이 있을 때만 `.opening` 오버레이를 보여준다 → `components/Opening.tsx`가 `intro`(문 쪽에서 책상까지, 2.4초) 재생 → 대기(클릭·휠·Enter·↓·터치) → `enter`(모니터 속으로, 1.4초) → 0.7초 페이드로 실제 페이지가 드러난다. 영상이 4초 안에 시작하지 않거나 오류가 나면 바로 페이지로 넘어간다. 오버레이가 있는 동안 본문과 헤더는 `inert`.
- `enter`의 마지막 몇 프레임에는 히어로 스크린샷을 모니터 화면 모서리에 맞춰 원근 변환해 섞는다. 그래서 마지막 프레임은 1920×1080 히어로와 픽셀 단위로 같다. **히어로를 바꾸면 스크린샷 → 렌더 → 인코딩을 다시 한다.**
- 만드는 법(`tools/opening/`):
  1. 히어로 스크린샷: `npm run build && npx next start -p 3011` 후 1920×1080, `devicePixelRatio` 1로 `/`를 캡처해 `tools/opening/tex/screen_home.png`에 둔다. 헤드리스 Chrome 한 줄이면 된다(모션 줄이기 플래그가 오프닝을 건너뛰고 등장 애니메이션 없이 최종 상태를 찍는다): `chrome --headless=new --hide-scrollbars --force-device-scale-factor=1 --window-size=1920,1080 --force-prefers-reduced-motion --virtual-time-budget=10000 --screenshot=<파일> http://localhost:3011/`
  2. 렌더: `render_all.ps1`(Windows, Blender 4.5, GPU) 또는 `blender -b -P room.py -- --mode anim --range 1-72 ...`와 `--range 101-142 ...`. RTX 4080에서 1080p·256샘플·헤이즈 기준 프레임당 약 14초, 114프레임에 약 26분.
  3. 화면 모서리: `blender -b -P room.py -- --mode corners --res 1920 --screen tex/screen_home.png --out <dir>` → `corners.json`(기본 텍스처 `screen_placeholder.png`가 저장소에 없어서 `--screen`을 꼭 넘긴다. 카메라가 바뀌지 않으면 다시 만들 필요 없음). 렌더 프레임·`corners.json`은 커밋하지 않는다(저장소 밖 임시 폴더에 둔다).
  4. 인코딩: `python3 encode.py --frames <렌더 폴더> --corners <corners.json> --screen tex/screen_home.png --out public/opening` → H.264 mp4(1920·1280)와 `first.jpg`·`idle.jpg`.
- 장면은 전부 `room.py` 코드로 만든다(외부 에셋 없음). 조명·카메라 동선·재질을 바꿀 때는 `--mode still --frames 1,72,142`로 시안부터 본다.
