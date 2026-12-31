#!/usr/bin/env python3
"""검색엔진용 정적 페이지 생성기.

data/*.json 을 읽어 캠핑장·캠핑용품·먹거리·시리즈마다 내용이 들어 있는 HTML 페이지를 만든다.
  camps/{이름}/index.html · gear/{이름}/index.html · foods/{이름}/index.html
  series/{시리즈}/{영상 제목}/index.html  (영상마다 한 장, 261210 사용자 '영상 마다' — 본문은 data/series_story.json, 본문이 없는 회차는 만들지 않음)
  series/{시리즈}/index.html  (그 시리즈 영상 목록 + 나온 캠핑장)
  camps/index.html · gear/index.html · foods/index.html · series/index.html  (목록)
  index.html 의 PRERENDER 블록 (자바스크립트 없이도 보이는 목록)
  sitemap.xml (전체 재생성)

페이지는 그 자체로 보는 페이지다 (자동 이동 없음 — 261022: 구글이 자바스크립트 이동을 '리디렉션'으로 보고
색인에서 빼서 없앰). 큰 버튼·아래 고정 버튼으로 실제 사이트 화면에 들어간다.
  캠핑장 → /camp.html?id=…   용품 → /?ref=search#items/{id}   먹거리 → /?ref=search#foods/{id}   시리즈 → /?ref=search#series
방문은 통계 Worker에 /search/{camps|gear|foods|series}/{id} 로 기록 (어디서 왔는지 — 구글·네이버 등 — 와 함께).
캠핑장 페이지는 인스타 게시물의 풀 버전(261030): 훅·릴스·본문·존별 가이드·정보·링크·장비/먹거리 (docs/camp-patch.md).

GitHub Actions(.github/workflows/build-pages.yml)가 data/ 변경 시 자동 실행한다.
로컬 실행: python3 tools/build_pages.py
"""
import datetime
import html
import json
import os
import re
import shutil
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://kydz.kr'
BRAND = '공대남자의 캠핑이야기'
OG_DEFAULT = SITE + '/images/refs/og-1278df5b.jpg'
KST = datetime.timezone(datetime.timedelta(hours=9))
OUT_DIRS = ['camps', 'gear', 'foods', 'series', 'menus']
STATS_URL = 'https://kyd-stats.kydxyz.workers.dev/log'
# 네넵이 앱(사장님 PC 화면) 안에서 열렸을 때만: ←→ 키를 바깥 네넵이 창에 알려 화면을 넘김(사용자 261206 '클릭 후에 키보드 누르면 화면 전환이 안돼'). 글 칸에선 안 보냄
# F5(Ctrl+R)도 네넵이 앱 안에서만: 바깥 창 말고 이 화면만 새로고침(사용자 261211 '난 관리화면만 리플레쉬 하고 싶거든')
NENEP_KEYS = "<script>(function(){if(window.top===window)return;addEventListener('keydown',function(e){if((e.key!=='ArrowLeft'&&e.key!=='ArrowRight')||e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return;var t=e.target;if(t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)))return;try{parent.postMessage({nenep:'key',key:e.key},'*')}catch(_){}})})();(function(){if(window.top===window)return;try{if(top.location.href)return}catch(_){}var w=window;while(w.parent!==window.top)w=w.parent;function r(){try{window.top.postMessage({nenep:'reloading'},'*')}catch(_){}w.location.reload()}addEventListener('keydown',function(e){if(e.altKey||e.shiftKey||e.metaKey||!((e.key==='F5'&&!e.ctrlKey)||(e.code==='KeyR'&&e.ctrlKey)))return;e.preventDefault();if(!e.repeat)r()},true);if(w===window)addEventListener('message',function(e){if(e.source===window.parent&&e.data&&e.data.nenep==='reload')r()})})();</script>"
IG = 'https://www.instagram.com/kyd_zm/'
# '공대남자' 검색 시 한 사람으로 묶이도록 모든 정적 페이지에 같은 인물 정보(@id는 메인 index.html과 동일)
PERSON = {'@context': 'https://schema.org', '@type': 'Person', '@id': SITE + '/#person', 'name': '공대남자',
          'alternateName': 'kyd_zm', 'url': SITE + '/',
          'sameAs': [IG, 'https://www.facebook.com/profile.php?id=61588881720150', 'https://naver.me/5ajsIHzm', 'https://blog.naver.com/kydz']}
# 배지 색 (CLAUDE.md UI 규칙과 같게)
SELLER_COLOR = {'쿠팡': '#ee2c4d', '컬리': '#5f0080', '네이버': '#03C75A', '알리': '#FF4747', '테무': '#FF6A00'}
BOOK_COLOR = {'그래가 파트너스': '#1a1a1a', '네이버': '#03C75A', '캠핏': '#2D8F4C', '땡큐캠핑': '#FF6B2C'}
# 시리즈를 옮긴 영상의 예전 주소 → 회차 id. 예전 주소(검색·공유 링크)로 들어오면 새 주소로 넘긴다 (261216 '겨울 장박 이야기'를 장비소개에서 떼어 냄)
MOVED_EPS = {
    '캠핑꿀팁/인스타-먹잘알-천재들-영상-보고-따라-해-봤는데요': 'ep_fcface3feb',
    '장비소개/쉘터-안팎-온도-직접-재봤어요': 'ep_5192d24fc5',
    '장비소개/화목난로-관리-꿀템-4가지': 'ep_3b7a9dbe16',
    '장비소개/장박용품-소개-쉘터편': 'ep_4200d1ae4c',
}
MARK_START = '<!-- PRERENDER:START (tools/build_pages.py 자동 생성 — 직접 수정 금지) -->'
MARK_END = '<!-- PRERENDER:END -->'


def load(name):
    with open(os.path.join(ROOT, 'data', name + '.json'), encoding='utf-8') as f:
        return json.load(f)


def pub(rows):
    return [x for x in rows if x.get('published', True) is not False]


def e(s):
    return html.escape(str(s or ''), quote=True)


def slugify(name):
    s = re.sub(r'[\[\]()&+/\\?#%:;,."\'<>|*!~`^{}=@$]', ' ', name)
    s = re.sub(r'\s+', '-', s.strip())
    s = re.sub(r'-+', '-', s).strip('-')
    return s or 'item'


def assign_slugs(rows):
    used, out = set(), {}
    for x in rows:
        s = slugify(x['name'])
        if s in used:
            s = f"{s}-{x['id'][-4:]}"
        used.add(s)
        out[x['id']] = s
    return out


def url_of(section, slug):
    return f"{SITE}/{section}/{quote(slug)}/"


def abs_img(p):
    if not p:
        return ''
    if p.startswith('http'):
        return p
    rel = p.lstrip('./')
    # 사진 바꾸거나 새로 올릴 때 CDN에 남은 옛 응답(404 등)을 피하려고 파일 크기로 버전 표시
    fp = os.path.join(ROOT, rel)
    v = f'?v={os.path.getsize(fp):x}' if os.path.isfile(fp) else ''
    return SITE + '/' + rel + v


def kst_date(iso):
    try:
        d = datetime.datetime.fromisoformat(str(iso).replace('Z', '+00:00'))
        return d.astimezone(KST).strftime('%Y-%m-%d')
    except Exception:
        return datetime.datetime.now(KST).strftime('%Y-%m-%d')


def platform_of(url):
    u = (url or '').lower()
    if 'graega' in u:
        return '그래가 파트너스'
    if 'naver' in u:
        return '네이버'
    if 'camfit' in u:
        return '캠핏'
    if 'thankqcamping' in u or 'camperstory' in u:
        return '땡큐캠핑'
    return '예약 사이트' if u else ''


def clean_ig(url):
    """인스타 링크: /reel/·/tv/ → /p/, 추적 파라미터 제거 (사이트 정규화 규칙과 동일)"""
    m = re.match(r'https?://(www\.)?instagram\.com/(reel|reels|tv|p)/([^/?#]+)', url or '')
    return f'https://www.instagram.com/p/{m.group(3)}/' if m else (url or '')


def josa(word, pair):
    """받침 유무로 조사 선택 (pair: '은는', '이가', '을를', '과와')"""
    ch = (word or ' ')[-1]
    code = ord(ch) - 0xAC00
    has = 0 <= code <= 11171 and code % 28 != 0
    return pair[0] if has else pair[1]


