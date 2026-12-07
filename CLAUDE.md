# CLAUDE.md

공대남자(@kyd_zm) 캠핑 허브 — https://kydz.kr (GitHub Pages, main 브랜치 자동 배포).
과거 이력·상세 배경은 `docs/OPERATIONS_GUIDE.md`(노션 운영가이드 보관본, 일부 폐기). 이 파일과 다르면 **이 파일과 실제 코드가 기준**.

## 작업 일지 — 모든 대화 공용 (261031)

PC 대화들과 클라우드 대화는 서로 기억을 공유하지 않는다. **[docs/worklog.md](docs/worklog.md)가 그 사이의 다리** — 사용자가 따로 챙기지 않아도 되게 매번 지킨다.
- **읽기 — 대화마다 하루 한 번**: 그날 그 대화에서 처음 작업을 시작할 때 최신 main을 받고 `docs/worklog.md`의 '진행 중 · 넘겨줄 일'과 최근 기록(지난번 읽은 뒤의 것)을 읽는다. 같은 날 같은 대화에서는 다시 안 읽어도 된다. 내 작업과 겹치는 일(다른 대화가 맡은 것)이 있으면 사용자에게 먼저 말한다.
- **쓰기 — 작업 하나가 끝날 때마다**: 커밋이 있으면 같은 커밋에, 커밋 없이 끝난 작업(결정·확인·사용자 요청 처리)도 의미 있는 진행이면 일지만 커밋해서 한 줄(`- MM/DD HH:MM [어디] 한 일 — 남은 일`, KST, 최신이 위)을 남긴다. 끝낸 '넘겨줄 일'은 지우고 새로 생긴 건 넣는다. 단순 질문 답변은 안 적는다.
  - **'작업 하나' = 사용자가 맡긴 일 하나가 마무리된 순간** (주고받은 횟수와 상관없이 결과 하나면 한 줄). 기준: *"다른 대화가 이걸 모르면 헷갈리거나 같은 일을 또 할까?"* → 그렇다면 적는다.
  - 적는 것: 바뀐 것(커밋 생기는 일) · 다른 대화가 알아야 할 결정 · 앞으로에 영향을 주는 확인 결과. 여러 번 고친 일은 끝났을 때 한 번만(예: 타이틀 시안 여러 개 → '타이틀 확정' 한 줄).
  - 안 적는 것: 단순 질문·답, 아직 진행 중인 일(끝나거나 다른 대화로 넘길 때 적고, 넘길 땐 '넘겨줄 일'에).
- 공개 저장소라 토큰·쿠팡 링크·수익 숫자·예약 글 내용은 적지 않는다. 쓰레드·cupas 설정은 클라우드 대화가 맡는다(예약 작업이 거기서 돈다).

## 공통 기억 — 모든 대화 공용 (261117 사용자)

PC 코드가 관리하는 **드라이브 `☆CLAUDE/AI 공통 기억/공통기억.md`**(폴더 안 원본 + `받은함/`)가 모든 채팅창의 공통 기억이다. 클라우드 대화는 claude.ai 지침 칸이 늦게 반영될 수 있으니 직접 읽는다.
- **읽기**: 그날 처음 일할 때 작업 일지와 함께 `공통기억.md`를 읽고 '꼭 지킬 것'(돈·오래 걸리는 일은 허락 먼저, 사용자 말도 바로 반영 말고 의견 먼저 → '해' 받고, 원본 영상 안 건드림, 업로드·공개는 '확정' 뒤, 모르면 '확인 필요')을 따른다.
- **쓰기**: 원본은 PC 코드만 고친다. 클라우드 대화가 새로 알게 된 건 같은 폴더 `받은함/`에 메모만 남긴다(PC 코드가 합침).
- 예약 작업(자동 실행)은 되도록 새벽 03~06시에 잡는다(공통 기억 261116). 공개 시각에 맞춰야 하는 1회 작업은 예외.

## 예약 결과 방 — PC 예약 작업 전용 (사용자 261207)

**PC에서 도는 예약 작업**은 끝날 때 ① 원래대로 cupas `state/automations.json` last_run(note에 결과 한 줄)을 남기고 push한 뒤 ② **RemoteTrigger로 '📋 예약 결과' 방의 '예약 결과 받기'(trigger_id `trig_013JZrqwDYT1M7LBC71fdPkt`)를 부른다**(글은 안 실려도 됨 — 261207 PC 시험: 부르기는 되고 글이 실리는지는 불확실). 방이 깨어나면 automations.json에서 where 'pc'인 새 last_run을 직접 읽어 보여 준다. 클라우드 예약은 원래 클라우드 대화에 결과가 남으니 부르지 않음(사용자 '클라우드는 여기서 보면 돼, PC만 따로'). 부르기 도구가 없으면 ①만. 자비스(사용자 로컬 프로그램)는 같은 last_run 값을 읽어 말한다.

## 드라이브 Claude 폴더 — 모두 `☆CLAUDE` 안 (사용자 261118)

내 드라이브 `☆CLAUDE`(id `1zGwzot8N-m2AkSeCotarrN3AqFAVGwGh`)에 Claude가 쓰는 폴더를 모은다. **새 폴더·파일도 여기 안에 만들고 내 드라이브 맨 위(루트)에 만들지 않는다.** 예약 작업은 폴더 id로 찾으므로 옮겨도 그대로 동작.
- `AI 공통 기억`(1oniK0KBJNDjK6I1Q9XJkaRyG7KNHu7ip) — `공통기억.md` 원본 + `받은함/`(1rC4gTwFG2NIw-yVFUGEXxgHQWtM2ViUS). PC 동기화 경로는 `내 드라이브\☆CLAUDE\AI 공통 기억`
- `운영판 받은함 (Claude 대화)`(1mtVSK3u7k49fDYsDnC1-T9Tgf8DN4lKD) · `유튜브 소재함 (Claude 대화)`(18HviMUk5XroFfHO55_NCv9BjIlJ2LwWV) · `유튜브 리포트 (클라우드)`(1B6tCyAY8h4nuD69O_W17VyAinc61tGwe, 261124부터 날짜별 문서 안 만듦) · `기록 (Claude용)`(109Ah_bpjv6kUJYQIJUcnQH6MsipnysbK — 분야별 기록 파일 하나씩: `유튜브_기록.md`·`쓰레드_기록.md`…, 예약 작업이 통째로 다시 씀, 261124) · `노션 이전` · `공대남자 업로드 기록`

