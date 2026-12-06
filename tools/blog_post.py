#!/usr/bin/env python3
"""네이버 블로그 원고 페이지 만들기 (PC에서 실행, 261030)

글 원고(JSON) + 내 PC 사진(MYBOX 폴더 등) → `_blog/{slug}/post.html`
post.html을 브라우저로 열고 '다음 복사' → 네이버 에디터에 Ctrl+V 를 반복하면
글과 사진이 순서대로 들어간다. 사진은 '사진 그대로' 복사되므로 네이버 서버에 올라간다
(홈페이지 kydz.kr 이미지 주소를 붙이면 링크만 걸려서 안 됨).

사용법:
    pip install pillow
    python tools/blog_post.py "D:/☆KYD_ZM/000002_블로그게시글/001_봉화별캠핑장/봉화별캠핑장.json"          # 만들기
    python tools/blog_post.py "D:/☆KYD_ZM/000002_블로그게시글/001_봉화별캠핑장/봉화별캠핑장.json" --serve  # 만들고 브라우저로 열기

원고 JSON 형식은 docs/blog.md 참고. 원고·결과물은 저장소 밖 `D:/☆KYD_ZM/000002_블로그게시글/`에 둔다
(공개 저장소라 사진·원고는 올리지 않는다). 캠핑장 폴더(`001_봉화별캠핑장/`, 안 올린 곳은 `더360캠핑장/`)에 원고 JSON·`사진/`(사진 복사본)·결과물을 함께 둔다.
"""
import argparse, base64, html, io, json, os, re, sys, urllib.request
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    sys.exit('Pillow가 필요해요: pip install pillow')

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / '_blog'
FONT_DIR = OUT / 'fonts'
FONT_URL = 'https://raw.githubusercontent.com/orioncactus/pretendard/main/packages/pretendard/dist/public/static/Pretendard-{}.otf'

# 썸네일 틀 — 블로그 타이틀(남색 밤 사진)과 같은 톤
NAVY, INK, SUB, MUTED, YEL = (16, 22, 38), (245, 242, 235), (170, 176, 190), (120, 128, 145), (255, 232, 115)
# 카테고리별 썸네일 띠 색 — 블로그 목록에서 한눈에 구분되게 (없는 카테고리는 남색)
BAND = {'캠핑장 후기': NAVY, '캠핑 장비': (20, 46, 36), '캠핑 요리': (66, 28, 26), '캠핑 꿀팁': (48, 30, 70)}  # 꿀팁 보라 261129(남색으로 나와 캠핑장과 안 구분됨)
PHOTO_LONG = 1600   # 본문 사진 긴 변 (네이버 본문 폭보다 충분히 큼)
SPEC_DIR = ROOT     # 원고 JSON 폴더 — main()에서 정함


def font(weight, size):
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    p = FONT_DIR / f'Pretendard-{weight}.otf'
    if not p.exists():
        print(f'글꼴 내려받는 중: Pretendard-{weight}')
        urllib.request.urlretrieve(FONT_URL.format(weight), p)
    return ImageFont.truetype(str(p), size)


def load(path):
    p = Path(path).expanduser()
    if not p.is_absolute():
        # 상대경로는 원고 JSON 폴더 기준 (사진/파일.jpg), 없으면 저장소 기준
        p = next((c for c in (SPEC_DIR / p, ROOT / p) if c.exists()), p)
    if not p.exists():
        sys.exit(f'사진을 찾을 수 없어요: {path}')
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')


def cover(im, w, h, fy=0.5, fx=0.5):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = int((im.width - w) * fx), int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


def make_thumb(t, category='캠핑장 후기'):
    """1080×1080: 위 사진 + 아래 색 띠(이름·한 줄 설명·블로그 이름). 띠 색은 카테고리별(BAND)."""
    S, PH = 1080, 800
    NAVY = tuple(t['band']) if t.get('band') else BAND.get(category, globals()['NAVY'])
    im = Image.new('RGB', (S, S), NAVY)
    im.paste(cover(load(t['photo']), S, PH, t.get('focus_y', 0.5), t.get('focus_x', 0.5)), (0, 0))
    fade = Image.new('RGBA', (S, 140))
    fd = ImageDraw.Draw(fade)
    for y in range(140):
        a = y / 140
        fd.line([(0, y), (S, y)], fill=NAVY + (int(255 * a * a * (3 - 2 * a)),))
    im.paste(fade, (0, PH - 140), fade)
    d = ImageDraw.Draw(im)
    d.rectangle((72, 836, 80, 950), fill=YEL)
    d.text((104, 826), t['name'], font=font('ExtraBold', 72), fill=INK)
    d.text((106, 920), t.get('sub', ''), font=font('Medium', 34), fill=SUB)
    d.text((S - 72, 1020), '공대남자의 캠핑 기록', font=font('Medium', 24), fill=MUTED, anchor='rs')
    return im


