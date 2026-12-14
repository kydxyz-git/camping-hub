# 사이트 구조·콘텐츠·이미지·통계 상세

CLAUDE.md에서 옮긴 원문(261214, 사용량 줄이기 — CLAUDE.md엔 요약만). 홈페이지 코드·데이터·이미지·통계 일을 할 때 읽는다.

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

## 네이버 블로그 (261030)

- '공대남자의 캠핑 기록' 글은 **PC의 Claude에서** 만든다(사진 원본이 PC의 네이버 MYBOX 폴더). 절차·글 규칙·사진 고르기·원고 형식은 **[docs/blog.md](docs/blog.md)** — "블로그 글 만들어줘"면 이 문서부터.
- `tools/blog_post.py`가 원고 JSON + PC 사진으로 '다음 복사' 페이지(`_blog/`, gitignore)를 만든다. 사진은 반드시 사진 그대로 붙인다(이미지 주소를 붙이면 네이버가 링크만 걸음). 브라우저 자동 조작으로 글 올리기 금지.


---

# 공용 규칙 원문 (261214 CLAUDE.md를 줄이기 전 문장 그대로 — 요약에 빠진 세부가 필요할 때)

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

## 드라이브 Claude 폴더 — 모두 `☆CLAUDE` 안 (사용자 261118)

내 드라이브 `☆CLAUDE`(id `1zGwzot8N-m2AkSeCotarrN3AqFAVGwGh`)에 Claude가 쓰는 폴더를 모은다. **새 폴더·파일도 여기 안에 만들고 내 드라이브 맨 위(루트)에 만들지 않는다.** 예약 작업은 폴더 id로 찾으므로 옮겨도 그대로 동작.
- `AI 공통 기억`(1oniK0KBJNDjK6I1Q9XJkaRyG7KNHu7ip) — `공통기억.md` 원본 + `받은함/`(1rC4gTwFG2NIw-yVFUGEXxgHQWtM2ViUS). PC 동기화 경로는 `내 드라이브\☆CLAUDE\AI 공통 기억`
- `운영판 받은함 (Claude 대화)`(1mtVSK3u7k49fDYsDnC1-T9Tgf8DN4lKD) · `유튜브 소재함 (Claude 대화)`(18HviMUk5XroFfHO55_NCv9BjIlJ2LwWV) · `유튜브 리포트 (클라우드)`(1B6tCyAY8h4nuD69O_W17VyAinc61tGwe, 261124부터 날짜별 문서 안 만듦) · `기록 (Claude용)`(109Ah_bpjv6kUJYQIJUcnQH6MsipnysbK — 분야별 기록 파일 하나씩: `유튜브_기록.md`·`쓰레드_기록.md`…, 예약 작업이 통째로 다시 씀, 261124) · `노션 이전` · `공대남자 업로드 기록`

## 운영판 기록 — 모든 대화 공용 (261105 사용자)

운영판(`kydzm/board.html`, 데이터는 비공개 cupas `board/board.json`)은 DM·메일·사용자가 보내 준 정보에 더해 **Claude와 나눈 캠핑 관련 대화 전부**에서 나온 일정·할 일·협찬 변화·결정을 모은다.
- **Claude Code 대화(클라우드·PC)**: 대화 중 일정·할 일·협찬 변화·결정이 나오면 그 자리에서 cupas `board/board.json`에 넣는다 — `by: 'claude'`, `review: 'pending'`, `review_note`(무엇을 했는지 + 출처 '대화(PC)'/'대화(클라우드)'). 구조·단계·'뒤로 돌리지 않기' 규칙은 cupas CLAUDE.md '운영판'. 커밋 `board(chat): …`, 최신 main 위에 다시 얹어 사용자 변경을 덮지 않는다. cupas에 못 쓰는 상황이면 docs/worklog.md '넘겨줄 일'에 '[운영판]'으로 남긴다(업체명·금액은 쓰지 않고 'cupas 확인'만).
- **Claude 앱 일반 대화(저장소 없음)**: 구글 드라이브 `☆CLAUDE/운영판 받은함 (Claude 대화)`에 대화마다 새 파일 하나(형식은 폴더 안 '00_사용법', 261112부터 `[상태] 프로젝트 · 지금 상태 한 줄`·`[완료] 무엇 · 날짜 · 프로젝트`도 — 프로젝트 상태 줄·끝낸 일정 반영. 사용자 '모든 채팅창에서 이야기되는건 현황판에 반영되야지' → 계정 개인 설정에 넣어 모든 대화에 적용) → 하루 4번 메일·DM 확인이 읽어 운영판에 넣는다(읽은 파일은 cupas `state/chat_inbox_seen.json`).
- 공개 저장소(이곳)에는 할 일 내용·업체·금액을 쓰지 않는다.

## 구버전 문서 (적용 금지)

- `tools/SYNC_GUIDE.md`·`tools/*.py`(`build_pages.py`·`check_links.py`·`collect_camp_info.py`·`apply_camp_patch.py`·`blog_post.py`·`camp-watch.js` 제외)·`_cache/`: 260507 노션 동기화용 구버전. 장비 썸네일 규격에 적용하지 말 것, 노션 토큰 푸시 절차도 폐기됨.
- `docs/OPERATIONS_GUIDE.md`의 "⚠️ 폐기" 섹션(노션 진실소스 동기화, `_build` 복원, 토큰 푸시, v3).

## 메일·외부 발송 (사용자 지시 261021)

- **메일은 절대 직접 보내지 않는다** (답장·새 메일·전달 모두). 회신이 필요하면 내용(초안)만 채팅으로 주고, 사용자가 '보내'라고 명시하면 그때만 보내거나 사용자가 직접 보낸다. '답신줘' 같은 말도 초안 요청으로 본다.

## Git

- 커밋 메시지 형식: `type(scope): 한글 요약`
- **작업이 끝나면 확인을 기다리지 말고 바로 main에 머지**하고, 머지 후 변경 요약을 보고한다 (사용자 요청).