## 운영판 기록 — 모든 대화 공용 (261105 사용자)

운영판(`kydzm/board.html`, 데이터는 비공개 cupas `board/board.json`)은 DM·메일·사용자가 보내 준 정보에 더해 **Claude와 나눈 캠핑 관련 대화 전부**에서 나온 일정·할 일·협찬 변화·결정을 모은다.
- **Claude Code 대화(클라우드·PC)**: 대화 중 일정·할 일·협찬 변화·결정이 나오면 그 자리에서 cupas `board/board.json`에 넣는다 — `by: 'claude'`, `review: 'pending'`, `review_note`(무엇을 했는지 + 출처 '대화(PC)'/'대화(클라우드)'). 구조·단계·'뒤로 돌리지 않기' 규칙은 cupas CLAUDE.md '운영판'. 커밋 `board(chat): …`, 최신 main 위에 다시 얹어 사용자 변경을 덮지 않는다. cupas에 못 쓰는 상황이면 docs/worklog.md '넘겨줄 일'에 '[운영판]'으로 남긴다(업체명·금액은 쓰지 않고 'cupas 확인'만).
- **Claude 앱 일반 대화(저장소 없음)**: 구글 드라이브 `☆CLAUDE/운영판 받은함 (Claude 대화)`에 대화마다 새 파일 하나(형식은 폴더 안 '00_사용법', 261112부터 `[상태] 프로젝트 · 지금 상태 한 줄`·`[완료] 무엇 · 날짜 · 프로젝트`도 — 프로젝트 상태 줄·끝낸 일정 반영. 사용자 '모든 채팅창에서 이야기되는건 현황판에 반영되야지' → 계정 개인 설정에 넣어 모든 대화에 적용) → 하루 4번 메일·DM 확인이 읽어 운영판에 넣는다(읽은 파일은 cupas `state/chat_inbox_seen.json`).
- 공개 저장소(이곳)에는 할 일 내용·업체·금액을 쓰지 않는다.

## 아키텍처·데이터 흐름

- 빌드 단계 없는 정적 사이트. `index.html`(인라인 CSS/JS)을 직접 수정하고, 데이터는 런타임에 `data/{config,series,foods,items,camps}.json`을 fetch.
- **데이터 진실소스: admin(`kydz.kr/kydzm/`) → `data/*.json`·이미지가 main에 자동 커밋** (GitHub API).
  - `items.json` 장비(캠핑용품) · `foods.json` 음식(먹거리) · `series.json` 시리즈/EP · `camps.json` 캠핑장
  - `config.json` 사이트 문구·탭명·정렬(`foodsSort`/`itemsSort`)·장비 분류(`itemCats`) (성과 리포트는 261124부터 비공개 cupas `reports/` — 아래 insights.html)
  - `stats.json` 통계 Worker가 매시간 커밋 (`chore(stats): hourly sync`) — 손대지 않기
- admin 자동 커밋이 수시로 들어오므로 작업 전 항상 최신 main을 받고, 데이터 JSON은 필요한 필드만 최소 수정.
- 노션은 더 이상 진실소스가 아님. `_cache/sync_data.json`은 과거 노션 page_id 캐시(참고용).

## 페이지 구성

- `index.html` 메인 (`is-pc`/`is-mo` 클래스로 PC·모바일 레이아웃 분기)
- `camp.html` 캠핑장 상세 — 메인 캠핑장 카드에서 `camp.html?id=`로 연결됨 (사용 중). 정적 페이지 `/camps/{이름}/`와 **같은 필드·같은 순서**(맨 위 갤러리가 사진 섹션을 겸함). 장비·먹거리 카드는 `gear/slugs.json`·`foods/slugs.json`으로 상세 페이지에 연결. 로드 후 캠핑장별 설명·OG·JSON-LD를 채우고, 주소창을 `/camps/{이름}/`로 바꿔 복사·공유 시 정적 페이지 미리보기가 나오게 함(`camps/slugs.json`). 그래서 내부 링크는 `/`·`/#camps`처럼 절대 경로로 쓸 것.
- `collab.html` 협업 문의(공유 이미지 `images/refs/og-collab-*.jpg`) · `preview.html` 모바일 미리보기
- `v2.html`, `v3.html` 폐기된 실험 — 수정 대상 아님
- `conti/`, `kydzm/conti/` 릴스 콘티 · `prompts/` 프롬프트 모음
- 전체 운영 지도: 원본 `docs/pipeline.drawio`(draw.io, 페이지 3개: 전체 지도·콘텐츠 1건 흐름·홈페이지 연결 구조) — admin 🗺️ 운영 지도(`kydzm/pipeline.html`, draw.io 편집기 embed)에서 사용자가 GUI로 고치고 저장하면 커밋(261030). 설명·확인 메모는 `docs/pipeline.md`. 운영이 바뀌면 같이 고칠 것. 비공개 저장소는 '무엇을 하는지'까지만(토큰·쿠팡 링크·실적 숫자 금지)

## admin (kydzm/)