# ─── 공통 레이아웃 ────────────────────────────────────────────────────
CSS = """
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css') screen and (min-width:900px);
:root{--paper:#FBFBF8;--ink:#15181A;--stone:#6F756E;--line:#E4E4DE;--stamp:#FFE873;--card:#fff}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--paper);color:var(--ink);font-family:'Pretendard Variable','SUIT Variable',-apple-system,system-ui,sans-serif;line-height:1.7;-webkit-font-smoothing:antialiased}
a{color:inherit}
.wrap{max-width:760px;margin:0 auto;padding:20px 16px 110px}
.top{display:flex;justify-content:space-between;align-items:center;font-size:14px;margin-bottom:20px}
.top a{text-decoration:none;font-weight:800}
.top .ig{font-weight:600;color:var(--stone)}
.crumb{color:var(--stone);font-size:13px;margin-bottom:6px}
.crumb a{text-decoration:none}
h1{font-size:28px;line-height:1.3;letter-spacing:-.02em;margin-bottom:10px}
h2{font-size:17px;margin:30px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.lead{font-size:16px;margin-bottom:16px}
.hero{position:relative;margin:0 0 16px;border-radius:14px;overflow:hidden;background:#EDEDE7}
.hero img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover}
.hero.sq{background:#fff;border:1px solid var(--line);max-width:420px}
.hero.sq img{aspect-ratio:1/1;object-fit:contain}
.badges{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.badge{display:inline-block;padding:3px 10px;border-radius:999px;font-size:12px;font-weight:700;color:#fff;background:#9e9e9e}
.badge.line{background:transparent;color:var(--ink);border:1px solid var(--line);font-weight:600}
.badge.pick{background:var(--stamp);color:var(--ink)}
.go{display:block;text-align:center;margin:8px 0 4px;padding:14px 18px;border-radius:14px;background:var(--ink);color:#fff;text-decoration:none;font-weight:800;font-size:15px}
.sticky{position:fixed;left:0;right:0;bottom:0;padding:10px 16px calc(10px + env(safe-area-inset-bottom));background:linear-gradient(transparent,var(--paper) 30%)}
.sticky a{display:block;max-width:728px;margin:0 auto;text-align:center;padding:14px 18px;border-radius:14px;background:var(--ink);color:#fff;text-decoration:none;font-weight:800;font-size:15px;box-shadow:0 6px 20px rgba(0,0,0,.18)}
dl{display:grid;grid-template-columns:96px 1fr;gap:6px 12px;font-size:15px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
dt{color:var(--stone)}
ul{padding-left:20px}
li{margin:3px 0}
.tags span{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:2px 10px;margin:0 6px 6px 0;font-size:13px;background:var(--card)}
.pics{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-top:6px}
.pics img{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:8px;background:#EDEDE7}
.cols{columns:2;column-gap:24px}
.cols li{break-inside:avoid}
.foot{margin-top:44px;padding-top:16px;border-top:1px solid var(--line);font-size:13px;color:var(--stone)}
.foot a{margin-right:12px}
.hero.ep{max-width:420px}.hero.ep img{aspect-ratio:4/5}
.story.ep{margin-top:22px}
.hook{font-size:19px;font-weight:800;line-height:1.45;letter-spacing:-.01em;margin-bottom:16px}
.story p{font-size:16.5px;line-height:1.85;margin:0 0 16px;text-align:left;letter-spacing:-.005em}
.story b{font-weight:800;background:linear-gradient(transparent 62%,#FFE98A 62%)}
.story h3.sub{font-size:18px;font-weight:800;margin:28px 0 10px;padding-left:10px;border-left:4px solid #2E9150;line-height:1.4}
.story .hashtags{font-size:13px;color:var(--stone);line-height:1.7}
body{word-break:keep-all;overflow-wrap:break-word}
.vids{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px}
.vids figure{margin:0}.vids video{display:block;width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:8px;background:#111}
.vids figcaption{font-size:13px;line-height:1.5;margin-top:6px}.vids figcaption a{color:#888;font-size:12px}
.reels{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.reels a{text-decoration:none;display:block}
.reels .th{display:block;aspect-ratio:4/5;border-radius:8px;overflow:hidden;background:#EDEDE7}
.reels .th img{width:100%;height:100%;object-fit:cover;display:block}
.reels b{display:block;font-size:13px;line-height:1.4;margin-top:6px}
.guide{list-style:none;padding:0;display:grid;gap:8px}
.guide li{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.guide li.pick{border-color:#E8CF3A;background:#FFFBE3}
.guide b{display:block;font-size:15px}
.map{height:280px;border-radius:10px;border:1px solid var(--line);background:#EDEDE7;z-index:0}
.layout{display:block;width:100%;height:auto;border-radius:10px;margin-top:10px;border:1px solid var(--line)}
.src{font-size:12px;color:var(--stone);margin-top:6px}
.btns{display:grid;gap:8px}
.btn{display:block;text-align:center;padding:13px 16px;border-radius:12px;background:var(--ink);color:#fff;text-decoration:none;font-weight:800;font-size:15px}
.btn.sub{background:var(--card);color:var(--ink);border:1px solid var(--line);font-weight:700}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.cards a{text-decoration:none;display:block}
.cards .th{position:relative;display:block;aspect-ratio:1/1;border-radius:10px;overflow:hidden;background:#fff;border:1px solid var(--line)}
.cards .th img{width:100%;height:100%;object-fit:contain;display:block}
.cards .th .badge{position:absolute;right:6px;bottom:6px;font-size:10px;padding:2px 7px}
.cards b{display:block;font-size:13px;font-weight:600;line-height:1.4;margin-top:6px}
.dm{margin-top:30px;padding:14px 16px;border-radius:12px;background:var(--card);border:1px solid var(--line);font-size:15px}
@media (min-width:720px){h1{font-size:32px}.go{display:inline-block;padding:13px 28px}.cards{grid-template-columns:repeat(4,1fr)}}
@media (min-width:900px){
#campmap{height:520px;border-radius:18px;border:1px solid #DCE6DF;margin:6px 0 8px;z-index:0}
.camp-cards{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;padding:0;margin:0 0 8px;list-style:none}
.camp-cards li{margin:0}.camp-cards li::marker{content:''}
.camp-cards a{display:block;text-decoration:none;color:inherit;background:#F5F8F6;border-radius:14px;overflow:hidden;transition:transform .15s,box-shadow .15s}
.camp-cards a:hover{transform:translateY(-3px);box-shadow:0 8px 20px rgba(23,36,29,.12)}
.camp-cards .ph{display:block;aspect-ratio:4/3;background:#E3EEE7}
.camp-cards .ph img{width:100%;height:100%;object-fit:cover;display:block;border-radius:0;margin:0}
.camp-cards b{display:block;padding:10px 12px 0;font-size:15px;line-height:1.35}
.camp-cards small{display:block;padding:2px 12px 12px;color:#2F6B4F;font-weight:700;font-size:13px}
.leaflet-popup-content .pop{display:block;text-decoration:none;color:#17241D;width:200px}
.leaflet-popup-content .pop img{width:200px;height:130px;object-fit:cover;border-radius:8px;display:block;margin:0 0 6px}
.leaflet-popup-content .pop b{display:block;font-size:14px}
.leaflet-popup-content .pop span{display:inline-block;margin-top:6px;background:#2F6B4F;color:#fff;border-radius:999px;padding:4px 12px;font-size:12px;font-weight:700}

/* ── PC 전용 꾸밈 (261222): 순서·버튼·글은 그대로, 보이는 모양만. 폰(899px 이하)에는 안 먹음 ── */
:root{--paper:#EEF3EF;--ink:#17241D;--stone:#5F6D65;--line:#DCE5DF;--card:#FFFFFF}
body{font-family:'Pretendard Variable',Pretendard,-apple-system,system-ui,sans-serif;background:var(--paper)}
.wrap{max-width:920px;margin:28px auto 0;padding:0 56px 120px;background:#fff;border-radius:24px;box-shadow:0 1px 0 var(--line),0 20px 60px rgba(23,36,29,.06)}
.top{margin:0 -56px 40px;padding:20px 56px;background:#2F6B4F;border-radius:24px 24px 0 0;color:#fff}
.top a,.top .ig{color:#fff;font-size:15px}
.top .ig{opacity:.75}
.crumb{display:inline-block;font-size:13px;font-weight:700;color:#2F6B4F;background:#E3EEE7;border-radius:999px;padding:4px 12px;margin-bottom:14px}
.crumb a{color:#2F6B4F}
h1{font-size:46px;font-weight:800;line-height:1.18;letter-spacing:-.045em;margin-bottom:16px}
h2{position:relative;font-size:20px;font-weight:800;letter-spacing:-.03em;border-bottom:0;padding:0 0 0 14px;margin:52px 0 16px}
h2:before{content:'';position:absolute;left:0;top:4px;bottom:4px;width:5px;border-radius:3px;background:#2F6B4F}
.lead{font-size:17px;color:#46544B}
.hook{font-size:22px;color:#2B3A31}
.hero{border-radius:18px;background:#F3F6F3;margin-bottom:26px}
.hero img{aspect-ratio:16/9}
.hero.sq{max-width:460px}.hero.sq img{aspect-ratio:1/1}
.hero.ep img{aspect-ratio:4/5}
.badges{align-items:center;gap:8px}
.badge{border-radius:999px;padding:6px 14px;font-size:13px}
.badge.line{background:#fff;border:1.5px solid #CFDDD4;color:#2F6B4F}
.go,.btn{background:#2F6B4F;border-radius:999px;padding:15px 30px}
.go:hover,.btn:hover,.sticky a:hover{background:#245640}
.btn.sub{background:#fff;color:#2F6B4F;border:1.5px solid #2F6B4F}
.btn.sub:hover{background:#E3EEE7}
.sticky{background:none}
.sticky a{max-width:420px;border-radius:999px;background:#17241D;box-shadow:0 10px 30px rgba(23,36,29,.25)}
dl{grid-template-columns:120px 1fr;background:#F5F8F6;border:0;border-radius:16px;padding:22px 26px;gap:10px 16px}
dt{font-weight:600}
.cols{columns:auto;display:grid;grid-template-columns:repeat(3,1fr);gap:10px;padding:0;list-style:none}
.cols li{margin:0;background:#F5F8F6;border-radius:12px;padding:12px 14px;line-height:1.4}
.cols li::marker{content:''}
.cols li:hover{background:#E3EEE7}
.cols a{text-decoration:none;font-weight:700}
.cols small{display:block;margin-top:2px;color:#2F6B4F;font-weight:700}
.story p{font-size:17px}
.story b{background:linear-gradient(transparent 62%,#D6EBDD 62%)}
.story h3.sub{border-left-color:#2F6B4F}
.guide li{border-radius:14px;border-color:var(--line)}
.guide li.pick{border-color:#2F6B4F;background:#EEF5F0}
.reels{grid-template-columns:repeat(4,1fr);gap:14px}
.cards{grid-template-columns:repeat(5,1fr)}
.cards .th,.reels .th,.pics img,.map,.layout{border-radius:14px}
.pics{grid-template-columns:repeat(3,1fr)}
.tags span{background:#F5F8F6;border:0}
.dm{background:#F5F8F6;border:0;border-radius:16px}
.foot{margin:56px -56px 0;padding:24px 56px 0;border-top:1px solid var(--line)}
.foot a{color:var(--stone);text-decoration:none}
.foot a:hover{color:#2F6B4F}
}
/* 캠핑요리(직접 만든 메뉴) 페이지 */
.hero.v{max-width:480px}
.hero.v video,.hero.v img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover}
.hero.v figcaption{font-size:12px;color:var(--stone);padding:8px 12px;background:var(--card);border-top:1px solid var(--line)}
.chips{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0}
.chips li{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:6px 12px;font-size:15px;font-weight:600}
.steps{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;list-style:none;padding:0}
.steps li{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.steps img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover}
.steps p{padding:10px 12px 12px;font-size:15px;line-height:1.45;font-weight:600}
.steps i{display:inline-block;min-width:22px;height:22px;line-height:22px;text-align:center;border-radius:50%;background:var(--stamp);font-size:12px;font-style:normal;font-weight:800;margin-right:6px}
.rcp{padding-left:22px;font-size:15px}
.rcp li{margin:6px 0}
.shots{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.shots img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:12px}
.buy{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;list-style:none;padding:0;justify-items:stretch;text-align:left}
.buy li{margin:0}
.buy a{display:block;height:100%;text-decoration:none;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.buy img{display:block;width:100%;aspect-ratio:1/1;object-fit:contain;background:#fff}
.buy .k{display:inline-block;margin:6px 6px 2px;padding:0 6px;border-radius:999px;background:var(--stamp);font-size:11px;font-weight:700}
.buy .n{margin:0 7px 8px;font-size:11.5px;line-height:1.35;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.fine{font-size:12px;color:var(--stone);margin-top:10px}
.jump a{color:inherit;text-decoration:none}
.mpart{scroll-margin-top:70px}
.mpart h2 .badge{font-size:11px;padding:3px 9px;vertical-align:middle;letter-spacing:0}
.mpart h3{font-size:16px;font-weight:800;margin:26px 0 10px}
.mlab{font-size:14px;font-weight:800;color:#2F6B4F;margin:16px 0 4px}
.used{margin:0;font-size:15px}
.used dt{font-weight:800;margin:0}
.used dd{margin:0;color:#46544B}
.froms{list-style:none;padding:0;font-size:15px}
.froms li{margin:8px 0;display:flex;align-items:center}
.froms a{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.froms b{font-size:11px;background:#15181A;color:#fff;border-radius:999px;padding:2px 8px;margin-left:6px;flex:none}
.mcards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.mcards a{text-decoration:none;display:block}
.mcards .th{display:block;aspect-ratio:4/5;border-radius:10px;overflow:hidden;background:#EDEDE7}
.mcards .th img{width:100%;height:100%;object-fit:cover;display:block}
.mcards b{display:block;font-size:13px;font-weight:600;line-height:1.4;margin-top:6px}
@media (min-width:720px){.steps{grid-template-columns:repeat(3,1fr)}.buy,.mcards{grid-template-columns:repeat(4,minmax(0,1fr))}}
.mcards.r3{grid-template-columns:repeat(3,minmax(0,1fr))}
"""


