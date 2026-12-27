// 実況15点の「行事メニュー」と「3段ヘッダー」を、どの一般サイトにも同じ形で付ける道具（印 EV15・12/27）
//   サイトごとの設定＝sites/<host>.js（形は README.md）。apply(host, 道, html) は何度かけても同じ結果。設定の無いサイトは何もしない
//   使い方は ev15.js（取って・付けて・確かめて・上げる）。作り直しで消えないのは seo-system/lib/ev15-keep.js（push-files.js が上げる前に付け直す）
'use strict';
const fs = require('fs'), path = require('path');
const e = (s) => String(s).replace(/&(?!(?:amp|lt|gt|quot|#\d+);)/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
const jst = () => new Date(Date.now() + 324e5).toISOString().replace(/\D/g, '').slice(0, 12);
const cfgs = {};
const cfg = (h) => { if (h in cfgs) return cfgs[h]; const f = path.join(__dirname, 'sites', h + '.js'); const C = fs.existsSync(f) ? require(f) : null; if (C) { C.lt = [C.list[0], C.list[2] || ['実況', '一覧']]; C.live ||= C.list[0]; C.flash ||= C.list[0]; } return (cfgs[h] = C); };
const VER = () => { const c = fs.readFileSync(__dirname + '/base.css', 'utf8'); let n = 0; for (const x of c) n = (n * 31 + x.codePointAt(0)) >>> 0; return n.toString(36); };
const cssVer = (C) => { let n = 0; for (const x of C.css || '') n = (n * 31 + x.codePointAt(0)) >>> 0; return VER() + n.toString(36); };

// 3段目。ブラウザ（BI の common-parts.js）でもそのまま動くように、外の物を使わない。d={home,list,g:[…]}・g={r:道の正規表現,h:[url,[a,b]],t:[url,[a,b]],m,c,l,f,fn,s:[[見出し,[[url,印,名前]…]]…]}・x={live,flash}＝そのページの実況と速報
function BAR(d, p, x) {
  var q = function (s) { return String(s).replace(/&(?!amp;)/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); };
  if (p === '/' || (p === d.list[0] && !d.one)) return '';
  var o = null, own = null, i;
  for (i = 0; i < d.g.length; i++) if (new RegExp(d.g[i].r).test(p)) { o = d.g[i]; break; }
  if (!o) return '';
  var ok = ''; if (o.own) for (i in o.own) if (p.indexOf(i) === 0 && i.length > ok.length) { ok = i; own = o.own[i]; }
  var T = function (u, n) { return '<a class="evm-t" href="' + q(u) + '"' + (u === p ? ' aria-current="page"' : '') + '><span>' + q(n[0]) + '</span><span>' + q(n[1]) + '</span></a>'; };
  var L = (x && x.live) || o.l || d.live, F = (x && x.flash) || o.f || d.flash, M = o.t && o.t[0] !== (o.h || d.hub || d.lt)[0] ? o.t : null;
  var G = function (s) { return '<p class="evm-h">' + q(s[0]) + '</p><div class="evm-g">' + s[1].map(function (y) { return '<a href="' + q(y[0]) + '"' + (y[0] === p ? ' aria-current="page"' : '') + (/^https?:/.test(y[0]) ? ' rel="nofollow noopener"' : '') + '><b aria-hidden="true">' + y[1] + '</b>' + q(y[2]) + '</a>'; }).join('') + '</div>'; };
  return '<nav id="evm" class="google-auto-ads-ignore google-anno-skip" data-no-auto-ads="all" aria-label="' + q(o.n) + 'のメニュー" style="--c:' + (o.c || d.c || '#1d4f91') + '"><div class="evm-b">' + T('/', d.home) + T.apply(null, o.h || d.hub || d.lt) + (own && ok !== (o.h || d.hub || d.lt)[0] ? T(ok, own) : M ? T(M[0], M[1]) : '') +
    '<details class="evm-e"><summary><i aria-hidden="true"></i><span>' + q(o.m) + '</span></summary><div class="evm-p" google-side-rail-overlap="false"><div class="evm-i"><div class="evm-g"><a class="evm-l" href="' + q(L) + '">実況タイムライン</a><a class="evm-f" href="' + q(F) + '">' + q(o.fn || '速報') + '</a></div>' + (d.tocTop ? '<div class="evm-toc"></div>' : '') + o.s.map(G).join('') + (d.tocTop ? '' : '<div class="evm-toc"></div>') + '</div></div></details><a class="evm-l" href="' + q(L) + '">実況</a><a class="evm-f" href="' + q(F) + '">速報</a></div></nav>';
}
// 3段目の動き：☰を開いた時に「このページの中」を見出しから作る・押したら閉じる・#jk-now が無いページは最初の見出しを行き先にする
function MOVE() {
  var d = document, n = d.getElementById('evm'), h = d.getElementById('hd-m'); if (!n && !h) return;
  var D = n ? n.querySelector('details') : null, all = [h, D].filter(Boolean), toc = 0;
  var shut = function (k) { all.forEach(function (q) { if (q !== k) q.open = false; }); };
  function now() { if (d.getElementById('jk-now')) return; var f = d.querySelector('main h1,h1'); if (!f) return; var s = d.createElement('span'); s.id = 'jk-now'; f.parentNode.insertBefore(s, f); }
  now();
  if (D) D.addEventListener('toggle', function () {
    if (!D.open || toc) return; toc = 1; var b = n.querySelector('.evm-toc'), o = []; if (!b) return;
    [].forEach.call(d.querySelectorAll('main h2,article h2'), function (x) {
      if (o.length > 13 || !x.offsetParent) return; var s = x.closest('section[id],div[id]'), id = x.id || (s && s.querySelector('h2') === x ? s.id : ''), t = x.textContent.replace(/\s+/g, ' ').replace(/^[^\w\u3040-\u9fff\uff10-\uff5a]+/, '').split(/[｜（(]/)[0].trim(); if (t.length < 2) return; if (!id) id = x.id = 'evh' + o.length; o.push([id, t.length > 20 ? t.slice(0, 19) + '…' : t]);
    });
    if (o.length < 2) return; var p = d.createElement('p'), g = d.createElement('div'); p.className = 'evm-h'; p.textContent = 'このページの中'; g.className = 'evm-g';
    o.forEach(function (y) { var a = d.createElement('a'), i = d.createElement('b'); a.href = '#' + y[0]; i.textContent = '›'; i.setAttribute('aria-hidden', 'true'); a.appendChild(i); a.appendChild(d.createTextNode(y[1])); g.appendChild(a); }); b.appendChild(p); b.appendChild(g);
  });
  all.forEach(function (q) { q.addEventListener('toggle', function () { if (q.open) shut(q); }); });
  d.addEventListener('click', function (v) { var a = v.target.closest && v.target.closest('a'); if (a && (n && n.contains(a) || h && h.contains(a))) return shut(); if (!all.some(function (q) { return q.contains(v.target); })) shut(); });
  d.addEventListener('keydown', function (v) { if (v.key === 'Escape') shut(); });
}
// 2段目の動き（きょうになったら赤・終わったら消す・新しい一覧 /assets/js/nav-ev.js を読む）
function BAND() { var n = new Date(Date.now() + 324e5).toISOString().replace(/\D/g, '').slice(0, 12), b = document.querySelector('.nav-ev>div'); if (!b) return; [].slice.call(b.querySelectorAll('a[data-e]')).reverse().forEach(function (a) { if (a.dataset.e <= n) a.remove(); else if (a.dataset.s <= n.slice(0, 8)) { a.className = 'kyo'; a.firstChild.textContent = 'きょう'; b.insertBefore(a, b.firstChild); } }); var s = document.createElement('script'); s.async = true; s.src = '/assets/js/nav-ev.js?' + n.slice(0, 10); document.head.appendChild(s); }
const js = (f) => '(' + f.toString().replace(/^function \w+/, 'function').replace(/\n\s*/g, ' ') + ')()';

// ev の1行＝[消える時刻 12桁, 日, 名前, URL, 始まる日 8桁]
// still:1＝作り直しの門が「行が消えた」と数えないよう、サーバー側の帯は日付で変えない（終わった物を消す・きょうの印は画面の側の BAND がする）
const events = (C) => { if (C.still) return C.ev; const n = jst(), A = C.ev.filter((x) => x[0] > n), k = (x) => x[4] <= n.slice(0, 8); return [...A.filter(k), ...A.filter((x) => !k(x))]; };
function band(C, p) {
  const k = (x) => !C.still && x[4] <= jst().slice(0, 8);
  return `<nav class="nav-ev google-auto-ads-ignore google-anno-skip" data-no-auto-ads="all" aria-label="ほかの行事"><b>ほかの<br>行事</b><div>${events(C).map((x) => `<a href="${e(x[3])}" data-e="${x[0]}" data-s="${x[4]}"${k(x) ? ' class="kyo"' : ''}${x[3] === p ? ' aria-current="page"' : ''}${/^https?:/.test(x[3]) ? ' rel="nofollow noopener"' : ''}><i>${k(x) ? 'きょう' : e(x[1])}</i>${e(x[2])}</a>`).join('')}<a class="zen" href="${C.list[0]}"${C.list[0] === p ? ' aria-current="page"' : ''}>${C.list[1] || '実況の一覧'} ›</a></div></nav>`;
}
const text = (s) => s.replace(/<b aria-hidden="true">[\s\S]*?<\/b>/g, '').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
// 1段目：今あるメニューのリンクをそのまま☰の中へ（先頭はトップ）
function menu(C, p, nav) {
  const seen = new Set(), L = [];
  for (const m of nav.matchAll(/<a\b([^>]*)>([\s\S]*?)<\/a>/g)) {
    const u = (/href="([^"]*)"/.exec(m[1]) || [])[1], t = text(m[2]); if (!u || !t || seen.has(u + t)) continue; seen.add(u + t);
    const keep = [...m[1].matchAll(/\s(rel|target|lang|hreflang|data-[\w-]+|hidden)(?:="([^"]*)")?/g)].filter((x) => x[1] !== 'data-h').map((x) => ' ' + x[1] + (x[2] === undefined ? '' : `="${x[2]}"`)).join('');
    const y = C.item ? C.item(u, t, keep, m[1]) : [u, t, keep]; if (y) L.push(y);
  }
  const top = L.findIndex((x) => x[0] === '/'); const T = ['/', 'トップ', '']; if (top >= 0) L.splice(top, 1); L.unshift(T);
  for (const x of C.more || []) if (!L.some((y) => y[0] === x[0])) L.push([x[0], x[1], /^https?:/.test(x[0]) ? ' rel="nofollow noopener"' : '']);
  if (!L.some((x) => x[0] === C.list[0])) L.splice(1, 0, [C.list[0], C.list[1] || '実況の一覧', '']);
  const I = C.icon || {}, cur = L.findIndex((x) => x[0] === p);
  return `<details id="hd-m"><summary><i aria-hidden="true"></i><span>サイトの<wbr>メニュー</span></summary><nav class="hd-p" aria-label="サイトのメニュー">${L.map(([u, t, k], i) => `<a href="${u}"${k}${i === cur ? ' aria-current="page"' : ''}>${I[u] ? `<b aria-hidden="true">${I[u]}</b>` : ''}${t}</a>`).join('')}</nav></details>`;
}
const ids = (h, L) => { for (const x of L || []) if (h.includes(' id="' + x + '"')) return '#' + x; return ''; };
// ☰のボタンの名前＝そのページの見出しにある物（auto＝[[正規表現, 言葉], …] の順に2つまで）
const words = (W, h) => { const t = (h.match(/<h2[^>]*>[\s\S]*?<\/h2>/g) || []).join(' ').replace(/<[^>]+>/g, ''); return W.filter((w) => w[0].test(t)).slice(0, 2).map((w) => w[1]).join('・'); };
const OLD = /<!-- EV15:(\w+) -->[\s\S]*?<!-- \/EV15:\1 -->/g;
function apply(host, p, html) {
  if (cfg(host)?.asTop?.test(p)) p = '/';
  const C = cfg(host); if (!C || !C.header || (C.skip && C.skip.test(p)) || /http-equiv="refresh"/i.test(html.slice(0, 6000))) return html;
  let h = html.replace(/<!-- EV15:(css|bar) -->[\s\S]*?<!-- \/EV15:\1 -->/g, '');
  const m = C.header.exec(h); if (!m) return null;
  let H = m[0]; const done = /<!-- EV15:menu -->([\s\S]*?)<!-- \/EV15:menu -->/.exec(H);
  if (done) H = H.replace(done[0], () => '<!-- EV15:menu -->' + menu(C, p, done[1]) + '<!-- /EV15:menu -->');
  else { let n = (C.nav || /<nav\b[\s\S]*?<\/nav>/).exec(H); if (!n && C.nonav) { H = H.replace(/<\/header>$/, () => C.nonav + '</header>'); n = [C.nonav]; } if (!n) return null; for (const r of C.drop || []) H = H.replace(r, ''); H = H.replace(n[0], () => '<!-- EV15:menu -->' + menu(C, p, n[0]) + '<!-- /EV15:menu -->'); if (!H.includes('EV15:menu')) return null; }
  if (C.into) { const z = /<!-- EV15:menu -->[\s\S]*?<!-- \/EV15:menu -->/.exec(H)[0], y = H.replace(z, ''), i = y.indexOf(C.into); if (i < 0) return null; H = y.slice(0, i) + z + y.slice(i); }
  const x = { live: ids(h, C.liveIds), flash: ids(h, C.flashIds) }, b = BAR(C.auto ? { ...C, g: C.g.map((g) => ({ ...g, m: words(C.auto, h) || g.m })) } : C, p, x);
  const bar = `<!-- EV15:bar -->${band(C, p)}<script>${js(BAND)}</script>${b}<script>addEventListener('DOMContentLoaded',${js(MOVE).slice(0, -2)})</script><!-- /EV15:bar -->`;
  const css = `<!-- EV15:css --><link rel="stylesheet" href="/assets/css/ev15.css?v=${cssVer(C)}"><!-- /EV15:css -->`;
  const at = h.indexOf(m[0]); h = h.slice(0, at) + H + bar + h.slice(at + m[0].length);
  return h.replace('</head>', () => css + '</head>');
}
const css = (C) => fs.readFileSync(__dirname + '/base.css', 'utf8') + (C.css || '');
const strip = (h) => h.replace(OLD, '');
module.exports = { cfg, apply, BAR, MOVE, BAND, js, band, menu, events, css, strip, e };
