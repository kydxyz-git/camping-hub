// 인스타 '내 정보 내보내기' 파일에서 팔로워·팔로잉 아이디 읽기. 브라우저 안에서만 읽고 어디로도 보내지 않음.
// 받는 것: 압축 파일(zip) 그대로, 또는 followers_1.json · following.json (HTML 형식도 됨)
const dec = new TextDecoder(), NAME = /(?:^|\/)(followers(?:_\d+)?|following)(?: ?\(\d+\))?\.(json|html)$/i, OK = /^[a-z0-9._]{1,30}$/;

async function unzip(f) {
  const tail = new Uint8Array(await f.slice(Math.max(0, f.size - 65557)).arrayBuffer()), tv = new DataView(tail.buffer); let e = tail.length - 22;
  while (e >= 0 && tv.getUint32(e, true) !== 0x06054b50) e--;
  if (e < 0) throw Error('압축 파일을 열 수 없습니다. 다시 받아 주세요');
  const n = tv.getUint16(e + 10, true), len = tv.getUint32(e + 12, true), off = tv.getUint32(e + 16, true);
  if (off === 0xffffffff || n === 0xffff) throw Error('파일이 너무 큽니다. 압축을 풀고 followers 파일만 넣어 주세요');
  const cd = new Uint8Array(await f.slice(off, off + len).arrayBuffer()), v = new DataView(cd.buffer), out = [];
  for (let p = 0, i = 0; i < n; i++) {
    const m = v.getUint16(p + 10, true), size = v.getUint32(p + 20, true), nl = v.getUint16(p + 28, true), at = v.getUint32(p + 42, true), name = dec.decode(cd.subarray(p + 46, p + 46 + nl));
    p += 46 + nl + v.getUint16(p + 30, true) + v.getUint16(p + 32, true); if (!NAME.test(name)) continue;
    const h = new DataView(await f.slice(at, at + 30).arrayBuffer()), s = at + 30 + h.getUint16(26, true) + h.getUint16(28, true), b = f.slice(s, s + size);
    out.push({ name, text: await (m === 8 ? new Response(b.stream().pipeThrough(new DecompressionStream('deflate-raw'))).text() : b.text()) });
  }
  return out;
}
function ids(name, text) {
  const link = s => String(s || '').match(/instagram\.com\/(?:_u\/)?([\w.]+)/)?.[1];
  if (/html$/i.test(name)) return [...new DOMParser().parseFromString(text, 'text/html').querySelectorAll('a[href]')].map(a => link(a.getAttribute('href')));
  const d = JSON.parse(text), L = Array.isArray(d) ? d : Object.values(d).find(Array.isArray) || [];
  return L.map(x => x.string_list_data?.[0]?.value || link(x.string_list_data?.[0]?.href) || x.title);
}
export async function readFollow(files) {
  const r = { followers: new Set(), following: new Set() }; let found = false;
  for (const f of files) for (const x of /\.zip$/i.test(f.name) ? await unzip(f) : [{ name: f.name, text: await f.text() }]) {
    const k = x.name.match(NAME); if (!k) continue; const to = /^followers/i.test(k[1]) ? 'followers' : 'following'; let L;
    try { L = ids(x.name, x.text); } catch { throw Error(`${x.name.split('/').pop()} 파일을 읽지 못했습니다. 다시 받아 주세요`); }
    if (to === 'followers') found = true; for (const u of L) { const y = String(u || '').toLowerCase(); if (OK.test(y)) r[to].add(y); }
  }
  if (!found || !r.followers.size) throw Error("이 파일에는 팔로워 목록이 없습니다. '팔로워 및 팔로잉'을 골라 받은 파일을 넣어 주세요");
  return r;
}