def track_js(path, title):
    """방문 기록: 바깥(구글·네이버 등)에서 왔으면 어디서 왔는지, 검색어가 주소에 실려 오면 그것도 (네이버 일부)"""
    return ("<script>(function(){try{var r=document.referrer,h='',q='';try{var u=new URL(r);h=u.hostname.toLowerCase();"
            "q=u.searchParams.get('query')||u.searchParams.get('q')||''}catch(e){}"
            "var s=!r?'direct':/kydz\\.kr$/.test(h)?'':/google/.test(h)?'구글':/naver/.test(h)?'네이버':/daum|kakao/.test(h)?'다음/카카오':"
            "/bing/.test(h)?'빙':/instagram|ig\\.me/.test(h)?'인스타그램':/threads/.test(h)?'스레드':h;"
            "var ua=navigator.userAgent||'',d=/iPad|Tablet/i.test(ua)?'tablet':/Mobile|Android|iPhone|iPod|Phone/i.test(ua)?'mobile':'desktop';"
            f"var o={{type:'pageview',path:{json.dumps(path)},title:{json.dumps(title, ensure_ascii=False)},device:d,"
            "lang:String(navigator.language||'').slice(0,2).toLowerCase()};if(s)o.referrer=s;if(q)o.context=('검색어 '+q).slice(0,100);"
            "var b=JSON.stringify(o);if(!(navigator.sendBeacon&&navigator.sendBeacon("
            f"{json.dumps(STATS_URL)},new Blob([b],{{type:'text/plain;charset=UTF-8'}}))))fetch({json.dumps(STATS_URL)},"
            "{method:'POST',body:b,keepalive:true,mode:'cors',credentials:'omit',headers:{'Content-Type':'text/plain;charset=UTF-8'}})}catch(e){}})();</script>"
            + NENEP_KEYS)


def page(*, title, desc, canonical, og_image, cta, track, body, jsonld=None, og_type='article', back=None):
    """cta: (버튼 글자, 사이트 안 주소) — 본문 안 큰 버튼 + 화면 아래 고정 버튼. track: (통계 경로, 이름)"""
    ld = ''
    for obj in [PERSON] + list(jsonld or []):
        ld += '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>\n'
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{e(og_image)}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{e(og_image)}">
<link rel="icon" href="{SITE}/favicon.ico">
{ld}<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<div class="top"><a href="{SITE}{(back or ("", "/"))[1]}">← {(back or (BRAND,))[0]}</a><a class="ig" href="{IG}" rel="noopener" target="_blank">@kyd_zm</a></div>
{body}
<div class="foot">
<a href="{SITE}/">홈</a><a href="{SITE}/camps/">다녀온 캠핑장</a><a href="{SITE}/gear/">캠핑용품</a><a href="{SITE}/menus/">캠핑요리</a><a href="{SITE}/foods/">추천 먹거리</a><a href="{SITE}/series/">시리즈</a>
<p>6년차 부부캠퍼 공대남자가 직접 다녀오고 써 본 것만 기록합니다.</p>
</div>
</div>
<div class="sticky"><a href="{e(SITE + cta[1])}">{e(cta[0])} →</a></div>
{track_js(*track)}
</body>
</html>
"""


def breadcrumb(items):
    return {
        '@context': 'https://schema.org', '@type': 'BreadcrumbList',
        'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u}
                            for i, (n, u) in enumerate(items)],
    }


# ─── 캠핑장 ──────────────────────────────────────────────────────────
LINK_TYPES = ['reserve', 'discount', 'event', 'homepage', 'naver_blog', 'etc']
LINK_LABEL = {'reserve': '예약하기', 'discount': '할인 받기', 'event': '이벤트', 'homepage': '캠핑장 홈페이지',
              'naver_blog': '네이버 블로그 후기', 'etc': '링크'}


def story_html(p):
    """본문 한 단락 → HTML. '■ '로 시작하면 소제목, **굵게**, #해시태그 줄은 작게 (261202 사용자 '글자 문단정렬·서식')"""
    if p.startswith('■'):
        return f'<h3 class="sub">{e(p.lstrip("■ ").strip())}</h3>'
    if p.startswith('#'):
        return f'<p class="hashtags">{e(p)}</p>'
    h = '<br>'.join(e(l) for l in p.split('\n'))
    h = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', h)
    return f'<p>{h}</p>'


def story_paras(story):
    return [p.strip() for p in re.split(r'\n\s*\n', str(story or '')) if p.strip()]


def camp_links(c, plat):
    """links[] 를 type 순서로. 예약 버튼은 예약처 배지 색. links 에 예약이 없으면 기존 url 로 예약 버튼"""
    out = []
    for l in (c.get('links') or []):
        if not isinstance(l, dict) or not (l.get('url') or '').strip():
            continue
        t = l.get('type') if l.get('type') in LINK_TYPES else 'etc'
        color = ''
        if t == 'reserve':
            p = platform_of(l['url'])
            color = BOOK_COLOR.get(plat if p == '예약 사이트' else p, '')
        out.append((t, (l.get('label') or '').strip() or LINK_LABEL[t], l['url'].strip(), color))
    if c.get('url') and not any(t == 'reserve' for t, *_ in out):
        out.append(('reserve', '예약 페이지 열기', c['url'], BOOK_COLOR.get(plat, '')))
    out.sort(key=lambda x: LINK_TYPES.index(x[0]))
    return out


def product_card(p, hub, slugs):
    img = f'<img src="{e(abs_img(p.get("thumb")))}" alt="" loading="lazy">' if p.get('thumb') else ''
    if p.get('source') and p.get('url'):
        img += f'<span class="badge" style="background:{SELLER_COLOR.get(p["source"], "#9e9e9e")}">{e(p["source"])}</span>'
    return f'<a href="{url_of(hub, slugs[p["id"]])}"><span class="th">{img}</span><b>{e(p["name"])}</b></a>'


MAP_JS = """<script>(function(){var m=document.getElementById('map');if(!m)return;var done=0;function go(){if(done)return;done=1;
var l=document.createElement('link');l.rel='stylesheet';l.href='https://unpkg.com/leaflet@1.9.4/dist/leaflet.css';document.head.appendChild(l);
var s=document.createElement('script');s.src='https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';s.onload=function(){var a=+m.dataset.lat,b=+m.dataset.lng;
var map=L.map(m,{scrollWheelZoom:false}).setView([a,b],11);L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'&copy; OpenStreetMap'}).addTo(map);
L.marker([a,b]).addTo(map).bindPopup(m.dataset.name);};document.head.appendChild(s);}
if(document.readyState==='complete')go();else window.addEventListener('load',go);})();</script>"""