def fit(im):
    # 세로 사진은 4:5까지만 — 네이버 본문 폭에 꽉 차서 한 장이 화면을 다 덮지 않게
    if im.height > im.width * 1.25:
        im = cover(im, im.width, round(im.width * 1.25))
    s = min(1, PHOTO_LONG / max(im.size))
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS) if s < 1 else im


def pair(paths):
    """세로 사진 2장을 3:4로 잘라 나란히 한 장으로 (높이가 절반 가까이 줄어듦)."""
    gap, w = 12, (PHOTO_LONG - 12) // 2
    h = round(w * 4 / 3)
    out = Image.new('RGB', (w * 2 + gap, h), (255, 255, 255))
    for k, p in enumerate(paths[:2]):
        out.paste(cover(load(p), w, h), (k * (w + gap), 0))
    return out


def jpeg(im, path):
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=90, optimize=True)
    path.write_bytes(buf.getvalue())
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def make_comment(c):
    """고정댓글 글자: 맨 윗줄 대가성 고지(링크 출처에 맞춰) + 메뉴·상품별 링크. 쿠팡 링크가 있으면 쿠팡 지정 문구 그대로."""
    if not c:
        return ''
    links = c.get('links', [])
    src = []
    for l in links:
        u = l['url']
        n = ('쿠팡 파트너스' if 'coupang' in u else '컬리' if 'kurly' in u else '네이버' if 'naver' in u
             else '알리익스프레스' if 'aliexpress' in u else 'Insta360' if 'insta360' in u else '제휴')
        if n not in src:
            src.append(n)
    if '쿠팡 파트너스' in src:
        head = ['이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.']
        rest = [n for n in src if n != '쿠팡 파트너스']
        if rest:
            head.append(f'{"·".join(rest)} 링크도 구매 시 일정액의 수수료를 받는 제휴 링크입니다.')
    else:
        head = [f'이 포스팅은 {"·".join(src)} 제휴 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.']
    out = head + ['']
    if c.get('intro'):
        out += [c['intro'], '']
    for l in links:
        out.append('▶ ' + (f"{l['menu']} – {l['name']}" if l.get('menu') else l['name']))
        out.append(l['url'])
    return '\n'.join(out).strip()


SENT_END = re.compile(r'(?<=[가-힣)\]"\'”’][.!?])[ \t]+(?=\S)')


def one_sentence_per_line(p):
    """문단 안 문장은 한 줄에 하나씩 (폰에서 읽기 편하게, 261124 사장님 수정본 기준).
    한글 뒤 . ! ? 다음 띄어쓰기에서만 끊는다 — 3.5kg·1. 같은 숫자 점은 그대로."""
    out = []
    for l in p.split('\n'):
        lines = []
        for s in SENT_END.sub('\n', l).split('\n'):
            # 12자 이하 짧은 문장이 문단 중간·끝에 오면 앞 줄에 붙임 — '운이 좋았습니다.'만 한 줄로 떨어지지 않게 (261126 사장님 "ㅇㅇ 그래봐")
            if lines and len(s.strip()) <= SHORT_JOIN and len(lines[-1]) + 1 + len(s) <= 50:
                lines[-1] += ' ' + s
            else:
                lines.append(s)
        out.append('\n'.join(lines))
    return '\n'.join(out)


SHORT_JOIN = 12

# 소제목 크게 (261129 사장님 "중간 정렬로 글자 키우고 … 글자체라던지 앞뒤 도형 서식이라던지 아무튼 가독성 좋게").
# 본문은 왼쪽 그대로, 소제목만 가운데: 위 장식 줄 + (번호면 01) + 큰 굵은 제목. 261129 수납법 시험 뒤 "잘돼 다 바꿔" → 기본값.
# 번호 앞 글자는 글마다 다름("여기는 STEP인데 다른데는 STEP이 아니야") → 원고 json "head_label": "STEP" 같이 준 글만 붙임. "head": "plain"이면 옛 모양.
HEAD_FONT = "'NanumSquare','나눔스퀘어','Malgun Gothic',sans-serif"
HEAD_COLOR, HEAD_ACCENT, HEAD_MUTED = '#1f2420', '#2e7d4f', '#a8b0aa'