- `index.html` 콘텐츠 CRUD + 통계 대시보드 · `insights.html` 성과 분석(비공개 cupas `reports/{instagram,youtube,tiktok,threads,deals}.json`을 cupas 토큰으로 읽음 — 위 채널 칩, 카드는 채널마다 주 1회, 사용자 261124 '비공개 쪽으로 옮겨'·'카드는 주1회'. 예전 공개 `data/insights.json`은 지움, 숫자를 이 공개 저장소에 다시 넣지 말 것) · `deals.html` 딜 보드(위 '📈 규칙' = camping-search `docs/deal-tuning.md` 주간 규칙 개선 기록, 261109) · `conti.html` 콘티 보드
- `threads.html` 스레드 예약 게시 관리(쿠파스). 데이터는 **비공개 저장소 `kydxyz-git/cupas`**(글 `queue/YYYY-MM.json`·`items.json`·`config.json`) — 이 공개 저장소에 예약 글·쿠팡 링크를 넣지 말 것. cupas 전용 PAT를 localStorage `kydz_cupas_gh_token`에만 저장. Secret 암호화는 `kydzm/lib/sealedbox.js`(+`nacl-fast.min.js`)
- 대시보드 폰 가로 4장(오늘·할일·달력·캠핑딜 — '메뉴' 장은 261126에 뺌): '할일'은 `board.html?embed=1`(운영판 작은 화면, 꾹 눌러 끌기)을 iframe으로 — 저장 로직은 운영판 하나만.
- `board.html` 운영판(PC는 위 탭 없음 — 왼쪽 메뉴 운영판·올린 글 달력(`?tab=posts`)·자동화(`?tab=autos`)·연결(`?tab=conns`)이 각각 페이지, 주소 없으면 할 일, 261126 사용자 '페이지 분리해 각각'. 지난 일정·오늘·7일 안·30일 안 할 일 — 날짜로 자동, 261103부터 칸끼리 안 겹침(7일=내일~7일 뒤, 30일=8~30일 뒤), 날짜 지났는데 안 끝낸 건 '지난 일정' 빨간 칸. 반복·취소 + 받은함. 할 일·프로젝트 탭은 하나로 — 위 프로젝트 칩/추가 칸 프로젝트를 고르면 그 프로젝트 일만 + 방향·상태·결정 기록 패널. 매일·매주 반복은 추가 창에 바로. 받은함 칸 위 '🤖 확인 필요' = Claude가 만들거나 바꾼 것(review:'pending'), 사용자가 [확인] — 확인 필요가 새로 생기면 🔔 알림 켠 기기로 크롬 알림(`kydzm/push-sw.js` + cupas `board-notify.yml`, 261105 — 261124부터 push마다가 아니라 Worker v12가 7~23시 30분마다 새 '확인 필요'가 있을 때만 깨움, 알림 최대 30분 늦음: Actions 무료 시간 아끼려고). 예약 작업은 할 일로 만들지 않고 ⏰ 자동화 탭(cupas `state/automations.json`)에만 — GitHub·워커 예약이 실패하거나 제때 안 돌면 할 일 화면 맨 위에 ⚠️ 줄(사용자 261117 '문제가 생겼을 때만')). 데이터는 **비공개 cupas `board/board.json`** — 금액·협상 내용이라 이 공개 저장소에 두지 않음. cupas 토큰으로 읽고 씀, 비밀번호는 admin과 같은 해시. 저장은 op 목록을 최신본 위에 다시 적용(채팅 Claude도 같은 파일을 고침). **협찬(deals)도 여기** (261103, 노션 협찬관리대장 대신): 종류 광고·협찬·공구, 단계 제안 수신→회신대기·협상중→진행중→콘티 컨펌중→영상 컨펌중→업로드 예정→입금대기→종결(제품만 받는 협찬은 업로드하면 바로 종결, 🙋내 차례/⏳상대 차례 표시), 업로드 기한·업로드한 날·입금된 날. 프로젝트 '광고영상'을 고르면 그 건만. 할 일 탭 아래 '🤝 광고·협찬·공구'(폰 '협찬' 탭·대시보드 할일 장), 하루 4번 협업 메일 확인이 여기에 기록 — 구조는 cupas CLAUDE.md '운영판'.
- **공통 메뉴·색 (261126 사용자 '메뉴 흐름 통일·왼쪽 고정 메뉴·위에 대메뉴 > 소메뉴 > 소메뉴·디자인 통일·다크/일반 둘 다')**: 모든 관리 화면(대시보드 index 포함)이 `<link rel="stylesheet" href="lib/theme.css">` + `<script src="lib/nav.js">`를 `</head>` 바로 앞에 씀(camp-live는 밤 콘셉트라 theme 빼고 nav만). `nav.js` = 760px 이상은 왼쪽 고정 메뉴(항상, 사용자 '왼쪽 메뉴는 고정·위 줄은 보조'), 폰(760 미만)은 ☰로 왼쪽에서 밀려 나옴, 맨 위 '대메뉴 › 소메뉴 › (화면 탭)' 한 줄 — 칸 누르면 같은 단계 다른 것 고르기, 화면 탭은 `kydzNav.setSub([{key,label}], 지금, 고르면)`(인스타 화면이 씀), 예전 '← 관리자' 링크·버튼 자동 숨김, iframe·`?embed=1`에선 안 보임. **메뉴 바꾸면 nav.js MENU 한 곳** (대시보드 메뉴 카드·폰 '메뉴' 장은 261126 사용자 '왼쪽 메뉴 있으니 필요 없어'로 뺌 — 폰 가로 장은 오늘·할일·달력·캠핑딜 4장, 최근 바뀐 것은 오늘 장 아래). `theme.css` = 라이트·다크 색 한 벌(--bg --card --text --muted --line --soft --pri-bg/--pri-fg(검정 버튼·켜진 칩, 다크에선 반대) --brand --danger(-soft) --success --warning --info), 새 화면은 #fff·#1a1a1a 직접 쓰지 말고 이 색 이름으로. **틀(261126 사용자 '화면에 따라 메뉴가 왼쪽에 붙어 불편' → 1·2·4번)**: 메뉴+내용을 한 덩어리(최대 1440px)로 창 가운데, 내용 폭은 `.wrap`/`.container` 최대 1100px(운영판·운영 지도는 `<body class="kn-wide">`로 넓게). 각 화면의 제목 줄(`.topbar`)은 숨기고 그 버튼은 위 메뉴 줄 오른쪽으로 옮김(nav.js absorbTopbar) — 위 줄은 늘 고정이라 각 화면의 붙는 줄은 top 44px. 
- `mutuals.html` 📸 인스타(대시보드 'SNS 관리', 261126 — **기준은 전부 비공개 cupas `docs/instagram_rules.md`**, 바꾸면 그 문서부터. 띄워 두면 3분마다 조용히 새로 받음, 입력 중이면 건너뜀): 게시물 탭 = 🚶 오늘 다녀올 맞팔 → 🔄 대댓글 진행 중(= 자동 켠 게시물, 카드마다 [자동 멈추기] — 멈추면 줄에서도 뺌, [댓글 달기]·수정 저장하면 그 게시물 자동도 켜짐, 261126) → 🔴 답 필요(체크해서 [자동 시작] — 오래된 게시물도, `ctl.auto_media`) → ✅ 다 답함. ① 내 게시물 — 글마다 전체 댓글 수·맞팔 댓글 수·내 답 수, 누르면 맞팔 댓글 + 내 답글(직접·자동·소셜비즈 구분) + 대기 초안 수정·건너뛰기 ② 댓글 단 맞팔 — 위 🏆 자주 오는 맞팔(30일, 내 게시물 몇 개에 왔는지 TOP 10) + 7일 안 맞팔 댓글러를 날짜별로 묶은 작은 카드 ③ 한 달 조용한 맞팔 — 30일 동안 댓글 없는 맞팔(예전에 오던 사람 먼저, 맞팔 목록 `state/ig_mutuals.json` 기준) ④ 맞팔 후보(261126부터 맞팔 탭 맨 위, 없으면 숨김) — 맞팔 아닌데 30일 안 내 게시물 2개+에 댓글 단 사람(봇이 `others`에 쌓음). 🚶 오늘 다녀올 맞팔(261126부터 게시물 탭 진행 중 위) = 30일 안 나한테 온 맞팔 중 3일 안 새 글 올렸는데 아직 안 연 사람(봇이 공식 business_discovery로 30분마다 10명씩·한 사람 12시간마다 최근 글 읽음, 개인 계정은 안 됨), 누르면 그 글로. 계정 메모 ✎ → `state/ig_notes.json`. 게시물 상세는 아직 답 안 단 맞팔 댓글이 맨 위(빨간 테두리), 누르면 프로필 열림 + ✓(열어 봄 — 상대 계정에 댓글 달았는지는 API로 못 봄, 사용자 261126). 맨 위 자동 켜기/멈춤. 데이터는 비공개 cupas `state/ig_comments.json`(봇 `ig_comments.py`), 이 화면은 `state/ig_visits.json`·`state/ig_comments_ctl.json`만 씀. 계정 이름을 이 공개 저장소에 넣지 말 것
- `links.html` 🔗 링크 점검(왼쪽 메뉴 콘텐츠 관리 > 장비 아래, 사용자 261130 '링크 점검 볼 화면이 필요해'): 홈페이지 장비·먹거리 링크마다 세 점검을 합쳐 🔴 문제(깨짐·판매 종료 의심·품절·파트너스 코드 다름) / 🟠 확인 필요 / ⚪ 아직 확인 못 함 / 🟢 정상 — 공개 `data/link_check.json`(서버 점검) + 비공개 cupas `state/coupang_check.json`(쿠팡 검색)·`state/coupang_chrome_check.json`(PC 크롬). 점검 뒤에 링크를 바꾼 상품은 그 결과를 안 씀. 🟠·⚪ 카드의 [✓ 정상 확인](사용자 261130) = 직접 열어 보고 정상이면 비공개 cupas `state/link_confirmed.json`에 {at,url} — 같은 링크인 동안 🟢 '내가 직접 확인함', 링크 바꾸면 없어짐, 점검이 🔴를 내면 그대로 🔴, [확인 취소]로 되돌림. 화면이 쓰는 건 이 파일뿐, [수정]은 관리 화면 그 상품(`./#items/{번호}`). 운영판 할 일에 `link`(관리 화면 파일 이름)를 넣으면 '🔗 화면 열기'가 붙고 반복 다음 회차에도 따라감.
- `youtube.html` 📺 유튜브(대시보드 'SNS 관리', 261126 'AI 시말서 하나만'): 비공개 cupas `state/yt_stats.json`(+ 전날 `state/yt_stats/YYYY-MM-DD.json`, 매일 05:10 yt-report)·`board/board.json`(유튜브 프로젝트 14일 안 일정)을 cupas 토큰으로 읽기만 — 채널 요약(구독·전체 조회 전날 대비, 7일 조회·구독, 어제→오늘 쇼츠/롱폼), 날짜별 조회·구독 막대, 영상 카드(썸네일·조회+증가·평균 시청%·롱폼 0:30 남은 비율·구간 막대, 규칙 걸리면 빨강/주황 표시), 비공개·예약 따로, 드라이브 '유튜브_기록'·성과 분석 링크. 새 자동화 없음.
- `camp-live.html` 공대남자 캠핑사이트: 기본은 GitHub 커밋(공대남자)·Actions 실행(예약봇)을 1분마다 보여줌(쿠파스는 cupas 토큰 있을 때만), `?demo=1` 데모, `tools/camp-watch.js`로 열면 내 컴퓨터 Claude Code 작업. 비밀번호는 admin과 같은 해시(`PASSWORD_HASH`를 바꾸면 index·threads·insights·camp-live·board·mutuals.html 같이 변경), 한 번 들어가면 localStorage로 유지
- 대시보드 **🔥 오늘의 캠핑 딜 TOP 7**(콘텐츠 소재): 비공개 `kydxyz-git/camping-search`(딜 보드 수집, 하루 5번 07·11·15·18·22시 — 261117)의 어제·오늘 수집에서 브라우저가 골라 보여줌 — 최근 3일 글만(카페 글 번호로 판단), 수집 점수 + 할인율 + 진행 중 + 딜 보드 라벨(좋음/아님)로 배운 제목 단어 가중치, 라벨 아님·오래됨·잡담·지난 행사·품절·질문 글 제외, 같은 브랜드·품목은 하나. '📋 문구'는 인스타·스레드용 짧은 문구(제목·할인·카페 출처만, 지어내지 않음). Actions 시간 안 씀.
- **주간 리포트 팝업 (261130 사용자 '팝업창으로 띄워줘·확인완료 누르면 안 나오게·성과분석에서 쭉 볼 수 있게')**: `kydzm/lib/report-popup.js` — 대시보드(주소 해시 없을 때, embed 아님)를 열면 안 본 주 1회 카드(cupas reports/*.json, badgeType weekly, 14일 안)를 채널별로 넘겨 보는 팝업. [확인 완료]=다시 안 뜸(비공개 cupas `state/report_seen.json`에 id 저장 — 기기끼리 같이, 이 브라우저 localStorage에도), [나중에]=이번 접속 동안만 안 뜸, [자세히]=성과 분석 그 카드. 성과 분석 목록은 같은 기준으로 안 본 카드에 NEW, 열면 확인함. 숫자는 공개 저장소에 두지 않음.
- **성과 분석 메뉴 순서 (261126 사용자)**: 홈페이지 통계(`#stats`) · 쿠팡(`#coupang`) · 네이버(`#naver`) · 분석 카드(`insights.html`). `#naver` 🟢 네이버 = 홈페이지 장비·먹거리 카드의 네이버 링크(naver.me·브랜드 커넥트·스마트스토어) **클릭만**(네이버는 판매·수익 API 없음 — 금액은 브랜드 커넥트 관리자) — 통계 Worker `/stats`의 daily[날짜].clicks '경로::라벨'에서 그 링크가 걸린 `/items/{id}`·`/foods/{id}`만 셈. 기간 오늘·어제(시간별 막대 — 통계 Worker `/events?date=`의 클릭 기록, 그날 눌린 링크만 목록)·7일·30일·이번 달·지난달·올해(일별·주별 막대), 링크별 오늘·어제·7일·30일·최근 클릭.
- `#coupang` 쿠팡 실적 (대시보드 메뉴 🛒): **눌러서 들어온 링크(상품 번호 ctag) 기준** 클릭·주문(취소 뺌)·수익 + 링크가 걸린 곳(홈페이지 장비·먹거리/스레드 글) + 그 링크로 들어와 실제로 산 것. 데이터는 비공개 cupas `state/link_report.json`(report.py 매일 06:10·16:40 — 쿠팡 전일 데이터는 오후 4시 전후 반영) — 수익 숫자라 공개 저장소에 두지 않음, 쿠파스 토큰 있는 브라우저에서만.
- 지문 로그인(261103): `kydzm/lib/passkey.js` — 비밀번호로 한 번 들어온 뒤 '지문 등록'하면 다음부터 로그인 화면에서 지문(패스키)으로 연다. index·board·threads·insights.html. 서버 없이 브라우저 안 확인(비밀번호와 같은 수준), localStorage엔 패스키 id만. 폰에서만(PC는 안 씀, 261103). 지원 안 되는 브라우저(네이버 앱 등 앱 안 브라우저)는 비밀번호 + 크롬·삼성 인터넷 안내.
- 인증: GitHub PAT를 브라우저 localStorage에만 저장. **토큰·시크릿은 저장소에 절대 커밋 금지.**
- 커밋 메시지: 추가 `sync(admin): …` / 수정 `update(admin): …` / 삭제 `delete(admin): …`
- 저장(`ghCommitTree`)은 직전에 저장소 최신 `data/*.json`을 읽어 `id` 기준 3-way 병합 후 커밋 — 오래 열어 둔 창이 다른 곳의 변경을 덮어쓰지 않게. 저장 로직을 고칠 때 이 경로를 우회하지 말 것.
- 콘텐츠 ID `{type}_{hash10}` + `created_at`/`updated_at`. 통계 경로도 ID 기반(`/series/{sid}/{epid}`, `/camps/{id}` …).
- admin 이미지 업로드: 장비·음식은 `fitProductImage`(800×800 흰 배경·여백 7%·잘림 없음, 투명 PNG 흰 합성, 가장자리 흰/연회색 여백 자동 정리, 직접 찍은 사진은 정사각형 꽉 채움)로 저장. 시리즈 EP·캠핑장은 기존 `cropImage4to5`(4:5 600×750) 유지.

## 콘텐츠 추가

- 기본은 admin에서 추가/수정.
- 직접 추가할 때: 기존 항목 형식 그대로 (`id`, `created_at`, `updated_at` 포함). 장비 `cat`은 `config.itemCats`의 key.
- 캠핑장 CSV 병합은 `id` 기준. 삭제된 필드(`landscape`/`seasons`/`sites`/`price`)는 되살리지 않기.
- 캠핑장 풀 버전 필드(261030): `hook` 한 줄 훅 · `story` 본문(빈 줄 = 단락. 그 캠핑장 인스타 글 **전부를 합쳐 홈페이지 블로그 문체로 다시 씀** — 캡션 복사 X, 사실은 본인 글·메모·방문 기록·예약 플랫폼 소개에서만, 해시태그는 끝에 모아 포함, 협찬 고지·DM 유도·이벤트·할인·정보 블록·'이번에/올해/내년' 같은 시점 표현은 뺌. 인스타 글 없는 곳은 메모·플랫폼 소개로 짧게, 261030) · `guide[{zone,text,pick}]` 존별 가이드 · `layout_imgs` 배치도 · `info{checkin checkout manner pets max_people facilities[] season notice source}` · `links[{type,label,url}]`(`reserve discount event homepage naver_blog etc`) · `gear`/`foods` id 목록 · `visit_log` · `dm_keyword`. 없는 필드는 렌더에서 건너뛴다. 설명과 패치 예시: [docs/camp-patch.md](docs/camp-patch.md).
- admin 캠핑장 폼은 폼에 없는 필드(`visit_log`, 패치로 들어온 새 필드 등)를 저장할 때 그대로 보존한다 — 폼을 고칠 때 이 보존을 지우지 말 것.
- `sitemap.xml`·정적 페이지는 GitHub Actions가 자동 생성 (아래 '검색 노출' 참고). `tools/update_sitemap.py`는 더 이상 쓰지 않음.

## 이미지

- **장비·음식 썸네일(`images/products`): 800×800 JPEG, 흰 배경, 여백 7%, 원본 비율 유지(잘림 금지)**
  - 예외: 직접 찍은 사진(네 모서리가 모두 밝지 않음)은 흰 여백 없이 가운데 정사각형으로 꽉 채움 — admin `fitProductImage`가 자동 판단 (261031)
- 이미지 교체 시 **새 파일명**으로 저장하고 해당 JSON의 `thumb`·`updated_at` 갱신 (캐시 무효화). 참조 없어진 이전 파일은 삭제.
- 시리즈(`images/series`)·캠핑장(`images/camps`)은 기존 파일 규격을 따른다.
- **폰용 작은 사진 `images/m/{series,camps,products}/같은 이름.jpg`** (가로 320px, 품질 72 — 261126 사용자 '사진 용량 줄이되 PC·모바일 따로'): `tools/make_mobile_images.py`를 build-pages 작업이 사진·데이터가 바뀔 때마다 돌려 없는 것만 만들고 원본이 지워지면 같이 지움. 메인 `index.html` 폰 화면은 `mImg()`로 작은 판을 쓰고 없으면 `mImgErr()`가 원본으로 다시 받음. PC는 원본. 직접 고치지 말 것(생성물). 폰 첫 방문 8.4MB → 2.6MB.

## 검색 노출 (정적 페이지)

- `tools/build_pages.py`가 `data/*.json`으로 `camps/{이름}/` · `gear/{이름}/` · `foods/{이름}/` 상세 페이지와 목록 페이지(`camps/` `gear/` `foods/`), `sitemap.xml`, `index.html`의 `PRERENDER` 블록을 만든다. **생성물은 직접 수정 금지** — 스크립트를 고친다.
- `.github/workflows/build-pages.yml`: main에 `data/{camps,items,foods,series,config}.json`이 바뀌면 자동 실행해 `chore(build): …`로 커밋.
- **자동 이동 없음** (261022 — 구글이 자바스크립트 이동을 '리디렉션'으로 보고 색인에서 뺌): 페이지 자체가 볼 만한 착지 페이지(사진·배지·정보)이고, 본문 큰 버튼 + 화면 아래 고정 버튼으로 실제 화면에 들어간다(캠핑장은 정적 페이지가 풀 버전이라 **아래 고정 버튼만**, 261030): 캠핑장 → 홈 `/#camps` '공대남자 홈페이지로'(261030 사용자 결정 — 새 페이지에서 원래 홈으로 돌아오는 길. 모바일 홈의 캠핑장 카드는 예약 페이지로 그대로 둠, 새 페이지로 연결하지 않음), 용품 → `/?ref=search#items/{id}`, 먹거리 → `/?ref=search#foods/{id}` (메인 맨 위에 '찾으신 제품/음식'으로 고정), 목록 → 해당 탭. **검색엔진에만 다르게 보여주는 이동(봇 판별 후 이동 등)은 금지** — 구글 스팸 정책(sneaky redirect).
- 방문 기록: 정적 페이지가 통계 Worker에 `/search/{camps|gear|foods}/{id}`(목록은 `/search/{hub}`)로 pageview + 출처(구글·네이버…) + 주소에 실려 온 검색어(`ctx` '검색어 …', 네이버 일부). admin 통계 '🔎 검색으로 들어온 페이지'. 구글 검색어는 넘어오지 않음 → 서치 콘솔 '실적'.
- 페이지 문구는 데이터(주소·방문 횟수·메모·태그·영상)로만 만든다 — 없는 사실을 지어 넣지 않기.
- 검색엔진 등록 완료(2026-10-08): 네이버 서치어드바이저(`naver7a710ec2e81a089dd8a5d993d3ceb9c4.html` + `index.html`의 `naver-site-verification` 메타), 구글 서치 콘솔(가비아 DNS TXT `google-site-verification=…`). **이 파일·메타 태그·DNS 레코드는 지우지 말 것.** 틱톡 개발자 앱(kydz calendar) URL 인증 파일 `tiktokEQF9NKUr2SmBj3uu9iWFfLnvS2Wd2SVf.txt`(루트)와 `tiktok/terms.html`·`tiktok/privacy.html`도 지우지 말 것(261117).

## UI/UX 규칙

- 모바일 우선, PC(≥1024px)는 확장 레이아웃.
- 사진 위 배지는 최대 2개: PICK(노란 별) 좌상단, 판매처/예약처 우하단.
- 예약처 배지: 그래가 `#1a1a1a` / 네이버 `#03C75A` / 캠핏 `#2D8F4C` / 땡큐캠핑 `#FF6B2C` / 기타 `#9e9e9e`
- 판매처 배지: 쿠팡 `#ee2c4d` / 컬리 `#5f0080` / 네이버 `#03C75A` / 알리 `#FF4747` / 테무 `#FF6A00` / 기타. `source`는 저장 시 URL로 항상 재판정.
- 제품 카드는 사진 + 이름 + 배지만 (가격·구매 버튼 없음). 메뉴명은 먹거리/캠핑용품 — "추천" 같은 광고 톤 지양.
- 링크 없는 카드는 `<a href="#">` 대신 `<div>`로 렌더. 장비는 사진에 옅은 회색 막(`rgba(110,110,110,.18)`) + 오른쪽 아래(판매처 배지 자리) **'List only'** 배지 + 분류 맨 뒤로 (사용자 결정 261026 — 'My gear'는 다른 장비가 내 것 아닌 듯 보여서, 'Info only'는 정보가 따로 없어서 안 씀). 모바일 `.product-card.empty`/`badge-listonly`, PC `.pcard.nolink`/`.lo`.
- 캠핑장 정렬(`sortCamps`): 그래가 → 이미지 있는 곳 → 방문 횟수↓ → 이름. 별점은 숨김.
- 랜덤 정렬은 7일 이내 신규(`created_at`) 우선 (`sortRecentFirst`).
- 캠핑용품 탭 상단 분류 필터(모바일 `renderItemTab` / PC `renderGearTab`): `config.itemCats` 순서, 제품 있는 분류만, 개수 표시 없음. 분류 선택 시 최근등록 섹션은 숨기고 해당 분류만 표시 ('전체'일 때만 최근등록 노출).
- 인스타 링크 정규화 유지: `/reel/`·`/tv/` → `/p/`, 추적 파라미터 제거, 인앱 브라우저 → 외부 브라우저, Android는 `intent://`.
- 캠핑장 페이지는 인스타 게시물의 풀 버전 — 본문·존별 가이드·배치도·추천 자리를 사이트에 공개한다(261030 사용자 결정, 인스타→홈페이지 유입 구조). `dm` 플래그는 guide가 없을 때 DM 안내용.
- 정적 페이지 `/camps/{slug}/`가 기준(풀 버전). `camp.html`은 같은 필드·같은 순서: 히어로·훅 → 릴스 → 본문 → 존별 가이드·배치도 → 정보(+출처) → 예약·링크·장비·먹거리 → 메모 → 사진 → DM 안내 (같은 지역 목록은 넣지 않음, 261104 사용자). 섹션 제목은 데이터가 있을 때만. 릴스는 썸네일 카드 + 인스타 링크(외부 embed 스크립트 금지). 직접 올린 영상(`mp4`, Cloudflare R2)이 있으면 페이지 안 `<video>` 재생 + `VideoObject` — 링크 카드엔 VideoObject 금지, 절차 [docs/video.md](docs/video.md) (261031).
- 캠핑장 정보 소스는 그 캠핑장 예약 플랫폼 페이지. 고캠핑(관광공사) 데이터는 쓰지 않는다. 수집은 `tools/collect_camp_info.py`(로컬) → `data/camp_info_raw/` → 사람이 검토해 admin 패치로 반영. 자동 반영 금지. 봇 차단 우회(프록시·UA 로테이션·재시도 루프·숨은 API 직접 호출) 금지 — 막히면 `needs_browser`.
- 데이터 패치 반영: **Code 세션이 `python tools/apply_camp_patch.py patch.json`으로 바로 적용·커밋**(사용자 결정 261030 — 사용자가 일일이 붙여 넣지 않음, 여러 곳은 `[…]` 배열 하나로). admin '📥 패치 붙여넣기'(캠핑장 상세 맨 위)는 사용자가 직접 고칠 때용으로 같은 규칙. 채팅 세션은 패치 JSON을 만들고, `story`는 본인 글을 합쳐 블로그 문체로(없는 사실 X), `guide`는 사용자 확정본만. 커밋 `update(code): {이름} 패치`, 적용 전 최신 main을 받고 camps.json은 해당 캠핑장만 바뀌는지 diff 확인.
- **디스플레이 광고 배너 추가 금지** (협찬 브랜드 인상 관리).

## 통계 (Worker v6 · KST)

- Cloudflare Worker `https://kyd-stats.kydxyz.workers.dev` (KV `KYDZ_STATS`). 소스는 저장소 밖, 사용자가 Cloudflare 대시보드에서 배포.
- 이벤트는 개별 키 `buf:{ts}:{rand}`로 저장 (KV race 회피) — 단일 buffer 키 read-modify-write 금지.
- 엔드포인트: `POST /log`, `GET /stats`, `GET /events?date=`, `GET /health` / SYNC_TOKEN 필요: `/sync`, `/reset`, `/cleanup`, `/migrate-kst`
- **날짜 키는 KST 기준**: admin은 `kstDateStr()`/`kstToday()` 사용, `toISOString().slice(0,10)` 직접 사용 금지. Worker cron은 UTC (KST 0시 = UTC 15시).
- 메인 추적: 카드 페이지뷰는 `pointerdown` capture에서 발송, `sendBeacon` 실패 시 `fetch` keepalive. `isContentPath()`로 방문/콘텐츠 구분해 dedup (방문 30분·24시간, 콘텐츠 5분). 디버그 `?debug=1`.

## 트러블슈팅 핵심

- 반영이 안 보임: Pages 배포 1~5분 + 브라우저 캐시 → 하드 리프레시. 이미지는 새 파일명으로 교체.
- 한글 검색 깨짐: 입력 중 rerender 금지 → 조회 버튼 / Enter(`!e.isComposing`)에서만 검색.
- Android 네이티브 `<select>`는 CSS 제어 불가 → 커스텀 div 드롭다운.
- 검색 중 드래그 정렬은 인덱스가 깨짐 → 검색 중엔 드래그 비활성.
- Worker CORS preflight 회피: `Content-Type: text/plain`.

## 구버전 문서 (적용 금지)

- `tools/SYNC_GUIDE.md`·`tools/*.py`(`build_pages.py`·`check_links.py`·`collect_camp_info.py`·`apply_camp_patch.py`·`blog_post.py`·`camp-watch.js` 제외)·`_cache/`: 260507 노션 동기화용 구버전. 장비 썸네일 규격에 적용하지 말 것, 노션 토큰 푸시 절차도 폐기됨.
- `docs/OPERATIONS_GUIDE.md`의 "⚠️ 폐기" 섹션(노션 진실소스 동기화, `_build` 복원, 토큰 푸시, v3).

## 쿠팡 링크 점검

- `tools/check_links.py` + `.github/workflows/link-check.yml` (매주 월 09:10 KST + 수동): 장비·먹거리 쿠팡 링크를 따라가 파트너스 코드(AF…)·판매 여부를 `data/link_check.json`에 기록. 컬리 링크도 같이 봄 — 판매 여부만(상품 페이지의 `__NEXT_DATA__` 상품 데이터 `isSoldOut`, 공식 API 아님 → 컬리 페이지 구조가 바뀌면 '확인 불가'로 나옴, 261031). 네이버(naver.me 브랜드 커넥트 짧은 링크·스마트스토어·브랜드스토어)도 봄 — 짧은 링크가 상품으로 넘어가는지 + 상품 페이지의 판매 상태(`productStatusType`), 네이버가 막으면 '확인 불가'(우회·재시도 안 함, 261103). **시험 결과(261103)**: naver.me는 전부 브랜드 커넥트 중간 페이지로 넘어감(=링크 살아 있음)까지만 확인됨 — 그 페이지는 숨은 API로 화면을 그려서 상품·캠페인 종료 여부는 못 봄, 스마트스토어 상품 페이지는 GitHub 서버에 429. 링크가 지워지면(404 등) '깨짐'으로 잡힘. **판매 여부는 PC에서**: 브랜드 커넥트 주소의 `channelProductNo`로 스마트스토어 상품 페이지를 한 번 열어 사라짐(판매종료·중지·삭제 → 깨짐)·품절을 본다 — GitHub 서버는 429라 PC(집 인터넷)에서 `python tools/check_links.py --only naver` 후 `data/link_check.json` 커밋(`chore(links): 네이버 링크 점검(PC)`). "네이버 링크 점검해줘" = 이것. **PC 시험 결과(261103)**: PC(집 인터넷)에서도 상품 페이지가 로그인 화면(nid.naver.com)으로 넘겨지거나 429 → 판매 상태는 못 읽음(로그인 넘김은 '확인 불가'로 판정하게 고침). Claude in Chrome도 스마트스토어를 안전 제한으로 막아서 못 씀. 네이버 판매 여부를 보려면 공식 쇼핑 검색 API(검색 노출 여부만) 말고는 길 없음 — 쓰려면 사용자 결정 필요. 수동 실행 때 `only`에 naver 등을 넣으면 그 가게만. admin 장비/먹거리 목록에 ⚠ 배지 + '문제만 보기'. **링크는 자동으로 고치지 않는다** — 사용자가 파트너스에서 직접 새 링크를 만든다 (사용자 결정 261022).

## 쿠팡에서 찾기 (새 장비·먹거리)

- admin 새 장비·먹거리 추가 화면 '🛒 쿠팡에서 찾기' → **비공개 저장소 cupas**의 `coupang-search.yml`을 cupas 토큰(localStorage `kydz_cupas_gh_token`, 스레드 관리 화면에서 넣음)으로 실행 — 쿠팡 키가 cupas Secrets에만 있어서 (쿠팡 파트너스 API 검색 + 내 파트너스 짧은 링크 + cupas `coupang_search.py`가 썸네일 규격 800×800·흰 배경·여백 7%로 변환) → 결과는 cupas `coupang-search` 브랜치의 `coupang_search.json` 하나(매번 덮어씀) → admin이 폼을 채우고 **기존 저장 경로로 비공개 저장** (사용자 결정 261022). **'상품명 + 쿠팡 링크'를 붙이면 링크 모드** — 링크에서 상품 번호를 읽고(상품 페이지는 쿠팡이 막음) 상품명 검색 결과 중 같은 번호를 찾아 채우며, 링크는 사용자가 준 그대로 쓴다 (API로 만든 링크도 같은 계정 코드 AF7202884 확인 261022). 모서리가 흰색이 아닌 연출 사진은 '⚠ 배경 있음' 표시 — 자동 배경 제거는 품질 문제로 쓰지 않음.

## 네이버 블로그 (261030)

- '공대남자의 캠핑 기록' 글은 **PC의 Claude에서** 만든다(사진 원본이 PC의 네이버 MYBOX 폴더). 절차·글 규칙·사진 고르기·원고 형식은 **[docs/blog.md](docs/blog.md)** — "블로그 글 만들어줘"면 이 문서부터.
- `tools/blog_post.py`가 원고 JSON + PC 사진으로 '다음 복사' 페이지(`_blog/`, gitignore)를 만든다. 사진은 반드시 사진 그대로 붙인다(이미지 주소를 붙이면 네이버가 링크만 걸음). 브라우저 자동 조작으로 글 올리기 금지.

## 메일·외부 발송 (사용자 지시 261021)

- **메일은 절대 직접 보내지 않는다** (답장·새 메일·전달 모두). 회신이 필요하면 내용(초안)만 채팅으로 주고, 사용자가 '보내'라고 명시하면 그때만 보내거나 사용자가 직접 보낸다. '답신줘' 같은 말도 초안 요청으로 본다.

## Git

- 커밋 메시지 형식: `type(scope): 한글 요약`
- **작업이 끝나면 확인을 기다리지 말고 바로 main에 머지**하고, 머지 후 변경 요약을 보고한다 (사용자 요청).