def camp_page(c, slug, by_region, slugs, eps_by_camp, products, ep_pages):
    name, region = c['name'], c.get('region') or ''
    visits = int(c.get('visits') or 0)
    addr = c.get('address') or ''
    info = c.get('info') if isinstance(c.get('info'), dict) else {}
    checkin = info.get('checkin') or c.get('checkin') or ''
    checkout = info.get('checkout') or c.get('checkout') or ''
    facilities = [f for f in (info.get('facilities') or []) if f]
    notes = [n.strip(' -·•') for n in (c.get('notes') or '').split('\n') if n.strip()]
    extras = c.get('extras') or []
    imgs = [x for x in ([c.get('main_img')] + (c.get('imgs') or [])) if x]
    imgs = list(dict.fromkeys(imgs))
    plat = '그래가 파트너스' if c.get('graega') else platform_of(c.get('url'))

    where = addr or (region + ' 지역' if region else '')
    lead = f"{name}{josa(name, '은는')} {where}에 있는 캠핑장입니다." if where else f"{name} 방문 기록입니다."
    if visits > 0:
        lead += f" 공대남자가 직접 {visits}번 다녀온 곳입니다."
    if c.get('pick'):
        lead += ' 공대남자가 추천하는 캠핑장입니다.'

    desc_bits = [f"{name}"]
    if region:
        desc_bits.append(f"{region}")
    if visits:
        desc_bits.append(f"{visits}회 방문")
    if extras:
        desc_bits.append('·'.join(extras[:4]))
    desc = ' | '.join(desc_bits) + '. ' + (notes[0] if notes else '6년차 부부캠퍼가 직접 다녀온 캠핑장 기록.')
    desc = desc[:150]

    rows = []
    if region:
        rows.append(('지역', region))
    if addr:
        rows.append(('주소', addr))
    if checkin or checkout:
        rows.append(('입실 · 퇴실', f"{checkin or '-'} / {checkout or '-'}"))
    for k, label in (('manner', '매너타임'), ('pets', '반려동물'), ('max_people', '최대 인원')):
        if str(info.get(k) or '').strip():
            rows.append((label, str(info[k]).strip()))
    if facilities:
        rows.append(('편의시설', ' · '.join(facilities)))
    for k, label in (('season', '운영'), ('notice', '안내')):
        if str(info.get(k) or '').strip():
            rows.append((label, str(info[k]).strip()))
    if visits:
        rows.append(('방문 횟수', f"{visits}회"))
    if plat:
        rows.append(('예약', plat))
    dl = ''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k, v in rows)
    src = info.get('source') if isinstance(info.get('source'), dict) else {}
    src_line = ''
    if src.get('platform') or src.get('checked_at'):
        src_line = '출처: ' + ' · '.join(x for x in (src.get('platform'), (src.get('checked_at') or '') + ' 확인' if src.get('checked_at') else '') if x)
    links = camp_links(c, plat)

    badges = []
    if c.get('pick'):
        badges.append('<span class="badge pick">★ PICK</span>')
    if region:
        badges.append(f'<span class="badge line">{e(region)}</span>')
    if visits:
        badges.append(f'<span class="badge line">{visits}회 방문</span>')
    if plat:
        badges.append(f'<span class="badge" style="background:{BOOK_COLOR.get(plat, "#9e9e9e")}">{e(plat)}</span>')
    hook = (c.get('hook') or '').strip()
    paras = story_paras(c.get('story'))
    if paras:
        body_paras = [x for x in paras if not x.startswith(('■', '#'))] or paras
        desc = re.sub(r'\s+', ' ', body_paras[0].replace('**', ''))[:120]

    # 1) 히어로 + 제목 + 배지 + 훅
    body = [f'<p class="crumb"><a href="{SITE}/camps/">다녀온 캠핑장</a> · {e(region)}</p>']
    if imgs:
        body.append(f'<div class="hero"><img src="{e(abs_img(imgs[0]))}" alt="{e(name)}"></div>')
    body += [f'<h1>{e(name)}</h1>', f'<div class="badges">{"".join(badges)}</div>' if badges else '',
             f'<p class="hook">{e(hook)}</p>' if hook else f'<p class="lead">{e(lead)}</p>']

    # 2) 릴스 — 썸네일 카드 + 인스타 링크 (외부 embed 스크립트 없음)
    # mp4(직접 올린 영상 파일, R2)가 있으면 페이지 안에서 재생 + VideoObject — docs/video.md (261031)
    vids = [dict(t=v.get('title') or '영상', u=clean_ig(v.get('url')), th=v.get('thumb') or (imgs[0] if imgs else ''),
                 mp4=v.get('mp4') or '', day=(v.get('uploaded') or '')[:10])
            for v in (c.get('videos') or []) if isinstance(v, dict) and v.get('url')]
    vids += [dict(v, u=clean_ig(v['u']), th=v['th'] or (imgs[0] if imgs else '')) for v in eps_by_camp.get(c['id'], [])]
    seen, reels = set(), []
    for v in vids:
        if v['u'] not in seen:
            seen.add(v['u'])
            reels.append(v)
    played = [v for v in reels if v['mp4']]
    if played:
        body.append('<h2>영상</h2><div class="vids">' + ''.join(
            f'<figure><video controls playsinline preload="none" src="{e(v["mp4"])}"'
            + (f' poster="{e(abs_img(v["th"]))}"' if v['th'] else '') + '></video>'
            f'<figcaption><b>{e(v["t"])}</b> <a href="{e(v["u"])}" rel="nofollow noopener" target="_blank">인스타그램에서 보기 →</a></figcaption></figure>'
            for v in played) + '</div>')
    rest = [v for v in reels if not v['mp4']]
    if rest:
        body.append(('<h2>릴스</h2>' if not played else '<h2>다른 릴스</h2>') + '<div class="reels">' + ''.join(
            f'<a href="{e(v["u"])}" rel="nofollow noopener" target="_blank"><span class="th">'
            + (f'<img src="{e(abs_img(v["th"]))}" alt="" loading="lazy">' if v['th'] else '')
            + f'</span><b>{e(v["t"])}</b></a>' for v in rest) + '</div>')

    # 그 영상의 글 페이지(series/…)로 가는 내부 링크 — 구글이 영상 페이지를 찾아가는 길 (261210)
    texts = [ep_pages[v['u']] for v in reels if v['u'] in ep_pages]
    if texts:
        body.append('<h2>영상 글로 보기</h2><ul>' + ''.join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in texts) + '</ul>')

    # 3) 본문 (빈 줄 = 단락, 마크다운 처리 없음)
    if paras:
        body.append('<h2>다녀온 이야기</h2><div class="story">' + ''.join(story_html(p) for p in paras) + '</div>')

    # 4) 존별 가이드 + 배치도 (pick 먼저)
    guide = [g for g in (c.get('guide') or []) if isinstance(g, dict) and (g.get('zone') or g.get('text'))]
    guide.sort(key=lambda g: not g.get('pick'))
    layouts = [p for p in (c.get('layout_imgs') or []) if p]
    if guide or layouts:
        h = '<h2>존별 가이드</h2>'
        if guide:
            h += '<ul class="guide">' + ''.join(
                f'<li{" class=pick" if g.get("pick") else ""}><b>{"★ " if g.get("pick") else ""}{e(g.get("zone"))}</b>'
                f'{e(g.get("text"))}</li>' for g in guide) + '</ul>'
        h += ''.join(f'<img class="layout" src="{e(abs_img(p))}" alt="{e(name)} 배치도" loading="lazy">' for p in layouts)
        body.append(h)

    # 5) 정보
    if dl or extras:
        h = '<h2>정보</h2>'
        if dl:
            h += f'<dl>{dl}</dl>'
        if src_line:
            h += f'<p class="src">{e(src_line)}</p>'
        if extras:
            h += '<p class="tags" style="margin-top:12px">' + ''.join(f'<span>{e(t)}</span>' for t in extras) + '</p>'
        body.append(h)
    # 5-1) 지도 — camp.html과 같은 Leaflet+OSM, 페이지를 다 읽은 뒤 불러옴 (261202 사용자 "지도위치도 넣고")
    if c.get('lat') and c.get('lng'):
        body.append(f'<h2>위치</h2><div id="map" class="map" data-lat="{e(c["lat"])}" data-lng="{e(c["lng"])}" data-name="{e(name)}"></div>'
                    + (f'<p class="src">{e(addr)}</p>' if addr else '') + MAP_JS)

    # 6) 링크 · 이때 쓴 장비 · 먹은 것
    # 주 버튼은 공대남자 홈페이지 — 예약·링크는 작은 버튼으로 (261202 사용자 "예약페이지 열기보다 공대남자 홈페이지 보기가 주야")
    body.append(f'<a class="go" href="{e(SITE)}/#camps">공대남자 홈페이지에서 다른 캠핑장 보기 →</a>')
    if links:
        body.append('<h2>예약·링크</h2><div class="btns">' + ''.join(
            f'<a class="btn sub" href="{e(u)}" rel="nofollow noopener" target="_blank">{e(lb)} →</a>'
            for t, lb, u, color in links) + '</div>')
    for head, ids, rows, hub in (('이때 쓴 장비', c.get('gear'), products['items'], 'gear'),
                                 ('이때 먹은 것', c.get('foods'), products['foods'], 'foods')):
        cards = [rows[i] for i in (ids or []) if i in rows]
        if cards:
            body.append(f'<h2>{head}</h2><div class="cards">' + ''.join(product_card(p, hub, products['slugs'][hub]) for p in cards) + '</div>')

    # 7) 메모
    if notes:
        body.append('<h2>다녀와서 남긴 메모</h2><ul>' + ''.join(f'<li>{e(n)}</li>' for n in notes) + '</ul>')
    # 8) 사진 전체
    if len(imgs) > 1:
        body.append('<h2>사진</h2><div class="pics">' + ''.join(
            f'<img src="{e(abs_img(p))}" alt="{e(name)} 사진 {i + 2}" loading="lazy">' for i, p in enumerate(imgs[1:])) + '</div>')
    # 9) 같은 지역 목록은 넣지 않는다 (261104 사용자)
    # 10) DM 안내 (가이드가 없을 때만)
    if c.get('dm') and not guide:
        kw = (c.get('dm_keyword') or '').strip()
        msg = f"더 자세한 추천 자리·배치도는 인스타 DM '{kw}'" if kw else '더 자세한 추천 자리·배치도는 인스타 DM으로 물어봐 주세요'
        body.append(f'<p class="dm"><a href="{IG}" rel="noopener" target="_blank">{e(msg)} →</a></p>')

    canonical = url_of('camps', slug)
    ld = {'@context': 'https://schema.org', '@type': 'Campground', 'name': name, 'url': canonical,
          'description': desc}
    if addr:
        ld['address'] = {'@type': 'PostalAddress', 'streetAddress': addr, 'addressRegion': region, 'addressCountry': 'KR'}
    if c.get('lat') and c.get('lng'):
        ld['geo'] = {'@type': 'GeoCoordinates', 'latitude': c['lat'], 'longitude': c['lng']}
    if imgs:
        ld['image'] = [abs_img(p) for p in imgs[:4]]
    if checkin:
        ld['checkinTime'] = checkin
    if checkout:
        ld['checkoutTime'] = checkout
    if info.get('pets'):
        ld['petsAllowed'] = str(info['pets']).strip() != '불가'
    if facilities:
        ld['amenityFeature'] = [{'@type': 'LocationFeatureSpecification', 'name': f, 'value': True} for f in facilities]
    same = list(dict.fromkeys(u for t, _, u, _ in links if t in ('reserve', 'homepage')))
    if same:
        ld['sameAs'] = same
    # 동영상 표시는 페이지에서 실제로 재생되는 영상만 (인스타 링크 카드는 구글이 영상으로 보지 않음 — 서치 콘솔 경고 261031)
    vo = [{'@type': 'VideoObject', 'name': v['t'], 'description': f"{name} — {v['t']}. 공대남자가 직접 다녀와 찍은 영상.",
           'thumbnailUrl': abs_img(v['th']), 'uploadDate': v['day'], 'contentUrl': v['mp4']}
          for v in played if v['th'] and v['day']]
    if vo:
        ld['video'] = vo
    title = f"{name} — {hook} | {BRAND}" if hook else f"{name} 후기·정보 | {BRAND}"
    return page(title=title, desc=desc, canonical=canonical,
                og_image=abs_img(imgs[0]) if imgs else OG_DEFAULT,
                cta=('공대남자 홈페이지로', '/#camps'), track=(f"/search/camps/{c['id']}", name),
                body='\n'.join(b for b in body if b),
                jsonld=[ld, breadcrumb([('홈', SITE + '/'), ('다녀온 캠핑장', SITE + '/camps/'), (name, canonical)])])


