// 추첨 화면(1080x1920). 시각 t만 주면 그 순간을 그림 → 화면 재생과 영상 저장이 똑같이 나옴
export const W = 1080, H = 1920, FPS = 60;
const YEL = '#ffe873', WAT = '#78cdeb', SUB = '#a9b8c4', NAVY = 'rgba(8,18,32,';
const D0 = 4, T1 = 1.3, T2 = 2.35, R0 = 4.1, SPIN = 2.3, HOLD = 1, CX = 540, CY = 900, R = 345;
const fade = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a))), out = x => 1 - (1 - x) ** 3;
const font = (w, s) => `${w} ${s}px Pre, "Segoe UI Emoji", "Apple Color Emoji", "Noto Color Emoji", sans-serif`;
export const mask = u => u.slice(0, 3) + '*'.repeat(Math.max(3, Math.min(5, u.length - 3)));
const cv = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
const rng = s => () => ((s = Math.imul(s ^ s >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0) >>> 0) / 4294967296;
const cum = [0]; for (let i = 0; i <= 1000; i++) { const p = i / 1000; cum.push(cum[i] + Math.min(1, p / .18) ** 1.5 * (1 - p) ** 1.8); }
const ease = p => { p = Math.max(0, Math.min(1, p)) * 1000; if (p >= 1000) return 1; const i = p | 0; return (cum[i] + (cum[i + 1] - cum[i]) * (p - i)) / cum[1000]; };

// 모두 같은 확률로 n명. 브라우저의 암호용 난수 사용
export function pick(list, n) {
  const a = [...list], u = new Uint32Array(1);
  for (let i = 0; i < n; i++) { const m = a.length - i, top = 4294967296 - 4294967296 % m; do crypto.getRandomValues(u); while (u[0] >= top); const j = i + u[0] % m; [a[i], a[j]] = [a[j], a[i]]; }
  return a.slice(0, n);
}

export function makeScene({ all, pool, cands, wins, place, prize, bg, follow = true }) {
  const nw = wins.length, rounds = wins.map((_, i) => [R0 + i * (SPIN + HOLD), R0 + i * (SPIN + HOLD) + SPIN]), TE = rounds[nw - 1][1] + HOLD + .2, dur = TE + 2.2;
  // 배경: 사진을 흐리고 어둡게
  const ph = cv(540, 960), pc = ph.getContext('2d'), k = Math.max(540 / bg.width, 960 / bg.height);
  pc.imageSmoothingQuality = 'high'; pc.drawImage(bg, 270 - bg.width * k / 2, 480 - bg.height * k / 2, bg.width * k, bg.height * k);
  const s1 = cv(180, 320), s2 = cv(90, 160);
  for (const [a, b] of [[ph, s1], [s1, s2], [s2, s1], [s1, ph]]) { const c = b.getContext('2d'); c.imageSmoothingQuality = 'high'; c.drawImage(a, 0, 0, b.width, b.height); }
  pc.fillStyle = 'rgba(8,20,36,.62)'; pc.fillRect(0, 0, 540, 960);
  const gr = pc.createLinearGradient(0, 0, 0, 960); for (let i = 0; i <= 10; i++) gr.addColorStop(i / 10, `rgba(4,10,20,${.94 * Math.abs(i / 10 - .45) ** 1.3})`); pc.fillStyle = gr; pc.fillRect(0, 0, 540, 960);

  // 흐르는 아이디: 세로로 긴 그림을 미리 만들어 한 장에 1픽셀씩
  const LN = 64, r = rng(11), P = new Set(pool), C = new Set(cands);
  const cols = [0, 1, 2, 3].map(() => {
    const q = all.map(u => [r(), u]).sort((a, b) => a[0] - b[0]).map(x => x[1]).slice(0, 60), per = q.length * LN, h = Math.ceil((H + per) / per) * per;
    const g = [0, 1, 2].map(() => { const c = cv(270, h), x = c.getContext('2d'); x.font = font(600, 30); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = 'rgba(205,225,235,.45)'; return [c, x]; });
    for (let i = 0; i < h / LN; i++) { const u = q[i % q.length]; g[C.has(u) ? 2 : P.has(u) ? 1 : 0][1].fillText(mask(u), 135, i * LN + 32); }
    return { g: g.map(x => x[0]), per, off: r() * 2000 | 0 };
  });
  const idl = cv(W, H), ic = idl.getContext('2d'), eg = ic.createLinearGradient(0, 0, 0, H); [[0, 0], [.22, 1], [.78, 1], [1, 0]].forEach(([p, a]) => eg.addColorStop(p, `rgba(0,0,0,${a})`));

  // 룰렛: 회차마다 앞에서 뽑힌 분을 뺀 판
  const slice = (n, i) => n % 2 && i === n - 1 ? '#0c243c' : i % 2 ? '#1c4e70' : '#10304e';
  const wheels = wins.map((w, ri) => {
    const names = cands.filter(u => !wins.slice(0, ri).includes(u)), n = names.length, sw = 2 * Math.PI / n, wi = names.indexOf(w), rot = 4 * Math.PI + (wi + .5 + (rng(9 + ri * 7)() - .5) * .6) * sw;
    const draw = hl => {
      const c = cv(R * 2, R * 2), x = c.getContext('2d'); x.translate(R, R); const fs = Math.min(40, R * .62 * sw);
      names.forEach((u, i) => {
        const a = i * sw - Math.PI / 2, on = hl && i === wi; x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, R - 3, a, a + sw); x.closePath(); x.fillStyle = on ? YEL : slice(n, i); x.fill(); if (n > 1) { x.strokeStyle = WAT; x.lineWidth = Math.min(3, R * sw / 12); x.stroke(); }
        if (fs < 7) return;
        x.save(); x.rotate(a + sw / 2); x.translate(R * .58, 0); if (Math.sin((i + .5) * sw - rot) < -1e-6) x.rotate(Math.PI);
        x.font = font(700, fs); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = on ? '#14202a' : '#fff'; x.fillText('@' + mask(u), 0, 0, R * .74); x.restore();
      });
      x.beginPath(); x.arc(0, 0, R - 3, 0, 7); x.strokeStyle = WAT; x.lineWidth = 6; x.stroke(); return c;
    };
    return { rot, a: draw(false), b: draw(true) };
  });
  const cr = rng(5), conf = Array.from({ length: 170 }, () => ({ a: cr() * 6.283, v: 500 + cr() * 900, s: cr() * 16 - 8, c: [YEL, WAT, '#ff8c78', '#fff', '#b4f0aa'][cr() * 5 | 0], w: 12 + cr() * 10, h: 6 + cr() * 6 }));

  return { dur, frame(g, t) {
    const al = (a, fn) => { if (a <= 0) return; g.save(); g.globalAlpha *= a; fn(); g.restore(); };
    const text = (s, y, w, size, col, { x = 540, max = 960, align = 'center', sh = true } = {}) => {
      g.font = font(w, size); const m = g.measureText(s).width; if (m > max) g.font = font(w, size *= max / m);
      g.textAlign = align; g.textBaseline = 'middle'; if (sh) { g.fillStyle = 'rgba(0,0,0,.5)'; g.fillText(s, x + 2, y + 4); } g.fillStyle = col; g.fillText(s, x, y);
    };
    const box = (x, y, w, h, rad, fill, line) => { g.beginPath(); g.roundRect(x, y, w, h, rad); if (fill) { g.fillStyle = fill; g.fill(); } if (line) { g.strokeStyle = line[0]; g.lineWidth = line[1]; g.stroke(); } };
    const paper = (t0, cx, cy) => { const d = t - t0; if (d <= 0 || d > 2.6) return; const f = d * Math.exp(-d * .9) * .9;
      for (const p of conf) { g.save(); g.globalAlpha *= 1 - d / 2.6; g.translate(cx + Math.cos(p.a) * p.v * f, cy + Math.sin(p.a) * p.v * f + 260 * d * d); g.rotate(p.s * d); g.fillStyle = p.c; const h = p.h * Math.abs(Math.cos(p.s * d * 1.3)); g.fillRect(-p.w / 2, -h / 2, p.w, h); g.restore(); } };

    g.globalAlpha = 1; g.imageSmoothingQuality = 'high'; const z = 2 * (1.03 + .05 * t / dur); g.drawImage(ph, 540 - 270 * z, 960 - 480 * z, 540 * z, 960 * z);
    if (t < D0) {                                            // 첫 화면: 숫자만 줄어듦 (조건 글은 안 넣음)
      ic.globalCompositeOperation = 'source-over'; ic.clearRect(0, 0, W, H); const ga = [1 - fade(t, T1, T1 + .5), follow ? 1 - fade(t, T2, T2 + .5) : 1, 1];
      cols.forEach((c, i) => { const y = (c.off + Math.round(t * FPS)) % c.per; c.g.forEach((im, k) => { if (ga[k] > 0) { ic.globalAlpha = ga[k]; ic.drawImage(im, i * 270, y - c.per); } }); });
      ic.globalAlpha = 1; ic.globalCompositeOperation = 'destination-in'; ic.fillStyle = eg; ic.fillRect(0, 0, W, H);
      al(fade(t, 0, .4) * (1 - fade(t, D0 - .5, D0)), () => g.drawImage(idl, 0, 0));
      al(fade(t, 0, .35) * (1 - fade(t, D0 - .35, D0)), () => {
        g.translate(0, 90); box(90, 430, 900, 690, 40, NAVY + '.73)'); if (place) text('🌲 ' + place, 522, 600, 46, WAT, { max: 820 }); text(prize + ' 추첨', 622, 900, 96, '#fff', { max: 820 });
        const p = fade(t, T1, T1 + .5), q = follow ? fade(t, T2, T2 + .5) : p, n = Math.round(t < T1 ? all.length * out(fade(t, .2, .8)) : !follow || t < T2 ? all.length + (pool.length - all.length) * out(p) : pool.length + (cands.length - pool.length) * out(q));
        text(String(n), 815, 900, 170, q >= 1 ? YEL : '#fff'); g.font = font(900, 170); text('명', 855, 600, 44, SUB, { x: 540 + g.measureText(String(n)).width / 2 + 45 });
        text(t < T1 ? '댓글 단 분' : q < 1 ? '참여 조건 확인 중' : '최종 추첨 대상', 948, 600, 40, SUB);
        al(fade(t, T2 + .6, T2 + .9), () => text(`${nw}명을 뽑아요 🎁`, 1050, 700, 50, '#fff'));
      });
    }
    if (t >= R0 - .3 && t < TE) {                            // 룰렛
      const i = Math.max(0, Math.min(nw - 1, Math.floor((t - R0) / (SPIN + HOLD)))), [a, b] = rounds[i], w = wheels[i];
      paper(b, CX, CY - R);
      al(fade(t, R0 - .3, R0) * (1 - fade(t, TE - .3, TE)), () => {
        text(nw > 1 ? `${i + 1}번째 당첨자` : '당첨자는?', 465, 700, 54, '#fff');
        g.save(); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 45; g.shadowOffsetY = 12; g.beginPath(); g.arc(CX, CY, R - 4, 0, 7); g.fillStyle = '#10304e'; g.fill(); g.restore();
        const put = (im, r, o) => al(o, () => { g.translate(CX, CY); g.rotate(-r); g.drawImage(im, -R, -R); });
        if (t >= b) { put(w.a, w.rot, 1); put(w.b, w.rot, fade(t, b, b + .18)); }
        else {
          const at = x => w.rot * ease((x - a) / SPIN), st = at(t + .5 / FPS) - at(t - .5 / FPS), n = Math.max(1, Math.min(16, Math.round(st / .014)));
          for (let k = 0; k < n; k++) put(w.a, at(t) + st * .75 * ((k + .5) / n - .5), 1 / (k + 1));   // 빠를 때만 번짐
          if (i) put(wheels[i - 1].b, wheels[i - 1].rot, 1 - fade(t, a, a + .25));
        }
        g.beginPath(); g.arc(CX, CY, 44, 0, 7); g.fillStyle = '#081220'; g.fill(); g.strokeStyle = WAT; g.lineWidth = 6; g.stroke(); g.beginPath(); g.arc(CX, CY, 13, 0, 7); g.fillStyle = YEL; g.fill();
        g.beginPath(); g.moveTo(CX - 32, CY - R - 38); g.lineTo(CX + 32, CY - R - 38); g.lineTo(CX, CY - R + 36); g.fill();
        const sp = Math.min(92, 460 / nw), h = sp - Math.min(14, sp * .16);
        wins.forEach((u, j) => { const f = fade(t, rounds[j][1] + .1, rounds[j][1] + .4); al(f, () => { const y = 1312 + j * sp + (1 - out(f)) * 26; box(250, y, 580, h, h / 2, NAVY + '.84)', [YEL, 3]); text(String(j + 1), y + h / 2 + 2, 700, h * .6, SUB, { x: 300, sh: false }); text('@' + mask(u), y + h / 2 + 2, 700, h * .6, YEL, { x: 555, max: 440, sh: false }); }); });
      });
    }
    if (t >= TE - .1) {                                      // 마지막
      paper(TE, 540, 380); const e = out(fade(t, TE, TE + .5));
      al(fade(t, TE - .1, TE + .3), () => {
        text('당첨을 축하드려요 🎉', 660 + (1 - e) * 40, 900, 92, '#fff'); const sp = Math.min(122, 400 / nw);
        wins.forEach((u, j) => { const f = fade(t, TE + .1 + j * .12, TE + .45 + j * .12); al(f, () => text('@' + mask(u), 790 + sp / 2 + j * sp + (1 - out(f)) * 30, 900, sp * .69, YEL)); });
        text(`${place} ${prize} 🎁`.trim(), 1265, 600, 44, '#fff'); text('DM 드릴게요!', 1340, 600, 40, SUB); text('참여해 주신 모든 분 감사합니다 🙏', 1505, 600, 36, SUB);
      });
    }
  } };
}

