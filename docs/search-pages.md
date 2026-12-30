# 검색 노출(정적 페이지) 상세

CLAUDE.md에서 옮긴 원문(261214). tools/build_pages.py·정적 페이지·sitemap·서치 콘솔 일을 할 때 읽는다.

## 검색 노출 (정적 페이지)

- `tools/build_pages.py`가 `data/*.json`으로 `camps/{이름}/` · `gear/{이름}/` · `foods/{이름}/` 상세 페이지, 시리즈 영상마다 한 장 `series/{시리즈}/{제목}/`(본문 = `data/series_story.json` `{ep id: {day, ad, story, tags}}`, 인스타 본문에서 끝난 이벤트·당첨자·댓글/DM 안내만 뺀 것. **새 회차를 등록하면 여기에도 본문을 넣어야 페이지가 생김**, 광고·협찬은 `ad`에 꼭 — 261210)과 시리즈별 목록 `series/{시리즈}/`와 목록 페이지(`camps/` `gear/` `foods/` `series/`), `sitemap.xml`, `index.html`의 `PRERENDER` 블록을 만든다. **생성물은 직접 수정 금지** — 스크립트를 고친다.
- 캠핑요리(직접 만든 메뉴, 261230): `data/menus.json` 한 건 = `/menus/{이름}/` 한 장(영상·들어간 것·만드는 순서·완성 사진·나온 편·사용한 재료 구경하기). 글은 올린 본문·화면 글자에 쓴 말만, 재료 양·순서를 지어 넣지 않기. 홈 화면 '캠핑요리' 탭 카드는 이 페이지로 바로 간다(`menus/slugs.json`). 사진·영상은 `images/menus/{영문키}/`(영상은 720×900 소리 없음, 2MB 안쪽).
  - 261231부터: `meal` = 목록 구분(빠지면 '그 밖의 메뉴'로 나옴), `parts[]` = 이름 하나로 묶은 메뉴의 음식들, `used[{label,items}]` = 음식별 재료, `froms[]` = 나온 게시물 여러 개, `notes[]`·`how_groups[]` = 합친 메뉴의 글·순서, `old[{s,a}]` = 옛 주소(지우지 않기)
- `.github/workflows/build-pages.yml`: main에 `data/{camps,items,foods,series,config}.json`이 바뀌면 자동 실행해 `chore(build): …`로 커밋.
- **자동 이동 없음** (261022 — 구글이 자바스크립트 이동을 '리디렉션'으로 보고 색인에서 뺌): 페이지 자체가 볼 만한 착지 페이지(사진·배지·정보)이고, 본문 큰 버튼 + 화면 아래 고정 버튼으로 실제 화면에 들어간다(캠핑장은 정적 페이지가 풀 버전이라 **아래 고정 버튼만**, 261030): 캠핑장 → 홈 `/#camps` '공대남자 홈페이지로'(261030 사용자 결정 — 새 페이지에서 원래 홈으로 돌아오는 길. 모바일 홈의 캠핑장 카드는 예약 페이지로 그대로 둠, 새 페이지로 연결하지 않음), 용품 → `/?ref=search#items/{id}`, 먹거리 → `/?ref=search#foods/{id}` (메인 맨 위에 '찾으신 제품/음식'으로 고정), 목록 → 해당 탭. **검색엔진에만 다르게 보여주는 이동(봇 판별 후 이동 등)은 금지** — 구글 스팸 정책(sneaky redirect).
- 방문 기록: 정적 페이지가 통계 Worker에 `/search/{camps|gear|foods|series}/{id}`(목록은 `/search/{hub}`)로 pageview + 출처(구글·네이버…) + 주소에 실려 온 검색어(`ctx` '검색어 …', 네이버 일부). admin 통계 '🔎 검색으로 들어온 페이지'. 구글 검색어는 넘어오지 않음 → 서치 콘솔 '실적'.
- 페이지 문구는 데이터(주소·방문 횟수·메모·태그·영상)로만 만든다 — 없는 사실을 지어 넣지 않기.
- 검색엔진 등록 완료(2026-10-08): 네이버 서치어드바이저(`naver7a710ec2e81a089dd8a5d993d3ceb9c4.html` + `index.html`의 `naver-site-verification` 메타), 구글 서치 콘솔(가비아 DNS TXT `google-site-verification=…`). **이 파일·메타 태그·DNS 레코드는 지우지 말 것.** 틱톡 개발자 앱(kydz calendar) URL 인증 파일 `tiktokEQF9NKUr2SmBj3uu9iWFfLnvS2Wd2SVf.txt`(루트)와 `tiktok/terms.html`·`tiktok/privacy.html`도 지우지 말 것(261117).