# ─── 캠핑용품 · 먹거리 ───────────────────────────────────────────────
def gear_specs():
    try:
        return load('gear_specs')
    except FileNotFoundError:
        return {}


GEAR_SPECS = None


def product_page(p, slug, kind, cat_label, siblings, slugs):
    name = p['name']
    is_gear = kind == 'gear'
    section_name = '캠핑용품' if is_gear else '추천 먹거리'
    if is_gear:
        lead = f"공대남자가 캠핑에서 실제로 쓰는 {cat_label} 장비, {name}입니다."
        desc = f"{name} — 6년차 부부캠퍼 공대남자가 실제로 챙겨 다니는 {cat_label} 캠핑용품."
    else:
        lead = f"캠핑 가서 먹어 본 {name}입니다. 다시 살 만했던 것만 기록합니다."
        desc = f"{name} — 6년차 부부캠퍼 공대남자가 캠핑에서 먹어 보고 다시 살 만했던 먹거리."
    if p.get('pick'):
        lead += ' 공대남자 추천 제품입니다.'
    if p.get('desc'):
        desc = (desc + ' ' + p['desc'])[:150]

    rows = [('분류', cat_label)] if cat_label else []
    if p.get('source') and p.get('url'):
        rows.append(('판매처', p['source']))
    dl = ''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k, v in rows)
    target = f"/?ref=search#{'items' if is_gear else 'foods'}/{p['id']}"
    hub = 'gear' if is_gear else 'foods'
    badges = []
    if p.get('pick'):
        badges.append('<span class="badge pick">★ PICK</span>')
    if cat_label:
        badges.append(f'<span class="badge line">{e(cat_label)}</span>')
    if p.get('source') and p.get('url'):
        badges.append(f'<span class="badge" style="background:{SELLER_COLOR.get(p["source"], "#9e9e9e")}">{e(p["source"])}</span>')
    body = [f'<p class="crumb"><a href="{SITE}/{hub}/">{section_name}</a>{(" · " + e(cat_label)) if cat_label else ""}</p>']
    if p.get('thumb'):
        body.append(f'<div class="hero sq"><img src="{e(abs_img(p["thumb"]))}" alt="{e(name)}"></div>')
    body.append(f'<h1>{e(name)}</h1>')
    if badges:
        body.append(f'<div class="badges">{"".join(badges)}</div>')
    body.append(f'<p class="lead">{e(lead)}</p>')
    if p.get('desc'):
        body.append(f'<p>{e(p["desc"])}</p>')
    body.append(f'<a class="go" href="{e(SITE + target)}">공대남자의 캠핑이야기에서 보기</a>')
    if dl:
        body.append(f'<h2>정보</h2><dl>{dl}</dl>')
    global GEAR_SPECS
    if GEAR_SPECS is None:
        GEAR_SPECS = gear_specs()
    sp = GEAR_SPECS.get(p['id']) if is_gear else None
    if sp and sp.get('rows'):
        body.append('<h2>제품 스펙</h2><dl class="spec">' + ''.join(
            f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k, v in sp['rows']) + '</dl>'
            + '<p class="src">제조사·판매처 공개 자료 기준' + (f' ({e(sp["note"])})' if sp.get('note') else '') + '</p>')
    if p.get('video'):
        body.append(f'<h2>관련 영상</h2><p><a href="{e(clean_ig(p["video"]))}" rel="nofollow noopener" target="_blank">인스타그램에서 보기</a></p>')
    sib = [x for x in siblings if x['id'] != p['id']][:12]
    if sib:
        head = f'{cat_label} 다른 용품' if is_gear else '다른 추천 먹거리'
        body.append(f'<h2>{e(head)}</h2><ul class="cols">' + ''.join(
            f'<li><a href="{url_of(hub, slugs[x["id"]])}">{e(x["name"])}</a></li>' for x in sib) + '</ul>')

    canonical = url_of(hub, slug)
    # Product가 아니라 '이 물건에 대한 페이지'(WebPage + about) — 파는 곳이 아니라 가격(offers)·리뷰 별점이 없어서
    # Product로 두면 서치 콘솔 '제품 스니펫: offers·review·aggregateRating 필요' 오류가 남 (261103). 없는 가격·별점은 지어 넣지 않는다.
    about = {'@type': 'Thing', 'name': name}
    if p.get('thumb'):
        about['image'] = abs_img(p['thumb'])
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': name, 'url': canonical, 'description': desc, 'about': about}
    if p.get('thumb'):
        ld['primaryImageOfPage'] = abs_img(p['thumb'])
    if cat_label:
        ld['keywords'] = cat_label
    return page(title=f"{name} | {BRAND}", desc=desc, canonical=canonical,
                og_image=abs_img(p.get('thumb')) or OG_DEFAULT, cta=('공대남자의 캠핑이야기에서 보기', target),
                track=(f"/search/{hub}/{p['id']}", name), body='\n'.join(body),
                jsonld=[ld, breadcrumb([('홈', SITE + '/'), (section_name, SITE + f'/{hub}/'), (name, canonical)])])


# ─── 시리즈 ──────────────────────────────────────────────────────────
def series_eps(s):
    """공개된 회차. 회차 순서로 보여 주는 시리즈는 번호 큰 순, 나머지는 최근 등록 순 (사이트의 random은 검색용 페이지에선 고정)"""
    eps = [x for x in pub(s.get('eps') or []) if x.get('url') and x.get('title')]
    num = lambda x: int(x.get('ep') or 0)
    if s.get('sort') == 'ep_desc':
        return sorted(eps, key=num, reverse=True)
    return sorted(eps, key=lambda x: (kst_date(x['created_at']) if x.get('created_at') else '', num(x)), reverse=True)


EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u20E3]')   # 주소에서 그림문자 빼기


def ep_no(x):
    n = int(x.get('ep') or 0)
    return f'EP.{n:02d}' + (f'-{x["ep_sub"]}' if x.get('ep_sub') else '') if n else ''


def ep_url(s_slug, e_slug):
    return f"{SITE}/series/{quote(s_slug)}/{quote(e_slug)}/"


def ep_card(x, href, outside=False):
    img = f'<img src="{e(abs_img(x.get("thumb")))}" alt="{e(x["title"])}" loading="lazy">' if x.get('thumb') else ''
    attr = ' rel="nofollow noopener" target="_blank"' if outside else ''
    return f'<a href="{e(href)}"{attr}><span class="th">{img}</span><b>{e((ep_no(x) + " " + x["title"].strip()).strip())}</b></a>'


def camp_rows(ids, camps_by_id, camp_slugs):
    rows = ''
    for cid in ids:
        c = camps_by_id[cid]
        bits = [c.get('region') or '', f"{int(c['visits'])}회 방문" if int(c.get('visits') or 0) else '']
        hook = (c.get('hook') or '').strip()
        rows += (f'<li><b><a href="{url_of("camps", camp_slugs[cid])}">{e(c["name"])}</a></b>'
                 + e(' · '.join(b for b in bits if b)) + (f'<br>{e(hook)}' if hook else '') + '</li>')
    return f'<ul class="guide">{rows}</ul>'


def ep_page(s, s_slug, x, e_slug, st, eps, e_slugs, camps_by_id, camp_slugs):
    """영상 한 편. 본문은 인스타에 올린 글(끝난 이벤트·댓글/DM 안내는 뺀 것) 그대로, 광고·협찬 표시는 배지로 항상 보이게"""
    title, name = x['title'].strip(), s['name']
    paras = story_paras(st['story'])
    flat = re.sub(r'\s+', ' ', ' '.join(paras)).strip()
    desc = flat if len(flat) <= 140 else flat[:139] + '…'
    canonical = ep_url(s_slug, e_slug)
    insta = clean_ig(x['url'])
    badges = [f'<span class="badge line">{e(ep_no(x))}</span>'] if ep_no(x) else []
    if st.get('ad'):
        badges.insert(0, f'<span class="badge">{e(st["ad"])}</span>')
    if st.get('day'):
        badges.append(f'<span class="badge line">{e(st["day"].replace("-", "."))} 올림</span>')
    body = [f'<p class="crumb"><a href="{SITE}/series/">시리즈</a> · <a href="{url_of("series", s_slug)}">{e(name)}</a></p>',
            f'<h1>{e(title)}</h1>', f'<div class="badges">{"".join(badges)}</div>' if badges else '']
    if x.get('thumb'):
        body.append(f'<div class="hero ep"><a href="{e(insta)}" rel="nofollow noopener" target="_blank">'
                    f'<img src="{e(abs_img(x["thumb"]))}" alt="{e(title)}"></a></div>')
    body.append(f'<div class="btns"><a class="btn sub" href="{e(insta)}" rel="nofollow noopener" target="_blank">인스타그램에서 보기 →</a></div>')
    body.append('<div class="story ep">' + ''.join(story_html(p) for p in paras)
                + (f'<p class="hashtags">{e(st["tags"])}</p>' if st.get('tags') else '') + '</div>')
    if x.get('camp_id') in camps_by_id:
        body.append('<h2>여기에 나온 캠핑장</h2>' + camp_rows([x['camp_id']], camps_by_id, camp_slugs))
    sib = [y for y in eps if y['id'] != x['id'] and y['id'] in e_slugs]
    if sib:
        i = [y['id'] for y in eps if y['id'] in e_slugs].index(x['id'])
        sib = (sib[i:] + sib[:i])[:6]   # 바로 다음 편부터 이어지게
        body.append(f'<h2>{e(name)} 다른 편</h2><div class="reels">'
                    + ''.join(ep_card(y, ep_url(s_slug, e_slugs[y['id']])) for y in sib) + '</div>')
    ld = {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': title, 'url': canonical, 'description': desc,
          'mainEntityOfPage': canonical, 'articleSection': name, 'author': {'@id': SITE + '/#person', '@type': 'Person', 'name': '공대남자'}}
    if st.get('day'):
        ld['datePublished'] = st['day']
    if x.get('thumb'):
        ld['image'] = [abs_img(x['thumb'])]
    return page(title=f"{title} — {name} | {BRAND}", desc=desc, canonical=canonical, og_image=abs_img(x.get('thumb')) or OG_DEFAULT,
                cta=('공대남자의 캠핑이야기에서 보기', '/?ref=search#series'), track=(f"/search/series/{x['id']}", title),
                body='\n'.join(b for b in body if b),
                jsonld=[ld, breadcrumb([('홈', SITE + '/'), ('시리즈', SITE + '/series/'), (name, url_of('series', s_slug)), (title, canonical)])])


