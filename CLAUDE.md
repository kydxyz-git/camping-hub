# CLAUDE.md

공대남자(@kyd_zm) 캠핑 허브 — https://kydz.kr (GitHub Pages, main 브랜치 자동 배포).
이 파일은 모든 대화가 매번 읽는 **핵심만** (261214 사용량 줄이기로 줄임). 자세한 건 그 일을 할 때 아래 문서를 연다:
`docs/admin.md`(관리 화면) · `docs/site.md`(구조·콘텐츠·이미지·통계·블로그) · `docs/search-pages.md`(정적 페이지·검색) · `docs/ui-rules.md`(홈페이지 UI) · `docs/coupang.md`(쿠팡 링크 점검·쿠팡에서 찾기) · `docs/camp-patch.md` · `docs/video.md` · `docs/blog.md` · `docs/pipeline.md`.
이 파일·실제 코드가 `docs/OPERATIONS_GUIDE.md`(옛 노션 보관본)보다 우선. 규칙을 바꾸면 해당 docs 문서를 고치고, 모든 대화가 꼭 알아야 하는 것만 여기에 한 줄.

## 작업 일지 — 모든 대화 공용 (261031)

PC 대화와 클라우드 대화는 기억을 공유하지 않는다. **[docs/worklog.md](docs/worklog.md)가 다리.**
- 읽기(261224 고침 — 작업 일지만 보고 한 달 묵은 일을 남은 일로 말한 뒤): 그날 처음 일할 때 **① 드라이브 `기록 (Claude용)/지금_상황.md`(id `1m-2pXW0F2SA8-dAOWiEyar3dz6ENJ411`, PC 새벽 정리가 월요일마다 다시 씀) ② `AI 공통 기억/코드기억/MEMORY.md`(id `1mSWhS9s_4k_J8qE5_tIAkY5-6rIGfQ7G`)의 '지금 이어서 할 일'(PC가 그때그때 고침)** → ③ 최신 main의 '진행 중 · 넘겨줄 일'과 지난번 뒤 기록. **사장님 할 일·일정("내가 뭐 해야 해?")은 운영판 cupas `board/board.json`의 안 끝난 tasks로만 답한다**(드라이브 기억 파일은 끝난 줄이 남아 있음, 261224 — cupas는 `/home/user/cupas`에 늘 붙어 있으니 먼저 pull). 서로 다르면 날짜가 새로운 쪽을 믿고, 2주 넘은 넘겨줄 일은 남은 일로 말하지 말고 '끝났는지 확인 필요'로. 겹치는 일(다른 대화가 맡은 것)은 사장님께 먼저 말한다.
- **/clear·새 대화 뒤에는 하던 일·할 일·일정을 물으실 때만(261225 사장님 '클리어할 때마다 문제' → 261226 '느려지면 안되는데'·'고쳐', 모든 방)**: 답하기 전에 위 ①②③과 운영판부터 읽는다. 그 밖의 질문·새 일은 읽지 않고 바로 답한다. 예약 작업이 중간에 멈췄으면(cupas `state/automations.json` last_run 없음·늦음) 다음 예약 때 마저 하고 알린다.
- 쓰기: 사용자가 맡긴 일 하나가 끝날 때마다 한 줄 `- MM/DD HH:MM [어디] 한 일 — 남은 일`(KST, 최신 위). 커밋이 있으면 같은 커밋에. 끝낸 '넘겨줄 일'은 지우고 새 건 넣기. 기준: "다른 대화가 모르면 헷갈리거나 같은 일을 또 할까?" 단순 질문·진행 중인 일은 안 적음.
- 공개 저장소: 토큰·쿠팡 링크·수익 숫자·예약 글 내용 금지. 쓰레드·cupas 설정은 클라우드 대화가 맡는다.

## 공통 기억 (261117)