def head_html(h, label=''):
    t = re.sub(r'^■\s*', '', h).strip()
    m = re.match(r'^(\d+)\.\s*(.+)$', t)
    c = 'text-align:center;'
    f = f'font-family:{HEAD_FONT};'
    rows = ['<p><br></p>', f'<p style="{c}"><span style="font-size:13px;color:{HEAD_MUTED};">─────  ◆  ─────</span></p>']
    plain = ['─────  ◆  ─────']
    if m:
        no, t = m.group(1), m.group(2)
        rows.append(f'<p style="{c}"><span style="{f}font-size:15px;color:{HEAD_ACCENT};"><b>{(label + ' ') if label else ''}{int(no):02d}</b></span></p>')
        plain.append(f"{(label + ' ') if label else ''}{int(no):02d}")
    rows.append(f'<p style="{c}"><span style="{f}font-size:24px;color:{HEAD_COLOR};"><b>{html.escape(t)}</b></span></p>')
    plain.append(t)
    rows.append('<p><br></p>')
    return ''.join(rows), '\n'.join(plain) + '\n'


def pieces(spec, out):
    """붙여넣을 조각 목록: 이어진 글 블록은 하나로 묶고, 사진은 한 장씩."""
    res, text = [], []

    def flush():
        if text:
            res.append({'k': 'text', 'html': ''.join(h for h, _ in text), 'plain': '\n'.join(p for _, p in text).strip()})
            text.clear()

    n = 0
    # 대가성 고지 이미지(_공통/대가성고지.png)는 대표 썸네일보다 위, 글 맨 처음에 (261110 사용자)
    top = [b for b in spec['blocks'] if '대가성고지' in str(b.get('img', ''))]
    for b in top:
        res.append({'k': 'img', 'src': jpeg(fit(load(b['img'])), out / '00_고지.jpg'), 'label': '대가성 고지 (맨 위)'})
    blocks = [dict(b) for b in spec['blocks'] if b not in top]
    # 이어진 상품 링크가 같은 종류(재료/밀키트/제품)면 라벨은 첫 줄에 한 번만: '재료: A · B' + 카드 A, 카드 B (261110)
    k = 0
    while k < len(blocks):
        b = blocks[k]
        if b.get('link') and b.get('label') and ': ' in b['label']:
            kind = b['label'].split(': ', 1)[0]
            g = k + 1
            while g < len(blocks) and blocks[g].get('link') and str(blocks[g].get('label', '')).startswith(kind + ': '):
                g += 1
            if g - k > 1:
                b['label'] = kind + ': ' + ' · '.join(x['label'].split(': ', 1)[1] for x in blocks[k:g])
                for x in blocks[k + 1:g]:
                    x['label'] = None
                    x['card_only'] = True
            k = g
        else:
            k += 1
    # 홈페이지 kydz.kr 링크 바로 위엔 늘 '더 많은 정보가 궁금하시다면!?' 소제목 (261204 사장님 "기본으로 넣어")
    for k, b in enumerate(blocks):
        if str(b.get('link', '')).rstrip('/') == 'https://kydz.kr':
            if not (k and str(blocks[k - 1].get('h', '')).endswith('궁금하시다면!?')):
                blocks.insert(k, {'h': '■ 더 많은 정보가 궁금하시다면!?'})
            break
    spec = {**spec, 'blocks': blocks}
    if spec.get('thumb'):
        res.append({'k': 'img', 'src': jpeg(make_thumb(spec['thumb'], spec.get('category', '캠핑장 후기')), out / '00_대표.jpg'), 'label': '대표 썸네일'})
    for b in spec['blocks']:
        if 'img' in b or 'imgs' in b:
            flush()
            srcs = b['imgs'] if 'imgs' in b else [b['img']]
            for s in srcs:
                if str(s).startswith('http'):
                    sys.exit(f'사진은 내 PC 파일로 넣어 주세요 (주소를 넣으면 네이버에 링크만 걸려요): {s}')
            n += 1
            im = pair(srcs) if len(srcs) > 1 else fit(load(srcs[0]))
            res.append({'k': 'img', 'src': jpeg(im, out / f'{n:02d}.jpg'), 'label': f'사진 {n}' + (' (2장 묶음)' if len(srcs) > 1 else '')})
        elif 'h' in b:
            text.append(head_html(b['h'], spec.get('head_label', '')) if spec.get('head') != 'plain' else
                        (f'<p><b>{html.escape(b["h"])}</b></p><p><br></p>', b['h'] + '\n'))
        elif 'link' in b:
            # 주소는 글자 그대로 붙여야 네이버가 링크 카드(미리보기)를 만든다
            if b.get('card_only') or b.get('label'):
                # 상품 링크는 따로 떼지 않고 앞 글과 한 조각으로 복사 (261110 사용자).
                # 재료 줄 바로 아래(빈 줄 없이)에 '제품: 이름'(굵게, 있으면) + 주소. 카드가 안 생기면 주소 끝에서 Enter.
                if text and text[-1][0].endswith('<p><br></p>'):
                    h0, p0 = text[-1]
                    text[-1] = (h0[:-len('<p><br></p>')], p0)
                lab = f'<p><b>{html.escape(b["label"])}</b></p>' if b.get('label') else ''
                text.append((lab + f'<p>{html.escape(b["link"])}</p><p><br></p>',
                             (b['label'] + '\n' if b.get('label') else '') + b['link'] + '\n'))
                continue
            flush()
            t = b.get('text') or b['link']
            plain = t if b['link'] in t else f'{t}\n{b["link"]}'
            res.append({'k': 'link', 'plain': plain, 'html': '<br>'.join(html.escape(l) for l in plain.split('\n')), 'label': '링크 카드'})
        elif 'map' in b:
            t = f'[지도: 에디터 \'장소\' 버튼 → {b["map"]} 검색해서 넣고 이 줄은 지우기]'
            text.append((f'<p>{html.escape(t)}</p><p><br></p>', t + '\n'))
        else:
            p = one_sentence_per_line(b['p'])
            lines = p.split('\n')
            text.append((''.join(f'<p>{html.escape(l)}</p>' if l else '<p><br></p>' for l in lines) + '<p><br></p>', p + '\n'))
    flush()
    return merge_text(res, spec.get('tags', ''))