def series_page(s, slug, eps, e_slugs, camps_by_id, camp_slugs, others, slugs):
    name = s['name']
    titles = [x['title'].strip() for x in eps]
    lead = f"6년차 부부캠퍼 공대남자의 '{name}' 시리즈 {len(eps)}편을 한곳에 모았습니다."
    desc = f"{name} {len(eps)}편 — " + ' / '.join(titles)
    desc = desc if len(desc) <= 150 else desc[:149] + '…'
    body = [f'<p class="crumb"><a href="{SITE}/series/">시리즈</a></p>', f'<h1>{e(name)}</h1>', f'<p class="lead">{e(lead)}</p>']

    def card(x):
        if x['id'] in e_slugs:
            return ep_card(x, ep_url(slug, e_slugs[x['id']]))
        return ep_card(x, clean_ig(x['url']), outside=True)   # 본문이 아직 없는 회차는 원래 링크로
    body.append(f'<h2>전체 {len(eps)}편</h2><div class="reels">' + ''.join(card(x) for x in eps) + '</div>')

    # 회차에 연결된 캠핑장 → 그 캠핑장의 검색용 페이지로
    seen = list(dict.fromkeys(x['camp_id'] for x in eps if x.get('camp_id') in camps_by_id))
    if seen:
        body.append(f'<h2>이 시리즈에 나온 캠핑장 {len(seen)}곳</h2>' + camp_rows(seen, camps_by_id, camp_slugs))
    body.append(f'<a class="go" href="{SITE}/?ref=search#series">공대남자의 캠핑이야기에서 보기</a>')
    if others:
        body.append('<h2>다른 시리즈</h2><ul class="cols">' + ''.join(
            f'<li><a href="{url_of("series", slugs[x["id"]])}">{e(x["name"])}</a></li>' for x in others) + '</ul>')

    canonical = url_of('series', slug)
    og = next((abs_img(x['thumb']) for x in eps if x.get('thumb')), OG_DEFAULT)
    # 영상이 이 페이지에서 재생되지 않으므로 VideoObject는 넣지 않는다 (캠핑장 페이지와 같은 이유, 261031)
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': name, 'url': canonical, 'description': desc,
          'author': {'@id': SITE + '/#person'}}
    return page(title=f"{name} {len(eps)}편 모음 | {BRAND}", desc=desc, canonical=canonical, og_image=og,
                cta=('공대남자의 캠핑이야기에서 보기', '/?ref=search#series'), track=(f"/search/series/{s['id']}", name),
                body='\n'.join(body),
                jsonld=[ld, breadcrumb([('홈', SITE + '/'), ('시리즈', SITE + '/series/'), (name, canonical)])])


# ─── 목록 페이지 ─────────────────────────────────────────────────────
CAMPS_PC_JS = """<script>(function(){if(window.innerWidth<900)return;var D=__DATA__;
var by={};D.forEach(function(c){by[c.u]=c;});
var go=document.querySelector('.wrap .go');var m=document.createElement('div');m.id='campmap';
var h=document.createElement('h2');h.textContent='지도로 보기';go.parentNode.insertBefore(h,go.nextSibling);h.parentNode.insertBefore(m,h.nextSibling);
document.querySelectorAll('ul.cols').forEach(function(ul){ul.className='camp-cards';ul.querySelectorAll('li').forEach(function(li){
var a=li.querySelector('a');var c=by[a.getAttribute('href')];if(!c)return;
li.innerHTML='<a href="'+c.u+'"><span class="ph">'+(c.i?'<img src="'+c.i+'" alt="" loading="lazy">':'')+'</span><b></b><small></small></a>';
li.querySelector('b').textContent=c.n;li.querySelector('small').textContent=(c.v?c.v+'회 다녀옴':'')+(c.r?' · '+c.r:'');});});
var l=document.createElement('link');l.rel='stylesheet';l.href='https://unpkg.com/leaflet@1.9.4/dist/leaflet.css';document.head.appendChild(l);
var s=document.createElement('script');s.src='https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';s.onload=function(){
var map=L.map(m,{scrollWheelZoom:false}).setView([36.3,127.8],7);L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'&copy; OpenStreetMap'}).addTo(map);
var b=[];D.forEach(function(c){if(!c.a)return;b.push([c.a,c.o]);var p=document.createElement('a');p.href=c.u;p.className='pop';
p.innerHTML=(c.i?'<img src="'+c.i+'" alt="">':'')+'<b></b><span>자세히 보기</span>';p.querySelector('b').textContent=c.n;
L.circleMarker([c.a,c.o],{radius:8,color:'#fff',weight:2,fillColor:'#2F6B4F',fillOpacity:1}).addTo(map).bindPopup(p,{minWidth:200});});
if(b.length)map.fitBounds(b,{padding:[30,30]});};document.head.appendChild(s);})();</script>"""


def camps_pc_js(camps, cs):
    rows = []
    for c in camps:
        imgs = [x for x in ([c.get('main_img')] + (c.get('imgs') or [])) if x]
        rows.append({'u': url_of('camps', cs[c['id']]), 'n': c.get('name', ''), 'i': abs_img(imgs[0]) if imgs else '',
                     'v': int(c.get('visits') or 0), 'r': c.get('region', ''),
                     'a': c.get('lat') or 0, 'o': c.get('lng') or 0})
    return CAMPS_PC_JS.replace('__DATA__', json.dumps(rows, ensure_ascii=False).replace('</', '<\\/'))


def hub_page(*, hub, title, h1, lead, groups, redirect, slugs, extra=lambda x: ''):
    body = [f'<h1>{e(h1)}</h1>', f'<p class="lead">{e(lead)}</p>',
            f'<a class="go" href="{SITE}/{redirect.lstrip("/")}">공대남자의 캠핑이야기에서 보기</a>']
    for label, rows in groups:
        if not rows:
            continue
        body.append(f'<h2>{e(label)}</h2><ul class="cols">' + ''.join(
            f'<li><a href="{url_of(hub, slugs[x["id"]])}">{e(x["name"])}</a>{extra(x)}</li>' for x in rows) + '</ul>')
    canonical = f'{SITE}/{hub}/'
    return page(title=f"{title} | {BRAND}", desc=lead[:150], canonical=canonical, og_image=OG_DEFAULT,
                cta=('공대남자의 캠핑이야기에서 보기', redirect), track=(f"/search/{hub}", h1),
                body='\n'.join(body), og_type='website',
                jsonld=[breadcrumb([('홈', SITE + '/'), (h1, canonical)])])


# ─── 캠핑요리 (직접 만든 메뉴) ───────────────────────────────────────
def menu_card(m, slugs):
    return (f'<a href="{url_of("menus", slugs[m["id"]])}"><span class="th"><img src="{e(abs_img(m.get("thumb")))}" alt="" loading="lazy">'
            f'</span><b>{e(m["name"])}</b></a>')


def menu_media(m, name):
    """영상이 있으면 영상, 없으면 대표 사진 한 장."""
    photo = m.get('photo') or m.get('thumb')
    if m.get('video'):
        cap = f'<figcaption>{e(m["video_note"])}</figcaption>' if m.get('video_note') else ''
        ratio = f' style="aspect-ratio:{e(m["video_ratio"])}"' if m.get('video_ratio') else ''
        return (f'<figure class="hero v"><video{ratio} src="{e(abs_img(m["video"]))}" poster="{e(abs_img(photo))}" autoplay muted loop playsinline '
                f'preload="metadata"></video>{cap}</figure>')
    return f'<figure class="hero v"><img src="{e(abs_img(photo))}" alt="{e(name)}"></figure>' if photo else ''


def menu_detail(m, name, h):
    """재료 → 순서 → 사진 → 먹어 보니. h = 제목 크기(한 메뉴 h2, 묶은 메뉴 안에서는 h3)."""
    H = lambda t: f'<{h}>{e(t)}</{h}>'
    fine = '<p class="fine">사진과 일반적인 방법을 참고해 대략 적은 순서입니다.</p>'
    ol = lambda ls: '<ol class="rcp">' + ''.join(f'<li>{e(x)}</li>' for x in ls) + '</ol>'
    out = []
    if m.get('ingredients') and h == 'h2':
        out.append(H('들어간 것') + '<ul class="chips">' + ''.join(f'<li>{e(x)}</li>' for x in m['ingredients']) + '</ul>')
    if m.get('steps'):
        out.append(H('만드는 순서') + '<ol class="steps">' + ''.join(
            f'<li><img src="{e(abs_img(s["img"]))}" alt="{e(name)} 만드는 순서 {i}: {e(s["text"])}" loading="lazy"><p><i>{i}</i>{e(s["text"])}</p></li>'
            for i, s in enumerate(m['steps'], 1)) + '</ol>')
    if m.get('how_groups'):
        out.append(H('대략 만드는 순서') + ''.join(f'<p class="mlab">{e(g["t"])}</p>' + ol(g['lines']) for g in m['how_groups']) + fine)
    elif m.get('how') and not m.get('steps'):
        out.append(H('대략 만드는 순서') + ol(m['how']) + fine)
    rc = m.get('recipe') or {}
    if rc.get('lines'):
        out.append(H(rc.get('title') or '만드는 법') + ol(rc['lines']))
    photo = m.get('photo') or m.get('thumb')
    shots = ([photo] if (photo and m.get('video')) else []) + list(m.get('photos') or [])
    if shots:
        out.append(H('완성 사진' if (m.get('video') or m.get('steps')) else '사진 더 보기') + '<div class="shots">' + ''.join(
            f'<img src="{e(abs_img(p))}" alt="{e(name)}" loading="lazy">' for p in shots) + '</div>')
    if m.get('notes'):
        many = len(m['notes']) > 1
        out.append(H('먹어 보니') + ''.join((f'<p class="mlab">{e(n["t"])}</p>' if many else '') + ''.join(f'<p>{e(x)}</p>' for x in n['lines'])
                                          for n in m['notes']))
    elif (m.get('story') or '').strip():
        out.append(H('먹어 보니') + ''.join(f'<p>{e(p)}</p>' for p in m['story'].split('\n') if p.strip()))
    return out


