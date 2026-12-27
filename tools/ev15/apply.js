// EV15（3段ヘッダーと行事のメニュー）を、作り直した全ページに付ける（build.py の最後）。元＝PC の D:/claudecode-work/evmenu/gen（core.js・base.css・hdr.js・sites/）
'use strict';
const fs = require('fs'), path = require('path'), K = require('./core.js');
const ROOT = path.resolve(__dirname, '..', '..'), host = 'xn--3owz62a.net', C = K.cfg(host);
const RUN=`(function(L){var b=document.querySelector('.nav-ev>div');if(!b)return;var c=document.createElement('style');c.textContent='@media(min-width:761px){.nav-ev>div>a[data-e]:nth-of-type(n+13){display:none}}';document.head.appendChild(c);var n=new Date(Date.now()+324e5).toISOString().replace(/\\D/g,'').slice(0,12),A=L.filter(function(x){return x[0]>n}),k=function(x){return x[4]<=n.slice(0,8)};A=A.filter(k).concat(A.filter(function(x){return!k(x)}));var z=b.querySelector('.zen'),o=[].map.call(b.querySelectorAll('a[data-e]'),function(a){return a.getAttribute('href')+a.className}).join(),w=A.map(function(x){return x[3]+(k(x)?'kyo':'')}).join();if(o===w)return;[].slice.call(b.querySelectorAll('a[data-e]')).forEach(function(a){a.remove()});A.forEach(function(x){var a=document.createElement('a'),i=document.createElement('i');a.href=x[3];a.dataset.e=x[0];a.dataset.s=x[4];if(k(x))a.className='kyo';i.textContent=k(x)?'きょう':x[1];a.appendChild(i);a.appendChild(document.createTextNode(x[2]));if(/^https?:/.test(x[3]))a.rel='nofollow noopener';if(x[3]===location.pathname)a.setAttribute('aria-current','page');b.insertBefore(a,z)})})`;
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((x) => x.isDirectory() ? (/^(\.git|tools|data|assets)$/.test(x.name) ? [] : walk(path.join(d, x.name))) : x.name === 'index.html' ? [path.join(d, x.name)] : []);
let n = 0;
for (const f of walk(ROOT)) {
  const p = '/' + path.relative(ROOT, f).split(path.sep).join('/').replace(/index\.html$/, ''), a = fs.readFileSync(f, 'utf8'), b = K.apply(host, p, a);
  if (b === null) { console.error('EV15 形が違う ' + p); process.exitCode = 1; continue; }
  if (b !== a) { fs.writeFileSync(f, b); n++; }
}
fs.mkdirSync(path.join(ROOT, 'assets/css'), { recursive: true }); fs.mkdirSync(path.join(ROOT, 'assets/js'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'assets/css/ev15.css'), K.css(C));
fs.writeFileSync(path.join(ROOT, 'assets/js/nav-ev.js'), RUN + '(' + JSON.stringify(C.ev) + ');\n');
console.log('EV15', n);