def merge_text(ps, tags=''):
    """사진 사이 글·링크 조각은 전부 한 번에 복사되게 하나로 묶고, 태그는 맨 끝 글 조각에 붙인다 (261123 사장님
    "이미지 말고 이미지 사이 문구들은 뭐든 한번에 복사"). 링크 카드는 어차피 안 생겨서 따로 뗄 이유 없음."""
    out = []
    for p in ps:
        if p['k'] == 'img':
            out.append(p)
            continue
        h = p['html'] if p['k'] == 'text' else ''.join(f'<p>{l}</p>' for l in p['html'].split('<br>')) + '<p><br></p>'
        if out and out[-1]['k'] == 'text':
            out[-1] = {'k': 'text', 'html': out[-1]['html'] + h, 'plain': (out[-1]['plain'] + '\n\n' + p['plain']).strip()}
        else:
            out.append({'k': 'text', 'html': h, 'plain': p['plain'].strip()})
    tags = (tags or '').strip()
    if tags and not any(p['k'] == 'text' and tags in p['plain'] for p in out):
        if out and out[-1]['k'] == 'text':
            out[-1] = {**out[-1], 'html': out[-1]['html'] + f'<p>{html.escape(tags)}</p>', 'plain': out[-1]['plain'] + '\n\n' + tags}
        else:
            out.append({'k': 'text', 'html': f'<p>{html.escape(tags)}</p>', 'plain': tags})
    # 본문 글자는 BODY_STYLE로 못박음 (261129 소제목 24px가 뒤 본문까지 번져 커짐 → 사장님 "나눔고딕 15로 바꿔서 내가 올렸어")
    for p in out:
        if p['k'] == 'text':
            p['html'] = re.sub(r'<p>(?!<br>)(.*?)</p>', rf'<p><span style="{BODY_STYLE}">\1</span></p>', p['html'])
    return out


# 261129 사장님 "이거는 니가 추천해줘야지" → 추천안 나눔바른고딕 16 채택 (휴대폰 독자·나눔스퀘어 소제목과 같은 계열)
BODY_STYLE = "font-family:'나눔바른고딕',NanumBarunGothic,nanumbarungothic,sans-serif;font-size:16px;"