def buy_notice(cards):
    """구매 카드 밑 제휴 안내 — 쿠팡은 정해진 문장 그대로, 네이버·컬리 링크가 섞이면 같이 적는다(261231)."""
    urls = [c['url'] for c in cards]
    out = []
    if any('coupang.com' in u for u in urls):
        out.append('이 페이지의 링크는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.')
    other = [n for k, n in (('naver.me', '네이버'), ('kurly.com', '컬리')) if any(k in u for u in urls)]
    if other:
        out.append(f'{"·".join(other)} 링크도 제휴 링크로, 구매하시면 일정액의 수수료를 제공받을 수 있습니다.')
    return '<br>'.join(out)


def menu_page(m, slug, menus, slugs, ep_pages):
    """data/menus.json 한 건 → 페이지. 글은 데이터에 적힌 것만 쓴다(재료 양·순서를 지어 넣지 않기).
    parts가 있으면 여러 음식을 이름 하나로 묶은 메뉴(261231) — 음식마다 한 칸씩 이어서 보여 준다."""
    name, parts = m['name'], m.get('parts') or []
    own = (m.get('lead') or '').strip()
    if own.startswith('캠핑 가서 직접 먹어보고 다음에 또 해먹고 싶은'):  # 여러 메뉴에 똑같이 붙는 인사 문장은 화면에 안 보임(261231)
        own = ''
    lead = own or f"캠핑 가서 직접 만들어 먹은 {name}입니다."  # 검색 설명용
    desc = f"{name} — 6년차 부부캠퍼 공대남자가 캠핑 가서 직접 만들어 먹은 메뉴. {lead}"[:150]
    canonical = url_of('menus', slug)
    body = [f'<p class="crumb"><a href="{SITE}/menus/">캠핑요리</a></p>', f'<h1>{e(name)}</h1>']
    badges = ([f'<span class="badge" style="background:#15181A">{e(m["ad"])}</span>'] if m.get('ad') else []) \
        + ['<span class="badge pick">캠핑요리</span>'] + [f'<span class="badge line">{e(x)}</span>' for x in (m.get('tags') or [])]
    body.append(f'<div class="badges">{"".join(badges)}</div>')
    if own:
        body.append(f'<p class="lead">{e(own)}</p>')
    buy = []  # 구매 카드는 재료 글 바로 밑(261231 사장님 '바로 밑으로 올려')
    if m.get('buy'):
        buy.append('<h2>사용한 재료 구경하기</h2><ul class="buy">' + ''.join(
            f'<li><a href="{e(b["url"])}" rel="noopener sponsored" target="_blank"><img src="{e(abs_img(b["thumb"]))}" alt="{e(b["name"])}" loading="lazy">'
            f'<span class="k">{e(b["label"])}</span><span class="n">{e(b["name"])}</span></a></li>' for b in m['buy']) + '</ul>'
            + '<p class="fine">' + (e(m["buy_note"]) + '<br>' if m.get('buy_note') else '')
            + buy_notice(m['buy']) + '</p>')
    photo = m.get('photo') or m.get('thumb')
    if parts:
        body.append('<ul class="chips jump">' + ''.join(f'<li><a href="#m{i}">{e(p["name"])}</a></li>' for i, p in enumerate(parts, 1)) + '</ul>')
        for i, p in enumerate(parts, 1):
            ad = ' <span class="badge" style="background:#15181A">협찬</span>' if p.get('ad') else ''
            body.append(f'<section class="mpart" id="m{i}"><h2>{e(p["name"])}{ad}</h2>'
                        + (f'<p class="lead">{e(p["lead"])}</p>' if p.get('lead') else '') + menu_media(p, p['name'])
                        + ''.join(menu_detail(p, p['name'], 'h3')) + '</section>')
    else:
        body.append(menu_media(m, name))
        detail = menu_detail(m, name, 'h2')
        if m.get('ingredients') and not m.get('used'):
            detail[1:1] = buy  # detail[0] = '들어간 것'
            buy = []
        body += detail
    if m.get('used'):
        body.append('<h2>사용한 재료</h2><dl class="used">' + ''.join(
            f'<dt>{e(u["label"])}</dt><dd>{e(", ".join(u["items"]))}</dd>' for u in m['used']) + '</dl>')
    body += buy
    srcs, seen = [], set()
    for s in ([f for p in parts for f in (p.get('froms') or [])] or m.get('froms') or [m.get('from') or {}]):
        if s.get('url') and clean_ig(s['url']) not in seen:
            seen.add(clean_ig(s['url']))
            srcs.append(s)
    if srcs:  # 제목을 누르면 바로 인스타 게시물로(261231 사장님: 우리 시리즈 페이지로 보내지 않고 버튼도 없이)
        body.append('<h2>이 메뉴가 나온 편</h2><ul class="froms">' + ''.join(
            f'<li><a href="{e(clean_ig(s["url"]))}" rel="noopener" target="_blank">{e(re.sub(r"^또 해먹고 싶은 캠핑 음식 · ", "", s.get("title") or "인스타그램에서 보기"))}</a>'
            + (f' <b>{e(s["ad"])}</b>' if s.get('ad') else '') + '</li>' for s in srcs) + '</ul>')
    rest = [x for x in menus if x['id'] != m['id']]
    # 무작위 3개 한 줄. 페이지에는 메뉴마다 정해진 3개를 넣어 두고(빌드마다 안 바뀌게), 열 때마다 스크립트가 새로 뽑아 바꾼다.
    import random as _r
    sib = _r.Random(m['id']).sample(rest, min(3, len(rest)))
    if sib:
        body.append('<h2>다른 캠핑요리</h2><div class="mcards r3" id="more-menus" data-id="' + e(m['id']) + '">'
                    + ''.join(menu_card(x, slugs) for x in sib) + '</div>')
        body.append('''<script>(function(){var b=document.getElementById('more-menus');if(!b||!window.fetch)return;
Promise.all([fetch('/data/menus.json').then(function(r){return r.json()}),fetch('/menus/slugs.json').then(function(r){return r.json()})]).then(function(a){
var L=a[0].filter(function(x){return x.published!==false&&x.id!==b.dataset.id&&a[1][x.id]});
for(var i=L.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=L[i];L[i]=L[j];L[j]=t}
L=L.slice(0,3);if(L.length<3)return;b.textContent='';
L.forEach(function(x){var A=document.createElement('a');A.href='/menus/'+encodeURIComponent(a[1][x.id])+'/';
var s=document.createElement('span');s.className='th';var im=document.createElement('img');im.src=String(x.thumb||'').replace(/^\\.\\//,'/');im.alt='';im.loading='lazy';s.appendChild(im);
var n=document.createElement('b');n.textContent=x.name;A.appendChild(s);A.appendChild(n);b.appendChild(A)})}).catch(function(){})})();</script>''')
    about = {'@type': 'Thing', 'name': name}
    if photo:
        about['image'] = abs_img(photo)
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': name, 'url': canonical, 'description': desc, 'about': about}
    if photo:
        ld['primaryImageOfPage'] = abs_img(photo)
    return page(title=f"{name} | {BRAND}", desc=desc, canonical=canonical, og_image=abs_img(photo) or OG_DEFAULT,
                back=('캠핑요리', '/#menus'),  # 맨 위 ← 는 캠핑요리 목록으로(261231)
                cta=('다른 캠핑요리 보기', '/?ref=search#menus'), track=(f"/search/menus/{m['id']}", name), body='\n'.join(body),
                jsonld=[ld, breadcrumb([('홈', SITE + '/'), ('캠핑요리', SITE + '/menus/'), (name, canonical)])])


MEALS = ['아침·브런치', '점심', '저녁', '안주·디저트']  # 캠핑요리 구분(261231). index.html 목록과 같은 순서