// ---- 영상 저장: 브라우저 안에서 H.264 mp4로 (서버로 아무것도 안 보냄) ----
export async function toMp4(scene, onp) {
  if (!('VideoEncoder' in window)) throw Error('이 브라우저는 영상 저장이 안 됩니다. 크롬이나 엣지에서 열어 주세요');
  const base = { width: W, height: H, bitrate: 12e6, framerate: FPS, avc: { format: 'avc' } }; let cfg;
  for (const codec of ['avc1.64002A', 'avc1.4D402A', 'avc1.42E02A']) { const s = await VideoEncoder.isConfigSupported({ ...base, codec }).catch(() => 0); if (s?.supported) { cfg = { ...base, codec }; break; } }
  if (!cfg) throw Error('이 기기는 영상 저장이 안 됩니다. 컴퓨터 크롬에서 열어 주세요');
  const c = cv(W, H), g = c.getContext('2d', { alpha: false }), n = Math.round(scene.dur * FPS), S = []; let desc, err;
  const enc = new VideoEncoder({ error: e => err = e, output: (k, m) => { if (m?.decoderConfig?.description) { const d = m.decoderConfig.description; desc = new Uint8Array(d.buffer ? d.buffer.slice(d.byteOffset, d.byteOffset + d.byteLength) : d.slice(0)); } const b = new Uint8Array(k.byteLength); k.copyTo(b); S.push({ b, key: k.type === 'key', i: Math.round(k.timestamp * FPS / 1e6) }); } });
  enc.configure(cfg);
  for (let i = 0; i < n && !err; i++) {
    scene.frame(g, i / FPS); const f = new VideoFrame(c, { timestamp: Math.round(i * 1e6 / FPS), duration: Math.round(1e6 / FPS) }); enc.encode(f, { keyFrame: i % 60 === 0 }); f.close();
    while (enc.encodeQueueSize > 6 && !err) await new Promise(r => setTimeout(r, 2));
    if (i % 12 === 0) { onp?.(i / n); await new Promise(r => setTimeout(r)); }
  }
  if (!err) await enc.flush(); if (err) throw Error('영상을 만들다 멈췄습니다. 다시 눌러 주세요'); enc.close();
  if (S.length !== n || !desc) throw Error('영상 장면이 빠졌습니다. 다시 눌러 주세요');
  return mux(S, desc);
}
function mux(S, avcC) {
  const u32 = (...v) => { const b = new Uint8Array(v.length * 4), d = new DataView(b.buffer); v.forEach((x, i) => d.setInt32(i * 4, x | 0)); return b; }, u16 = (...v) => Uint8Array.from(v.flatMap(x => [x >> 8 & 255, x & 255])), str = s => Uint8Array.from(s, c => c.charCodeAt(0));
  const box = (t, ...p) => { const n = 8 + p.reduce((a, x) => a + x.length, 0), b = new Uint8Array(n); b.set(u32(n)); b.set(str(t), 4); let o = 8; for (const x of p) { b.set(x, o); o += x.length; } return b; };
  const n = S.length, TS = 15360, D = TS / FPS, dur = n * D, M = u32(0x10000, 0, 0, 0, 0x10000, 0, 0, 0, 0x40000000), z = k => new Uint8Array(k);
  const ftyp = box('ftyp', str('isom'), u32(512), str('isomiso2avc1mp41'));
  const moov = off => box('moov', box('mvhd', u32(0, 0, 0, TS, dur, 0x10000), u16(0x100, 0), z(8), M, z(24), u32(2)),
    box('trak', box('tkhd', u32(3, 0, 0, 1, 0, dur), z(8), u16(0, 0, 0, 0), M, u32(W << 16, H << 16)),
      box('mdia', box('mdhd', u32(0, 0, 0, TS, dur), u16(0x55c4, 0)), box('hdlr', u32(0, 0), str('vide'), z(12), str('v\0')),
        box('minf', box('vmhd', u32(1), z(8)), box('dinf', box('dref', u32(0, 1), box('url ', u32(1)))),
          box('stbl', box('stsd', u32(0, 1), box('avc1', z(6), u16(1), z(16), u16(W, H), u32(0x480000, 0x480000, 0), u16(1), z(32), u16(24, 0xffff), box('avcC', avcC))),
            box('stts', u32(0, 1, n, D)), ...(S.some((s, i) => s.i !== i) ? [box('ctts', u32(0x1000000, n, ...S.flatMap((s, i) => [1, (s.i - i) * D])))] : []),
            box('stss', u32(0, S.filter(s => s.key).length, ...S.flatMap((s, i) => s.key ? [i + 1] : []))), box('stsc', u32(0, 1, 1, n, 1)), box('stsz', u32(0, 0, n, ...S.map(s => s.b.length))), box('stco', u32(0, 1, off)))))));
  const size = S.reduce((a, s) => a + s.b.length, 0), off = ftyp.length + moov(0).length + 8;
  return new Blob([ftyp, moov(off), u32(size + 8), str('mdat'), ...S.map(s => s.b)], { type: 'video/mp4' });
}