PAGE =r'''<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>__TITLE__</title>
<style>
:root{--bg:#eef1ec;--paper:#fff;--ink:#1f2420;--muted:#68716a;--line:#d8ddd6;--accent:#03a94f;--done:#e6f4ea}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.7 -apple-system,"Malgun Gothic","Apple SD Gothic Neo",sans-serif}
.bar{position:sticky;top:0;z-index:5;background:var(--paper);border-bottom:1px solid var(--line);padding:10px 16px}
.bar-in{max-width:760px;margin:0 auto;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.bar b{margin-right:auto}
button{font:inherit;font-size:14px;border:1px solid var(--line);background:#fff;border-radius:8px;padding:7px 12px;cursor:pointer}
#next{background:var(--accent);color:#fff;border-color:var(--accent);font-weight:700;font-size:16px;padding:10px 18px}
#state{font-variant-numeric:tabular-nums;color:var(--muted)}
.wrap{max-width:760px;margin:0 auto;padding:16px}
.guide{background:#fff6d6;color:#6a5300;border-radius:10px;padding:10px 14px;font-size:14px;margin-bottom:14px}
.pc{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin-bottom:10px;cursor:pointer}
.pc.cur{outline:3px solid var(--accent)}.pc.done{background:var(--done);opacity:.7}
.pc .no{font-size:12px;color:var(--muted)}.pc img{display:block;max-width:100%;max-height:320px;border-radius:4px}
.pc .t p{margin:0}
.toast{position:fixed;left:50%;bottom:20px;transform:translateX(-50%);background:#222;color:#fff;padding:9px 16px;border-radius:20px;opacity:0;transition:opacity .2s}
.toast.on{opacity:1}
</style></head><body>
<div class="bar"><div class="bar-in"><b>__TITLE_ESC__</b>
<button id="cpTitle">제목 복사</button><button id="cpTags">태그 복사</button><button id="cpCmt" hidden>고정댓글 복사</button>
<span id="state"></span><button id="next">다음 복사 ▶</button></div></div>
<div class="wrap">
<div class="guide">브라우저와 네이버 에디터를 <b>창 두 개로 나란히</b> 띄우고: <b>다음 복사</b> → 에디터에 <b>Ctrl+V</b> 반복.
잘못 붙였으면 해당 칸을 눌러 그 조각부터 다시 복사. 끝나면 대표 사진 지정·태그·카테고리(__CAT__) 확인 후 발행.</div>
<div id="list"></div></div><div class="toast" id="toast"></div>
<script>
const D = __DATA__;
const $ = id => document.getElementById(id);
let i = 0;
const toast = t => { const e = $('toast'); e.textContent = t; e.classList.add('on'); clearTimeout(toast.t); toast.t = setTimeout(() => e.classList.remove('on'), 1600); };
const list = $('list');
D.pieces.forEach((p, k) => {
  const el = document.createElement('div'); el.className = 'pc'; el.dataset.k = k;
  el.innerHTML = `<div class="no">${k + 1}. ${p.k === 'text' ? '글' : p.label}</div>` + (p.k === 'img' ? `<img src="${p.src}">` : `<div class="t">${p.html}</div>`);
  el.onclick = () => { i = k; copy(); };
  list.appendChild(el);
});
function mark() {
  document.querySelectorAll('.pc').forEach((e, k) => { e.classList.toggle('done', k < i); e.classList.toggle('cur', k === i); });
  const p = D.pieces[i];
  $('state').textContent = i < D.pieces.length ? `${i + 1}/${D.pieces.length} · 다음은 ${{img: '사진', link: '링크'}[p.k] || '글'}` : '다 붙였어요 ✓';
}
async function copy() {
  const p = D.pieces[i]; if (!p) return;
  try {
    if (p.k === 'img') {
      const png = await new Promise(res => { const im = new Image(); im.onload = () => { const c = document.createElement('canvas');
        c.width = im.naturalWidth; c.height = im.naturalHeight; c.getContext('2d').drawImage(im, 0, 0); c.toBlob(res, 'image/png'); }; im.src = p.src; });
      await navigator.clipboard.write([new ClipboardItem({ 'image/png': png })]);
    } else if (p.k === 'link') {
      await navigator.clipboard.writeText(p.plain);
      toast(`${i + 1}번 링크 — Ctrl+V, 카드가 안 생기면 주소 끝에서 Enter`); i++; mark(); return;
    } else {
      await navigator.clipboard.write([new ClipboardItem({ 'text/html': new Blob([p.html], { type: 'text/html' }), 'text/plain': new Blob([p.plain], { type: 'text/plain' }) })]);
    }
    toast(`${i + 1}번 복사 — 에디터에 Ctrl+V`); i++; mark();
  } catch (e) { toast('복사가 막혔어요 — README의 --serve로 열어 주세요'); console.error(e); }
}
$('next').onclick = copy;
const plain = (t, m) => navigator.clipboard.writeText(t).then(() => toast(m), () => toast('복사가 막혔어요'));
$('cpTitle').onclick = () => plain(D.title, '제목 복사');
$('cpTags').onclick = () => plain(D.tags, '태그 복사');
if (D.comment) {
  $('cpCmt').hidden = false; $('cpCmt').onclick = () => plain(D.comment, '고정댓글 복사 — 발행 후 댓글에 붙이고 고정');
  const el = document.createElement('div'); el.className = 'pc';
  el.innerHTML = '<div class="no">고정댓글 (발행 후 댓글로 달고 고정)</div><div class="t">' + D.comment.split('\n').map(l => l ? l.replace(/&/g,'&amp;').replace(/</g,'&lt;') : '&nbsp;').map(l => '<p>' + l + '</p>').join('') + '</div>';
  el.onclick = () => plain(D.comment, '고정댓글 복사'); list.appendChild(el);
}
mark();
</script></body></html>'''