사용자는 **'사장님'**이라고 부른다(261224). 드라이브 `☆CLAUDE/AI 공통 기억/공통기억.md`가 모든 채팅창 공통 기억. 그날 처음 일할 때 읽고 '꼭 지킬 것'을 따른다(그 파일의 '지금 하고 있는 일'은 11월 것 — 지금 상황은 위 작업 일지 ①②)(돈·오래 걸리는 일은 허락 먼저, 사용자 말도 의견 먼저 → '해' 받고, 원본 영상 안 건드림, 업로드·공개는 '확정' 뒤, 모르면 '확인 필요'). 원본은 PC 코드만 고치고, 클라우드는 같은 폴더 `받은함/`에 메모만. 예약 작업은 되도록 새벽 03~06시(공개 시각용 1회 작업은 예외).

## 드라이브 — 모두 `☆CLAUDE` 안 (261118)

`☆CLAUDE`(id `1zGwzot8N-m2AkSeCotarrN3AqFAVGwGh`) 안에만 새 폴더·파일을 만든다(루트 X).
- `AI 공통 기억`(1oniK0KBJNDjK6I1Q9XJkaRyG7KNHu7ip, `받은함/` 1rC4gTwFG2NIw-yVFUGEXxgHQWtM2ViUS)
- `운영판 받은함 (Claude 대화)`(1mtVSK3u7k49fDYsDnC1-T9Tgf8DN4lKD) · `유튜브 소재함 (Claude 대화)`(18HviMUk5XroFfHO55_NCv9BjIlJ2LwWV) · `유튜브 리포트 (클라우드)`(1B6tCyAY8h4nuD69O_W17VyAinc61tGwe) · `기록 (Claude용)`(109Ah_bpjv6kUJYQIJUcnQH6MsipnysbK — 분야별 기록, 드라이브 도구로 고쳐 쓰려면 .md 말고 구글 문서) · `노션 이전` · `공대남자 업로드 기록`

## 운영판 기록 (261105)

운영판(`kydzm/board.html`, 데이터는 비공개 cupas `board/board.json`)에 DM·메일·사용자 정보 + **Claude와 나눈 캠핑 관련 대화 전부**의 일정·할 일·협찬 변화·결정을 모은다.
- Claude Code 대화: 그 자리에서 cupas board.json에 `by:'claude'`, `review:'pending'`, `review_note`(무엇 + 출처 '대화(PC)/대화(클라우드)'). 구조·단계·'뒤로 돌리지 않기'는 cupas CLAUDE.md '운영판'. 커밋 `board(chat): …`, 최신 main 위에 다시 얹기. cupas에 못 쓰면 worklog '넘겨줄 일'에 '[운영판]'(업체명·금액 없이).
- Claude 앱 대화: 드라이브 `운영판 받은함 (Claude 대화)`에 대화마다 파일 하나(형식은 폴더 '00_사용법') → 메일·DM 확인이 읽어 넣음.
- 이 공개 저장소엔 할 일 내용·업체·금액 금지.

## 구조·데이터 (자세히 `docs/site.md`)

- 빌드 없는 정적 사이트. `index.html`(인라인 CSS/JS, `is-pc`/`is-mo`)이 `data/{config,series,foods,items,camps}.json`을 fetch. `camp.html` 캠핑장 상세(정적 `/camps/{이름}/`와 같은 필드·순서, 내부 링크는 절대 경로). `v2.html`·`v3.html`은 폐기.
- **데이터 진실소스 = admin(`kydz.kr/kydzm/`) → `data/*.json`·이미지가 main에 자동 커밋.** 작업 전 항상 최신 main, JSON은 필요한 필드만 최소 수정. `stats.json`(매시간 Worker 커밋)은 손대지 않기. 노션은 진실소스 아님.
- 콘텐츠 직접 추가 시 기존 형식 그대로(`id` `{type}_{hash10}`·`created_at`·`updated_at`). 캠핑장 삭제된 필드(`landscape`/`seasons`/`sites`/`price`) 되살리지 않기. 캠핑장 패치는 `python tools/apply_camp_patch.py patch.json`(규칙 `docs/camp-patch.md`, story는 본인 글만으로 지어내지 않기, guide는 사용자 확정본만).
- 장비·음식 썸네일 800×800 흰 배경·여백 7%·잘림 금지(직접 찍은 사진은 꽉 채움). 이미지 교체는 새 파일명 + `thumb`·`updated_at` 갱신. `images/m/`은 생성물.
- 통계 Worker 날짜 키는 **KST** — `toISOString().slice(0,10)` 금지, 단일 buffer 키 read-modify-write 금지.
- 전체 운영 지도 `docs/pipeline.drawio`(+`docs/pipeline.md`) — 운영이 바뀌면 같이 고침.

