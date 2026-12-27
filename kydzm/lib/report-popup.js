/* 주간 리포트 팝업 + '확인함' 기록 (사용자 261130 '팝업창으로 띄워주면 어때? 확인완료 누르면 안나오게')
 * - 리포트: 비공개 cupas reports/{instagram,youtube,tiktok,threads,deals}.json (성과 분석과 같은 파일)
 * - 확인함: 비공개 cupas state/report_seen.json {ids:[], updated_at} — PC에서 확인하면 폰에서도 안 뜸
 * - 팝업은 주간 카드(badgeType weekly) 14일 안 것 + 월간 카드(monthly) 20일 안 것 (월간은 사장님 261221 '월간 분석카드도 팝업으로'). 숫자는 이 공개 저장소에 두지 않음.
 */
(function () {
  const REPO = 'kydxyz-git/cupas';
  const CHANNELS = [
    { key: 'instagram', label: '인스타' }, { key: 'youtube', label: '유튜브' },
    { key: 'tiktok', label: '틱톡' }, { key: 'threads', label: '쓰레드' }, { key: 'deals', label: '딜 보드' }, { key: 'search', label: '구글 검색' },
  ];
  const CH_LABEL = Object.fromEntries(CHANNELS.map(c => [c.key, c.label]));
  const CH_COLOR = { youtube: '#e5322d', instagram: '#d6327a', tiktok: '#17b5b0', threads: '#6b6b6b', deals: '#2f9e5b', search: '#2563eb' };
  const SEEN_PATH = 'state/report_seen.json';
  const LS_SEEN = 'kydz_report_seen';
  const SS_LATER = 'kydz_report_later';

  function token() { try { return localStorage.getItem('kydz_cupas_gh_token') || localStorage.getItem('kydz_admin_gh_token') || ''; } catch (e) { return ''; } }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
  function hdr(raw) {
    return { Authorization: `Bearer ${token()}`, Accept: raw ? 'application/vnd.github.raw+json' : 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' };
  }
  function lsSeen() { try { return JSON.parse(localStorage.getItem(LS_SEEN) || '[]'); } catch (e) { return []; } }
  function lsSave(ids) { try { localStorage.setItem(LS_SEEN, JSON.stringify(ids)); } catch (e) {} }

  async function loadReports() {
    if (!token()) return [];
    const all = await Promise.all(CHANNELS.map(async c => {
      try {
        const r = await fetch(`https://api.github.com/repos/${REPO}/contents/reports/${c.key}.json?ref=main&t=${Date.now()}`, { headers: hdr(true), cache: 'no-store' });
        if (!r.ok) return [];
        const j = await r.json();
        return (j.reports || []).map(x => ({ ...x, channel: x.channel || c.key }));
      } catch (e) { return []; }
    }));
    return all.flat();
  }

  // 확인함 목록 — 저장소 + 이 브라우저 기록을 합침
  async function readSeen() {
    const local = lsSeen();
    if (!token()) return { ids: new Set(local), sha: null };
    try {
      const r = await fetch(`https://api.github.com/repos/${REPO}/contents/${SEEN_PATH}?ref=main&t=${Date.now()}`, { headers: hdr(false), cache: 'no-store' });
      if (r.status === 404) return { ids: new Set(local), sha: null };
      if (!r.ok) return { ids: new Set(local), sha: undefined };
      const j = await r.json();
      const txt = decodeURIComponent(escape(atob(j.content.replace(/\n/g, ''))));
      const ids = new Set([...(JSON.parse(txt).ids || []), ...local]);
      return { ids, sha: j.sha };
    } catch (e) { return { ids: new Set(local), sha: undefined }; }
  }
  async function seenSet() { return (await readSeen()).ids; }

  // 확인함 저장 (겹치면 최신본 다시 받아 3번까지)
  async function markSeen(newIds) {
    newIds = (newIds || []).filter(Boolean);
    if (!newIds.length) return;
    lsSave([...new Set([...lsSeen(), ...newIds])].slice(-300));
    if (!token()) return;
    for (let i = 0; i < 3; i++) {
      const cur = await readSeen();
      if (cur.sha === undefined) return;   // 읽기 실패 — 이 브라우저 기록만 남김
      const ids = [...new Set([...cur.ids, ...newIds])].slice(-300);
      const body = JSON.stringify({ ids, updated_at: new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 19) + '+09:00' }, null, 2) + '\n';
      const put = await fetch(`https://api.github.com/repos/${REPO}/contents/${SEEN_PATH}`, {
        method: 'PUT', headers: { ...hdr(false), 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: 'chore(board): 주간 리포트 확인함', content: btoa(unescape(encodeURIComponent(body))), ...(cur.sha ? { sha: cur.sha } : {}) }),
      });
      if (put.ok) return;
      if (put.status !== 409 && put.status !== 422) return;
      await new Promise(r => setTimeout(r, 600 + i * 800));
    }
  }

  function isWeekly(r) { return r.badgeType === 'weekly'; }
  function isMonthly(r) { return r.badgeType === 'monthly'; }
  function kindLabel(r) { return isMonthly(r) ? '월간 리포트' : '주간 리포트'; }
  function recent(r, days) {
    const cut = new Date(Date.now() + 9 * 3600e3 - days * 86400e3).toISOString().slice(0, 10);
    return (r.analyzedAt || '') >= cut;
  }

  function css() {
    if (document.getElementById('krp-style')) return;
    const st = document.createElement('style');
    st.id = 'krp-style';
    st.textContent = `
.krp-back{position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:9000;display:flex;align-items:center;justify-content:center;padding:16px}
.krp{background:var(--card,#fff);color:var(--text,#1a1a1a);border-radius:16px;width:100%;max-width:460px;max-height:86vh;display:flex;flex-direction:column;box-shadow:0 12px 40px rgba(0,0,0,.25);overflow:hidden}
.krp-top{display:flex;align-items:center;gap:8px;padding:14px 16px 6px;font-size:12px;color:var(--muted,#888)}
.krp-top b{color:var(--text,#1a1a1a);font-size:13px}
.krp-ch{padding:3px 9px;border-radius:999px;background:var(--soft,#f2f2f2);font-weight:700;color:var(--text,#1a1a1a)}
.krp-cnt{margin-left:auto}
.krp-body{padding:4px 16px 12px;overflow:auto}
/* 스크롤 (사용자 261214 '팝업창 스크롤이 없어서 하단으로 내려갈수가 없어') — 감싼 상자가 글 길이만큼 늘어 바닥이 잘리던 것: 가운데만 줄어들며 스크롤 */
.krp{max-height:86dvh}
.krp-main{flex:1 1 auto;min-height:0;display:flex;flex-direction:column}
.krp-top,.krp-foot{flex:none}
.krp-body{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain}
.krp-title{font-size:17px;font-weight:800;line-height:1.35;margin:4px 0 6px}
.krp-period{font-size:12px;color:var(--muted,#888);margin-bottom:10px}
.krp-one{font-size:14px;line-height:1.55;background:var(--soft,#f6f6f6);border-radius:10px;padding:10px 12px;margin-bottom:10px}
.krp-kpis{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:10px}
.krp-kpi{border:1px solid var(--line,#eee);border-radius:10px;padding:8px 10px}
.krp-kpi .l{font-size:11px;color:var(--muted,#888)}.krp-kpi .v{font-size:16px;font-weight:800}.krp-kpi .s{font-size:11px;color:var(--muted,#888)}
.krp-sec{margin:8px 0 0}.krp-sec h4{margin:0 0 4px;font-size:13px}
.krp-sec p{margin:0 0 4px;font-size:13px;line-height:1.5}
.krp-sec .act{font-size:12px;color:var(--info,#2563eb);margin-top:2px}
.krp-foot{display:flex;gap:6px;padding:10px 12px 12px;border-top:1px solid var(--line,#eee)}
.krp-foot button,.krp-foot a{flex:1;white-space:nowrap;border:1px solid var(--line,#ddd);background:var(--bg,#fff);color:var(--text,#1a1a1a);border-radius:10px;padding:10px 6px;font-size:13px;font-weight:700;cursor:pointer;text-align:center;text-decoration:none;font-family:inherit}
.krp-foot .ok{background:var(--pri-bg,#1a1a1a);color:var(--pri-fg,#fff);border-color:var(--pri-bg,#1a1a1a)}
.krp-nav{flex:0 0 36px!important;padding:10px 0!important}
/* 가독성 (사용자 261130 '가독성이 너무 떨어지네') — 글자·줄 간격 키우고, 항목은 '무엇'(굵게) / '왜'(아래 줄, 흐리게)로 나눔 */
.krp{max-width:520px}
.krp-body{padding:6px 18px 14px;word-break:keep-all;overflow-wrap:anywhere}
.krp-title{font-size:19px;line-height:1.4;margin:6px 0 4px}
.krp-one{font-size:15px;line-height:1.7;padding:12px 14px;margin-bottom:14px}
.krp-kpis{gap:8px;margin-bottom:14px}
.krp-kpi{padding:10px 12px}.krp-kpi .l{font-size:12px}.krp-kpi .v{font-size:20px;margin:2px 0}.krp-kpi .s{font-size:12px}
.krp-sec{margin:16px 0 0}
.krp-sec h4{font-size:14px;margin:0 0 8px;padding-left:8px;border-left:3px solid var(--krp-c,#888)}
.krp-item{margin:0 0 8px;padding:9px 12px;border-radius:10px;background:var(--soft,#f6f6f6);font-size:14px;line-height:1.6}
.krp-item .tag{display:inline-block;font-size:11px;font-weight:800;padding:1px 7px;border-radius:999px;margin-right:6px;vertical-align:1px;background:var(--line,#e5e5e5)}
.krp-item .tag.good{background:#2f9e5b;color:#fff}.krp-item .tag.bad{background:#e08a1e;color:#fff}
.krp-item .why{display:block;margin-top:3px;font-size:13px;color:var(--muted,#888)}
.krp-sec .act{font-size:13px;margin-top:4px}
/* 채널 색 (사용자 261130 '유튜브인지 인스타인지 팝업창 색으로 구분') — 위 띠·채널 칩·한 줄 요약 왼쪽 줄 */
.krp{border-top:6px solid var(--krp-c,#888)}
.krp-ch{background:var(--krp-c,#888)!important;color:#fff!important}
.krp-one{border-left:4px solid var(--krp-c,#888)}
/* 세 줄 요약 (261221) */
.krp-title{font-size:21px;line-height:1.35;margin:8px 0 14px}
.krb-nums{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:14px}
.krb-num{border:1px solid var(--line,#eee);border-radius:12px;padding:12px 8px;text-align:center}
.krb-num .v{font-size:22px;font-weight:900;line-height:1.2;word-break:keep-all}
.krb-num .l{font-size:12px;color:var(--muted,#888);margin-top:4px}
.krb-lines{display:flex;flex-direction:column;gap:8px}
.krb-line{display:flex;gap:10px;align-items:flex-start;padding:11px 13px;border-radius:12px;background:var(--soft,#f6f6f6);font-size:15px;line-height:1.5;font-weight:600}
.krb-line .ic{flex:none}
.krb-line.todo{border-left:4px solid var(--krp-c,#888)}
/* 카드 누르면 세부 (사장님 261228 '각 카드 누르면 좀더 세부내용 나오게') */
.krb-tap{cursor:pointer;color:inherit;font-family:inherit;width:100%;text-align:left;border:0;-webkit-tap-highlight-color:transparent}
.krb-num.krb-tap{border:1px solid var(--line,#eee);background:none;text-align:center;position:relative}
.krb-line.krb-tap .tx{flex:1;min-width:0}
.krb-tap .ar{flex:none;font-size:11px;color:var(--muted,#888);transition:transform .15s}
.krb-line .ar{align-self:center}
.krb-num .ar{display:block;margin-top:4px;line-height:1}
.krb-tap[aria-expanded=true] .ar{transform:rotate(180deg)}
.krb-num.krb-tap[aria-expanded=true]{border-color:var(--krp-c,#888);box-shadow:inset 0 0 0 1px var(--krp-c,#888)}
.krb-tap:focus-visible{outline:2px solid var(--krp-c,#888);outline-offset:2px}
.krb-more{padding:10px 13px;border:1px solid var(--line,#eee);border-radius:12px;font-size:14px;line-height:1.6}
.krb-more[hidden]{display:none}
.krb-nums+.krb-more{margin:-6px 0 14px}
.krb-more .it+.it{margin-top:10px;padding-top:10px;border-top:1px solid var(--line,#eee)}
.krb-more .hd{font-weight:800}
.krb-more .sb{color:var(--muted,#888);font-size:13px}
.krb-more .cells{display:flex;flex-wrap:wrap;gap:4px 12px;margin-top:3px;font-size:13px;color:var(--muted,#888)}
.krb-more .cells b{color:var(--text,#1a1a1a)}
`;
    document.head.appendChild(st);
  }

  // 한 항목: 앞 꼬리표(잘됨:/아쉬움:/[날짜 …])는 칩으로, ' — ' 앞은 굵게 '무엇', 뒤는 아래 줄 '왜'
  function itemHtml(p) {
    let s = String(p || '').trim(), tag = '', cls = '';
    const m = s.match(/^(잘됨|잘된|아쉬움|안됨|안된|주의|추천)\s*[:：]\s*/);
    if (m) { tag = m[1]; cls = /잘/.test(tag) ? 'good' : /아쉬|안/.test(tag) ? 'bad' : ''; s = s.slice(m[0].length); }
    else { const b = s.match(/^\[([^\]]{1,24})\]\s*/); if (b) { tag = b[1]; s = s.slice(b[0].length); } }
    const k = s.indexOf(' — ');
    const head = k > 0 ? s.slice(0, k) : s, why = k > 0 ? s.slice(k + 3) : '';
    return `<div class="krp-item">${tag ? `<span class="tag ${cls}">${esc(tag)}</span>` : ''}<b>${esc(head)}</b>${why ? `<span class="why">${esc(why)}</span>` : ''}</div>`;
  }

  // 세 줄 요약 (사장님 261221 '눈에 안들어와 핵심만 요약해서 보여줘', '주간도 마찬가지') — 카드의 brief가 있으면 그대로,
  // 없으면(옛 카드) 숫자 3개 + '할 것' 첫 줄만 잘라서. 자세한 건 '자세히'로.
  function cut(s, n) { s = String(s || '').replace(/\s+/g, ' ').trim(); const k = s.indexOf(' — '); if (k > 0) s = s.slice(0, k); return s.length > n ? s.slice(0, n - 1) + '…' : s; }
  function briefOf(r) {
    if (r.brief && (r.brief.nums || r.brief.good || r.brief.todo)) return { nums: (r.brief.nums || []).slice(0, 3), good: r.brief.good || '', bad: r.brief.bad || '', todo: r.brief.todo || '' };
    const ss = r.sections || [];
    const todoSec = ss.find(x => /할 것|추천|다음 주|이번 주|이번 달/.test(x.title || ''));
    return {
      nums: (r.kpis || []).slice(0, 3).map(k => ({ v: k.value, l: k.label })),
      good: '', bad: '',
      todo: todoSec ? cut((todoSec.body || [])[0] || todoSec.action, 60) : '',
    };
  }
  function briefHtml(r, cls) {
    const b = briefOf(r);
    const nums = b.nums.length ? `<div class="${cls}-nums">${b.nums.map(x => `<div class="${cls}-num"><div class="v">${esc(x.v)}</div><div class="l">${esc(x.l)}</div></div>`).join('')}</div>` : '';
    const line = (ic, t, c) => t ? `<div class="${cls}-line ${c}"><span class="ic">${ic}</span><span>${esc(t)}</span></div>` : '';
    return nums + `<div class="${cls}-lines">${line('👍', b.good, 'good')}${line('👎', b.bad, 'bad')}${line('👉', b.todo, 'todo')}</div>`;
  }
  // 카드 누르면 세부 (261228) — 세부 글을 따로 적지 않고, 그 리포트 본문(kpis·sections·표)에서 누른 줄과 말·숫자가 겹치는 것만 골라 보여 줌
  const grams = t => {
    const out = new Set();
    String(t || '').toLowerCase().split(/[^0-9a-z가-힣.,]+/).forEach(w => {
      w = w.replace(/[.,]+$/g, '').replace(/,/g, '');
      const num = w.match(/\d+(\.\d+)?/g) || [];
      num.forEach(x => { if (x.length > 1) out.add('#' + x); });
      w = w.replace(/[\d.]+/g, ' ');
      w.split(' ').forEach(p => { for (let k = 0; k + 2 <= p.length; k++) out.add(p.slice(k, k + 2)); });
    });
    return out;
  };
  function moreItems(r, kind, text) {
    const pool = [];
    (r.kpis || []).forEach(k => pool.push({ t: 'kpi', k, g: grams(`${k.label} ${k.value} ${k.sub || ''}`), name: grams(k.label) }));
    (r.sections || []).forEach(sec => {
      const isTodo = /할 것|추천|제안|다음|규칙/.test(sec.title || '');
      (sec.body || []).forEach(b => pool.push({ t: 'text', s: String(b), isTodo, g: grams(b) }));
      if (sec.action) pool.push({ t: 'text', s: String(sec.action), isTodo: true, g: grams(sec.action) });
      const tb = sec.table;
      if (tb && tb.rows) tb.rows.forEach(row => pool.push({ t: 'row', h: tb.headers || [], row, g: grams(row.join(' ')) }));
    });
    String(r.oneLiner || '').split(/\.\s+/).forEach(x => { if (x.trim()) pool.push({ t: 'text', s: x.trim(), g: grams(x) }); });
    const df = {};
    pool.forEach(p => p.g.forEach(x => { df[x] = (df[x] || 0) + 1; }));
    const q = grams(text), w = x => (x[0] === '#' ? 2.5 : 1) * Math.log(1 + pool.length / (df[x] || 1));
    pool.forEach(p => {
      let v = 0; q.forEach(x => { if (p.g.has(x)) v += w(x); });
      if (kind === 'num' && p.t === 'kpi' && [...p.name].some(x => q.has(x))) v *= 2;
      if (kind === 'todo') v *= p.isTodo ? 1.6 : 0.7;
      if (kind === 'good' && /^(잘됨|잘된)/.test(p.s || '')) v *= 1.3;
      if (kind === 'bad' && /^(아쉬움|안됨|안된|주의)/.test(p.s || '')) v *= 1.3;
      p.v = v;
    });
    const top = pool.filter(p => p.v > 0).sort((a, b) => b.v - a.v);
    return top.filter(p => p.v >= top[0].v * 0.5).slice(0, 3);
  }
  function moreHtml(r, kind, text) {
    const its = moreItems(r, kind, text);
    if (!its.length) return `<div class="it">${esc(r.oneLiner || '더 적힌 내용이 없어요')}</div>`;
    return its.map(p => {
      if (p.t === 'kpi') return `<div class="it"><span class="hd">${esc(p.k.label)} ${esc(p.k.value)}</span>${p.k.sub ? `<div class="sb">${esc(p.k.sub)}</div>` : ''}</div>`;
      if (p.t === 'row') return `<div class="it"><span class="hd">${esc(p.row[0])}</span><div class="cells">${p.row.slice(1).map((c, j) => `<span>${esc(p.h[j + 1] || '')} <b>${esc(c)}</b></span>`).join('')}</div></div>`;
      const k = p.s.indexOf(' — ');
      return `<div class="it">${k > 0 ? `<span class="hd">${esc(p.s.slice(0, k))}</span><div class="sb">${esc(p.s.slice(k + 3))}</div>` : esc(p.s)}</div>`;
    }).join('');
  }
  // 팝업용 세 줄 요약: 모양은 briefHtml과 같고 누르면 바로 밑에 펼쳐짐
  function tapHtml(r) {
    const b = briefOf(r), ar = '<span class="ar" aria-hidden="true">▼</span>';
    const nums = b.nums.length ? `<div class="krb-nums">${b.nums.map(x => `<button type="button" class="krb-num krb-tap" aria-expanded="false" data-k="num" data-t="${esc(`${x.l} ${x.v}`)}"><div class="v">${esc(x.v)}</div><div class="l">${esc(x.l)}</div>${ar}</button>`).join('')}</div><div class="krb-more" hidden></div>` : '';
    const line = (ic, t, c) => t ? `<button type="button" class="krb-line krb-tap ${c}" aria-expanded="false" data-k="${c}" data-t="${esc(t)}"><span class="ic">${ic}</span><span class="tx">${esc(t)}</span>${ar}</button><div class="krb-more" hidden></div>` : '';
    return nums + `<div class="krb-lines">${line('👍', b.good, 'good')}${line('👎', b.bad, 'bad')}${line('👉', b.todo, 'todo')}</div>`;
  }
  function toggleMore(btn, r, root) {
    const open = btn.getAttribute('aria-expanded') === 'true';
    root.querySelectorAll('.krb-tap').forEach(x => x.setAttribute('aria-expanded', 'false'));
    root.querySelectorAll('.krb-more').forEach(x => { x.hidden = true; });
    if (open) return;
    const box = btn.classList.contains('krb-num') ? btn.parentNode.nextElementSibling : btn.nextElementSibling;
    box.innerHTML = moreHtml(r, btn.dataset.k, btn.dataset.t);
    box.hidden = false;
    btn.setAttribute('aria-expanded', 'true');
    box.scrollIntoView({ block: 'nearest' });
  }
  function cardHtml(r, i, n) {
    return `
      <div class="krp-top"><span class="krp-ch">${esc(CH_LABEL[r.channel] || r.channel)}</span><b>${kindLabel(r)}</b> · ${esc(r.analyzedAt)}<span class="krp-cnt">${i + 1} / ${n}</span></div>
      <div class="krp-body">
        <div class="krp-title">${esc(r.title)}</div>
        ${tapHtml(r)}
      </div>`;
  }

  // 대시보드에서 부름: 안 본 주간 카드가 있으면 팝업
  async function popup(opts) {
    opts = opts || {};
    try { if (sessionStorage.getItem(SS_LATER) === '1') return; } catch (e) {}
    if (document.querySelector('.krp-back')) return;
    if (!token()) return;
    const [reports, seen] = await Promise.all([loadReports(), seenSet()]);
    const list = reports.filter(r => ((isWeekly(r) && recent(r, 14)) || (isMonthly(r) && recent(r, 20))) && !seen.has(r.id))
      .sort((a, b) => (b.analyzedAt || '').localeCompare(a.analyzedAt || ''));
    if (!list.length) return;
    css();
    let i = 0;
    const back = document.createElement('div');
    back.className = 'krp-back';
    back.innerHTML = '<div class="krp" role="dialog" aria-label="분석 리포트"><div class="krp-main"></div><div class="krp-foot"></div></div>';
    document.body.appendChild(back);
    const main = back.querySelector('.krp-main'), foot = back.querySelector('.krp-foot');
    const close = () => back.remove();
    const draw = () => {
      if (!list.length) { close(); return; }
      if (i >= list.length) i = list.length - 1;
      main.innerHTML = cardHtml(list[i], i, list.length);
      back.querySelector('.krp').style.setProperty('--krp-c', CH_COLOR[list[i].channel] || '#888');
      foot.innerHTML = `
        ${list.length > 1 ? '<button class="krp-nav" data-a="prev" aria-label="이전">‹</button>' : ''}
        <button data-a="later">나중에</button>
        <a href="${opts.insightsHref || 'insights.html'}#${encodeURIComponent(list[i].id)}" data-a="all">자세히</a>
        <button class="ok" data-a="ok">확인 완료</button>
        ${list.length > 1 ? '<button class="krp-nav" data-a="next" aria-label="다음">›</button>' : ''}`;
    };
    main.addEventListener('click', e => {
      const b = e.target.closest('.krb-tap');
      if (b) toggleMore(b, list[i], main);
    });
    foot.addEventListener('click', e => {
      const a = e.target.closest('[data-a]'); if (!a) return;
      const act = a.dataset.a;
      if (act === 'prev') { i = (i - 1 + list.length) % list.length; draw(); }
      else if (act === 'next') { i = (i + 1) % list.length; draw(); }
      else if (act === 'later') { try { sessionStorage.setItem(SS_LATER, '1'); } catch (er) {} close(); }
      else if (act === 'ok') { const r = list.splice(i, 1)[0]; markSeen([r.id]); draw(); }
      else if (act === 'all') { markSeen([list[i].id]); }
    });
    back.addEventListener('click', e => { if (e.target === back) { try { sessionStorage.setItem(SS_LATER, '1'); } catch (er) {} close(); } });
    draw();
  }

  window.kydzReports = { popup, seenSet, markSeen, loadReports, briefOf, briefHtml, moreItems };
})();