def sync_nas(out):
    src = str(out.resolve())
    root = 'D:\\10_CONTENTS\\03_블로그\\'
    if not src.lower().startswith(root.lower()) or not Path('Z:\\10_CONTENTS\\03_블로그').exists():
        if src.lower().startswith(root.lower()):
            print('NAS 복사 못 함: Z: 드라이브(NAS)가 연결돼 있지 않아요')
        return
    import subprocess
    dst = 'Z:' + src[2:]
    r = subprocess.run(['robocopy', src, dst, '/E', '/XO', '/NFL', '/NDL', '/NJH', '/NJS', '/NP'], capture_output=True)
    print(f'NAS 반영: {dst}' if r.returncode < 8 else f'NAS 복사 실패(robocopy {r.returncode}): {dst}')


def main():
    ap = argparse.ArgumentParser(description='네이버 블로그 원고 페이지 만들기')
    ap.add_argument('spec', help='원고 JSON (docs/blog.md 형식)')
    ap.add_argument('--serve', action='store_true', help='만든 뒤 localhost로 띄워 브라우저 열기')
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding='utf-8'))
    for k in ('slug', 'title', 'blocks'):
        if k not in spec:
            sys.exit(f'원고 JSON에 "{k}"가 없어요')
    global SPEC_DIR
    SPEC_DIR = Path(a.spec).resolve().parent
    # 캠핑장 폴더(올린 글은 001_봉화별캠핑장\, 안 올린 글은 더360캠핑장\)에 원고·사진\·결과물을 함께 둔다 (261031).
    # 그런 폴더가 아니면 예전처럼 JSON 옆 {slug}\
    camp_dir = re.match(r'(\(완\))?\d{3}_', SPEC_DIR.name) or SPEC_DIR.name == Path(a.spec).stem  # (완) = 발행 끝난 글
    out = SPEC_DIR if camp_dir else SPEC_DIR / spec['slug']
    out.mkdir(parents=True, exist_ok=True)
    ps = pieces(spec, out)
    cmt = make_comment(spec.get('comment'))
    if cmt:
        (out / '고정댓글.txt').write_text(cmt + '\n', encoding='utf-8')
    data = json.dumps({'title': spec['title'], 'tags': spec.get('tags', ''), 'pieces': ps, 'comment': cmt}, ensure_ascii=False)
    page = (PAGE.replace('__DATA__', data).replace('__TITLE_ESC__', html.escape(spec['title']))
            .replace('__TITLE__', html.escape(spec['slug'] + ' 원고')).replace('__CAT__', html.escape(spec.get('category', '캠핑장 후기'))))
    (out / 'post.html').write_text(page, encoding='utf-8')
    n_img = sum(p['k'] == 'img' for p in ps)
    print(f'완료: {out / "post.html"}  (조각 {len(ps)}개 · 사진 {n_img}장)')
    # 블로그 폴더(D:\10_CONTENTS\03_블로그\…)면 같은 경로의 NAS(Z:)에도 바로 복사 — 밖에서 NAS로 열어 예약 등록함 (261206 사장님)
    sync_nas(out)
    if a.serve:
        import functools, http.server, threading, webbrowser
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
        url = f'http://127.0.0.1:{srv.server_address[1]}/post.html'
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
        print(f'열기: {url}  (다 붙였으면 Ctrl+C로 종료)')
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