## 관리 화면 admin (자세히 `docs/admin.md`)

- 화면: 대시보드 `index.html` · 운영판 `board.html` · 스레드 `threads.html` · 인스타 `mutuals.html` · 유튜브 `youtube.html` · 블로그 2개·시말서 쓰레드 `sns.html`(보기만) · 링크 점검 `links.html` · 성과 분석 `insights.html` · 딜 보드 `deals.html` · 콘티 `conti.html` · 운영 지도 `pipeline.html` · `camp-live.html`. 모든 화면은 `lib/theme.css` + `lib/nav.js`(메뉴는 nav.js MENU 한 곳, 색은 theme.css 변수 — #fff·#1a1a1a 직접 X).
- **비공개 데이터는 cupas에만**(운영판·협찬·예약 글·쿠팡 링크·수익·리포트 숫자·인스타 계정 이름) — 이 공개 저장소에 넣지 않음. cupas 토큰은 localStorage `kydz_cupas_gh_token`.
- 인증: GitHub PAT는 브라우저 localStorage에만. **토큰·시크릿 커밋 절대 금지.** `PASSWORD_HASH`를 바꾸면 index·threads·insights·camp-live·board·mutuals.html 같이.
- 저장(`ghCommitTree`)은 최신 `data/*.json`을 읽어 `id` 기준 3-way 병합 — 이 경로를 우회하지 말 것. 캠핑장 폼은 폼에 없는 필드를 보존 — 지우지 말 것.
- 커밋: 추가 `sync(admin): …` / 수정 `update(admin): …` / 삭제 `delete(admin): …`.

## 검색 노출 (자세히 `docs/search-pages.md`)

`tools/build_pages.py`가 정적 페이지(`camps/` `gear/` `foods/` `series/`)·sitemap·PRERENDER를 만든다 — **생성물 직접 수정 금지, 스크립트를 고친다.** 자동 이동·봇에만 다르게 보이는 이동 금지. 페이지 문구는 데이터로만(지어내지 않기). 새 시리즈 회차는 `data/series_story.json`에도 본문을 넣어야 페이지가 생김. 네이버·구글·틱톡 인증 파일·메타·DNS는 지우지 말 것.

## 홈페이지 UI (자세히 `docs/ui-rules.md`)

모바일 우선(PC ≥1024px 확장). 사진 위 배지 최대 2개. 제품 카드는 사진+이름+배지만(가격·구매 버튼·광고 톤 X), 링크 없는 카드는 `<div>` + 'List only'. 인스타 링크 정규화 유지. 캠핑장 정보는 예약 플랫폼 페이지에서만(고캠핑 X, 자동 반영·봇 차단 우회 금지). **디스플레이 광고 배너 금지.**

## 쿠팡 (자세히 `docs/coupang.md`)

링크 점검은 `tools/check_links.py` + `link-check.yml`(→ `data/link_check.json`). **링크는 자동으로 고치지 않는다**(사용자가 파트너스에서 직접). 네이버 판매 여부 점검은 막혀서 보류. '쿠팡에서 찾기'는 cupas `coupang-search.yml`로.

## 블로그·메일

- 네이버 블로그 글은 PC Claude에서 — "블로그 글 만들어줘"면 `docs/blog.md`부터. 브라우저 자동 조작으로 올리기 금지.
- **메일은 절대 직접 보내지 않는다**(답장·새 메일·전달 모두). 초안만 채팅으로, 사용자가 '보내'라고 할 때만.

## 구버전 (적용 금지)

`tools/SYNC_GUIDE.md`·`tools/*.py`(build_pages·check_links·collect_camp_info·apply_camp_patch·blog_post·make_mobile_images·camp-watch.js 제외)·`_cache/`(노션 동기화 구버전), `docs/OPERATIONS_GUIDE.md`의 '⚠️ 폐기' 섹션.

## Git

커밋 메시지 `type(scope): 한글 요약`. **작업이 끝나면 확인을 기다리지 말고 바로 main에 머지**하고 변경 요약을 보고.