def menus_hub(menus, slugs):
    lead = f'캠핑 가서 직접 만들어 먹은 메뉴 {len(menus)}가지입니다. 만드는 영상과 순서를 같이 올립니다.'
    body = ['<h1>캠핑요리</h1>', f'<p class="lead">{e(lead)}</p>',
            f'<a class="go" href="{SITE}/#menus">공대남자의 캠핑이야기에서 보기</a>',
            ]
    for g in MEALS + ['']:
        rows = [x for x in menus if (x.get('meal') if x.get('meal') in MEALS else '') == g]
        if rows:
            body.append(f'<h2>{e(g or "그 밖의 메뉴")}</h2><div class="mcards">' + ''.join(menu_card(x, slugs) for x in rows) + '</div>')
    canonical = f'{SITE}/menus/'
    return page(title=f"캠핑요리 전체 목록 | {BRAND}", desc=lead[:150], canonical=canonical, og_image=OG_DEFAULT,
                cta=('공대남자의 캠핑이야기에서 보기', '/#menus'), track=('/search/menus', '캠핑요리'), body='\n'.join(body),
                og_type='website', jsonld=[breadcrumb([('홈', SITE + '/'), ('캠핑요리', canonical)])])


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def main():
    camps = pub(load('camps'))
    items = pub(load('items'))
    foods = pub(load('foods'))
    series = pub(load('series'))
    cfg = load('config')
    menus = pub(load('menus')) if os.path.exists(os.path.join(ROOT, 'data', 'menus.json')) else []
    ms = assign_slugs(menus)
    cats = cfg.get('itemCats') or [{'key': 'camp', 'label': '캠핑용품'}]
    cat_label = {c['key']: c['label'] for c in cats}
    keys = [c['key'] for c in cats]

    def cat_of(x):
        k = x.get('cat') or keys[0]
        return k if k in keys else keys[0]

    eps_by_camp = {}
    for s in series:
        for ep in pub(s.get('eps') or []):
            if ep.get('camp_id') and ep.get('url'):
                title = re.sub(r'^EP\.\d+\s*', '', ep.get('title') or '', flags=re.I) or s.get('name')
                eps_by_camp.setdefault(ep['camp_id'], []).append(dict(
                    t=f"{s.get('name')} · {title}", u=ep['url'], th=ep.get('thumb') or '', mp4=ep.get('mp4') or '',
                    day=(ep.get('uploaded') or ep.get('created_at') or '')[:10]))

    # 정렬: 캠핑장은 방문 많은 순, 나머지는 이름순
    camps.sort(key=lambda c: (-(int(c.get('visits') or 0)), c['name']))
    items.sort(key=lambda x: x['name'])
    foods.sort(key=lambda x: x['name'])
    cs, gs, fs = assign_slugs(camps), assign_slugs(items), assign_slugs(foods)
    # 캠핑장 페이지의 '이때 쓴 장비·먹은 것' 카드용
    products = {'items': {x['id']: x for x in items}, 'foods': {x['id']: x for x in foods},
                'slugs': {'gear': gs, 'foods': fs}}

    # 시리즈: 공개된 회차가 있는 것만, 사이트에 보이는 순서대로
    eps_of = {s['id']: series_eps(s) for s in series}
    series = [s for s in series if eps_of[s['id']]]
    ss = assign_slugs(series)
    stories = {k: v for k, v in load('series_story').items() if (v.get('story') or '').strip()}
    es = {s['id']: assign_slugs([{'id': x['id'], 'name': EMOJI.sub('', x['title']).strip()} for x in eps_of[s['id']] if x['id'] in stories])
          for s in series}

    ep_pages = {clean_ig(x['url']): (x['title'].strip(), ep_url(ss[s['id']], es[s['id']][x['id']]))
                for s in series for x in eps_of[s['id']] if x['id'] in es[s['id']]}

    # 이전 생성물 정리 후 다시 생성
    for d in OUT_DIRS:
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)

    by_region = {}
    for c in camps:
        by_region.setdefault(c.get('region') or '기타', []).append(c)
    for c in camps:
        write(f"camps/{cs[c['id']]}/index.html", camp_page(c, cs[c['id']], by_region, cs, eps_by_camp, products, ep_pages))
    # camp.html이 주소창을 정적 페이지 주소로 바꿀 때 쓰는 id → 이름 매핑 (장비·먹거리는 camp.html 카드 링크용)
    write('camps/slugs.json', json.dumps(cs, ensure_ascii=False, separators=(',', ':')) + '\n')
    write('gear/slugs.json', json.dumps(gs, ensure_ascii=False, separators=(',', ':')) + '\n')
    write('foods/slugs.json', json.dumps(fs, ensure_ascii=False, separators=(',', ':')) + '\n')

    by_cat = {k: [x for x in items if cat_of(x) == k] for k in keys}
    for x in items:
        write(f"gear/{gs[x['id']]}/index.html",
              product_page(x, gs[x['id']], 'gear', cat_label.get(cat_of(x), ''), by_cat[cat_of(x)], gs))
    for x in foods:
        write(f"foods/{fs[x['id']]}/index.html", product_page(x, fs[x['id']], 'foods', '', foods, fs))

    for m in menus:
        write(f"menus/{ms[m['id']]}/index.html", menu_page(m, ms[m['id']], menus, ms, ep_pages))
    if menus:
        write('menus/index.html', menus_hub(menus, ms))
        write('menus/slugs.json', json.dumps(ms, ensure_ascii=False, separators=(',', ':')) + '\n')
    # 합친 메뉴의 예전 주소 → 새 페이지의 그 음식 자리로 (sitemap에는 새 주소만)
    for m in menus:
        for o in m.get('old') or []:
            if o['s'] in ms.values():
                continue
            to = url_of('menus', ms[m['id']]) + (f"#{o['a']}" if o.get('a') else '')
            write(f"menus/{o['s']}/index.html",
                  '<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><title>옮긴 메뉴 | ' + BRAND + '</title>'
                  f'<link rel="canonical" href="{e(url_of("menus", ms[m["id"]]))}"><meta http-equiv="refresh" content="0;url={e(to)}"></head>'
                  f'<body><p>옮긴 메뉴입니다. <a href="{e(to)}">새 주소로 가기</a></p></body></html>\n')

    camps_by_id = {c['id']: c for c in camps}
    for s in series:
        write(f"series/{ss[s['id']]}/index.html", series_page(
            s, ss[s['id']], eps_of[s['id']], es[s['id']], camps_by_id, cs, [x for x in series if x['id'] != s['id']], ss))
        for x in eps_of[s['id']]:
            if x['id'] in es[s['id']]:
                write(f"series/{ss[s['id']]}/{es[s['id']][x['id']]}/index.html", ep_page(
                    s, ss[s['id']], x, es[s['id']][x['id']], stories[x['id']], eps_of[s['id']], es[s['id']], camps_by_id, cs))

    # 옮긴 영상의 예전 주소 → 새 주소로 바로 이동 (sitemap에는 새 주소만)
    new_url = {x['id']: ep_url(ss[s['id']], es[s['id']][x['id']]) for s in series for x in eps_of[s['id']] if x['id'] in es[s['id']]}
    for old, ep_id in MOVED_EPS.items():
        to = new_url.get(ep_id)
        if to and not os.path.exists(os.path.join(ROOT, 'series', *old.split('/'))):
            write(f'series/{old}/index.html',
                  '<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><title>옮긴 글 | ' + BRAND + '</title>'
                  f'<link rel="canonical" href="{e(to)}"><meta http-equiv="refresh" content="0;url={e(to)}"></head>'
                  f'<body><p>옮긴 글입니다. <a href="{e(to)}">새 주소로 가기</a></p></body></html>\n')

    region_order = ['경기', '강원', '충북', '충남', '전북', '전남', '경북', '경남', '제주']
    region_order += [r for r in by_region if r not in region_order]
    write('camps/index.html', hub_page(
        hub='camps', title='다녀온 캠핑장 전체 목록', h1='다녀온 캠핑장',
        lead=f'6년차 부부캠퍼 공대남자가 직접 다녀온 캠핑장 {len(camps)}곳의 기록입니다. 지역별로 정리했습니다.',
        groups=[(r, by_region.get(r, [])) for r in region_order], redirect='/#camps', slugs=cs,
        extra=lambda c: f' <small>({int(c.get("visits") or 0)}회)</small>' if c.get('visits') else '').replace('</body>', camps_pc_js(camps, cs) + '</body>', 1))
    write('gear/index.html', hub_page(
        hub='gear', title='캠핑용품 전체 목록', h1='캠핑용품',
        lead=f'공대남자가 지금 실제로 챙겨 다니는 캠핑용품 {len(items)}개입니다. 분류별로 정리했습니다.',
        groups=[(cat_label[k], by_cat[k]) for k in keys], redirect='/#items', slugs=gs))
    write('foods/index.html', hub_page(
        hub='foods', title='캠핑 먹거리 전체 목록', h1='추천 먹거리',
        lead=f'캠핑 가서 먹어 본 음식 중 다시 살 만했던 {len(foods)}가지입니다.',
        groups=[('추천 먹거리', foods)], redirect='/#foods', slugs=fs))
    write('series/index.html', hub_page(
        hub='series', title='캠핑 시리즈 전체 목록', h1='시리즈',
        lead=f'공대남자가 주제별로 모은 캠핑 시리즈 {len(series)}개입니다.',
        groups=[('시리즈', series)], redirect='/#series', slugs=ss,
        extra=lambda s: f' <small>({len(eps_of[s["id"]])}편)</small>'))

    # index.html PRERENDER 블록 (자바스크립트가 돌면 바로 제거됨)
    def links(hub, rows, slugs):
        return ' · '.join(f'<a href="{url_of(hub, slugs[x["id"]])}">{e(x["name"])}</a>' for x in rows)
    pre = (f'{MARK_START}\n<section id="prerender" aria-label="사이트 전체 목록">'
           f'<script>document.getElementById("prerender").remove()</script>'
           f'<h2><a href="{SITE}/camps/">다녀온 캠핑장 {len(camps)}곳</a></h2><p>{links("camps", camps, cs)}</p>'
           f'<h2><a href="{SITE}/gear/">캠핑용품 {len(items)}개</a></h2><p>{links("gear", items, gs)}</p>'
           f'<h2><a href="{SITE}/foods/">추천 먹거리 {len(foods)}가지</a></h2><p>{links("foods", foods, fs)}</p>'
           + (f'<h2><a href="{SITE}/menus/">캠핑요리 {len(menus)}가지</a></h2><p>{links("menus", menus, ms)}</p>' if menus else '')
           + f'<h2><a href="{SITE}/series/">시리즈 {len(series)}개</a></h2><p>{links("series", series, ss)}</p>'
           f'</section>\n{MARK_END}')
    idx_path = os.path.join(ROOT, 'index.html')
    with open(idx_path, encoding='utf-8') as f:
        idx = f.read()
    if MARK_START in idx:
        idx = idx[:idx.index(MARK_START)] + pre + idx[idx.index(MARK_END) + len(MARK_END):]
    else:
        idx = idx.replace('</body>', pre + '\n</body>', 1)
    with open(idx_path, 'w', encoding='utf-8') as f:
        f.write(idx)

    # sitemap.xml
    latest = max([kst_date(x.get('updated_at')) for x in camps + items + foods] or [kst_date(None)])
    ep_day = {s['id']: max(kst_date(x) for x in [s.get('updated_at')] + [y.get('updated_at') or y.get('created_at') or s.get('updated_at')
                                                                       for y in eps_of[s['id']]]) for s in series}
    series_day = max(ep_day.values(), default=latest)
    urls = [(SITE + '/', latest, '1.0'), (SITE + '/camps/', latest, '0.9'),
            (SITE + '/gear/', latest, '0.8'), (SITE + '/foods/', latest, '0.7'),
            (SITE + '/series/', series_day, '0.7')]
    urls += [(url_of('camps', cs[c['id']]), kst_date(c.get('updated_at')), '0.8') for c in camps]
    urls += [(url_of('gear', gs[x['id']]), kst_date(x.get('updated_at')), '0.6') for x in items]
    urls += [(url_of('foods', fs[x['id']]), kst_date(x.get('updated_at')), '0.5') for x in foods]
    if menus:
        urls.append((SITE + '/menus/', max(kst_date(x.get('updated_at')) for x in menus), '0.7'))
        urls += [(url_of('menus', ms[x['id']]), kst_date(x.get('updated_at')), '0.6') for x in menus]
    urls += [(url_of('series', ss[s['id']]), ep_day[s['id']], '0.7') for s in series]
    urls += [(ep_url(ss[s['id']], es[s['id']][x['id']]), kst_date(x.get('updated_at') or x.get('created_at')), '0.7')
             for s in series for x in eps_of[s['id']] if x['id'] in es[s['id']]]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, mod, pr in urls:
        sm.append(f'  <url><loc>{e(loc)}</loc><lastmod>{mod}</lastmod><priority>{pr}</priority></url>')
    sm.append('</urlset>')
    write('sitemap.xml', '\n'.join(sm) + '\n')
    print(f'camps {len(camps)} · gear {len(items)} · foods {len(foods)} · series {len(series)}(영상 {sum(len(v) for v in es.values())}) · sitemap {len(urls)} URLs')


if __name__ == '__main__':
    main()
