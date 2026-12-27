#!/usr/bin/env python3
"""空母の実況タイムライン（2026-12-27）。build.py から呼ぶ。行＝米海軍の公式ニュース（data/navy_news.json・自動）＋横須賀市の発表と記録（data/jikkyo_rows.json）＋統合幕僚監部の発表（data/js_china.json）。
日本語の見出し＝data/jikkyo_ja.json。まだ訳の無い新しい記事は「〜についての米海軍の発表」と英語の原文で出す。"""
import datetime, html, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = "https://xn--3owz62a.net"
VER = "20261227a"
NAMES = {"CVN 68": "ニミッツ", "CVN 69": "アイゼンハワー", "CVN 70": "カール・ヴィンソン", "CVN 71": "セオドア・ルーズベルト",
         "CVN 72": "エイブラハム・リンカーン", "CVN 73": "ジョージ・ワシントン", "CVN 74": "ジョン・C・ステニス", "CVN 75": "ハリー・S・トルーマン",
         "CVN 76": "ロナルド・レーガン", "CVN 77": "ジョージ・H・W・ブッシュ", "CVN 78": "ジェラルド・R・フォード", "CVN 79": "ジョン・F・ケネディ"}
def e(s): return html.escape(str(s), quote=True)
def load(n, d):
    f = os.path.join(ROOT, "data", n)
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else d
def jd(d, year=True):
    y, m, x = (int(v) for v in d.split("-"))
    return f"{y}年{m}月{x}日" if year else f"{m}月{x}日"

IC = {"in": '<path d="M12 7v13M5 13c0 4 3 7 7 7s7-3 7-7M8 10h8"/><circle cx="12" cy="4.5" r="2.2"/>',
      "out": '<path d="M3 15h16l-2.5 5h-11zM6 15V9h5V5h3v4h3v6M15 4h6m0 0-2.5-2.5M21 4l-2.5 2.5"/>',
      "news": '<path d="M5 4h14v16H5zM8 8h8M8 12h8M8 16h5"/>',
      "cn": '<circle cx="12" cy="12" r="8.5"/><path d="M12 12l5-5M12 3.5v3M12 17.5v3M3.5 12h3M17.5 12h3"/><circle cx="12" cy="12" r="1.4"/>'}
def icon(k): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{IC[k]}</svg>'

def rows():
    ja = load("jikkyo_ja.json", {})
    out = []
    for i in load("navy_news.json", {}).get("items", []):
        j = ja.get(i["link"])
        if not j and not i.get("ships"): continue
        ships = i.get("ships") or []
        if not ships:
            ships = [h for h, n in (("CVN 68", "Nimitz"), ("CVN 72", "Abraham Lincoln")) if n in i["title"]]
        label = "・".join(NAMES.get(h, h) for h in ships) or "空母打撃群の関係"
        h = j["h"] if j else f"{label}についての米海軍の発表（日本語の見出しは準備中）"
        t = i["title"]
        kind = "out" if re.search(r"depart|begins move", t, re.I) else "in" if re.search(r"arriv|return", t, re.I) else "news"
        out.append({"date": i["date"], "ships": ships, "label": label, "kind": kind, "h": h, "s": j["s"] if j else "", "en": html.unescape(t),
                    "src": ("米海軍（配信日）", i["link"]), "key": i["link"]})
    m = load("jikkyo_rows.json", {"rows": [], "sources": {}})
    for r in m["rows"]:
        out.append({"date": r["date"], "ships": [r["ship"]], "label": NAMES[r["ship"]], "kind": r["kind"], "h": r["h"], "s": r["s"], "en": "",
                    "src": tuple(m["sources"][r["src"]]), "key": r["date"] + r["src"]})
    for i in load("js_china.json", {}).get("items", []):
        if i["date"] < "2025-04-01": continue
        cs = i.get("carriers") or []
        t = re.sub(r"^\d{4}年\d{2}月\d{2}日公表", "", i["title"])
        g = re.search(r"（(.*)[）)]\s*$", t)
        t = g.group(1) if g else t
        out.append({"date": i["date"], "ships": ["CN"], "label": "中国の空母" + "・".join(cs), "kind": "cn", "h": t.replace("／", "・"),
                    "s": "防衛省・統合幕僚監部が公表した、中国海軍の艦艇の動きです。くわしい日時と海域は公式の資料にあります。", "en": "",
                    "src": ("防衛省・統合幕僚監部の発表（公表日）", i["url"]), "key": i["url"]})
    out.sort(key=lambda r: r["date"], reverse=True)
    return dedupe(out)

def dedupe(out):
    """同じ出来事を1行にする：同じ英語の題の配信し直し・横須賀市の行と同じ入出港の米海軍の発表"""
    day = lambda r: datetime.date.fromisoformat(r["date"]).toordinal()
    city = [r for r in out if not r["en"] and "CN" not in r["ships"]]
    seen, keep = [], []
    for r in out:
        if r["en"]:
            if any(x["en"].lower() == r["en"].lower() and abs(day(x) - day(r)) <= 5 for x in seen): continue
            seen.append(r)
            c = next((x for x in city if x["kind"] == r["kind"] and r["kind"] in ("in", "out") and set(x["ships"]) & set(r["ships"])
                      and "横須賀" in x["h"] and "Yokosuka" in r["en"] and abs(day(x) - day(r)) <= 4), None)
            if c:
                c["more"] = r["src"]; continue
        keep.append(r)
    return keep

def pick(R, url):
    if url == "/us/gw/": return [r for r in R if "CVN 73" in r["ships"]]
    if url == "/us/": return [r for r in R if "CN" not in r["ships"]]
    if url == "/cn/": return [r for r in R if "CN" in r["ships"]]
    return R

def assign_photos(R):
    P = load("jikkyo_photos.json", [])
    words = {"CVN 73": "ジョージ・ワシントン", "CVN 72": "リンカーン", "CVN 71": "ルーズベルト", "CVN 68": "ニミッツ", "CVN 78": "フォード"}
    used = set(); got = {}
    def take(key):
        for p in P:
            if p["src"] not in used and key in p["alt"]:
                used.add(p["src"]); return p
    for r in R:
        p = None
        if "CN" in r["ships"]:
            # 写真の艦と行の艦をそろえる（002型＝山東）。合う写真が無ければ付けない
            for n, keys in (("福建", ("福建",)), ("山東", ("山東", "002型")), ("遼寧", ("遼寧",))):
                if n in r["label"] + r["h"]:
                    p = next((q for k in keys for q in [take(k)] if q), None)
                    if p: break
        else:
            for s in r["ships"]:
                if s in words:
                    p = take(words[s])
                    if p: break
        if p: got[r["key"]] = p
    return got

def li(r, PH, url):
    inner = ("/cn/", "中国の空母のページ") if "CN" in r["ships"] else ("/us/gw/", "ジョージ・ワシントンのページ") if "CVN 73" in r["ships"] else ("/us/", "米空母の一覧")
    if inner[0] == url: inner = ("/jikkyo/", "実況タイムラインの全部") if url != "/jikkyo/" else ("/us/gw/", "艦のくわしいページ")
    p = PH.get(r["key"])
    fig = (f'<figure class="jk-ph"><img src="{e(p["src"])}" alt="{e(p["alt"])}" loading="lazy" decoding="async"><figcaption>資料写真：{e(p["alt"])}　{e(p["author"])}／<a href="{e(p["page"])}" rel="noopener" target="_blank">Wikimedia Commons</a>（{e(p["license"])}）</figcaption></figure>') if p else ""
    en = f'<p class="jkc-en" lang="en">原文：{e(r["en"])}</p>' if r["en"] else ""
    s = f'<p>{e(r["s"])}</p>' if r["s"] else ""
    more = f'<a class="jkc-u" href="{e(r["more"][1])}" target="_blank" rel="noopener">公式：{e(r["more"][0])}</a>' if r.get("more") else ""
    return (f'<li class="jkc-row k-{r["kind"]}"><div class="jkc-d"><span class="jkc-i">{icon(r["kind"])}</span><time datetime="{r["date"]}">{jd(r["date"])}</time><span class="jkc-s">{e(r["label"])}</span></div>'
            f'<h3>{e(r["h"])}</h3>{s}{en}{fig}<p class="jkc-l"><a class="jkc-u" href="{e(r["src"][1])}" target="_blank" rel="noopener">公式：{e(r["src"][0])}</a>{more}'
            f'<a class="jkc-in" href="{inner[0]}">{inner[1]} ›</a></p></li>')

def log(R, PH, url, show=10):
    head = "".join(li(r, PH, url) for r in R[:show])
    rest = R[show:]
    more = f'<details class="jkc-more"><summary>これより前の行を見る（{len(rest)}行）</summary><ol class="jkc-log">{"".join(li(r, PH, url) for r in rest)}</ol></details>' if rest else ""
    return f'<ol class="jkc-log" data-jk="kubo">{head}</ol>{more}'

def nowbox(R, sel=None, sid="jk-now"):
    lines = []
    for n in load("jikkyo_now.json", []):
        if sel and n["ship"] not in sel: continue
        url = n.get("url", "")
        if n.get("match"):
            url = next((r["src"][1] for r in R if n["match"] in r["key"]), url)
        newer = next((r for r in R if n["ship"] in r["ships"] and r["date"] > n["seen"]), None)
        more = f'<small>このあとの発表（{jd(newer["date"], False)}）：<a href="{e(newer["src"][1])}" target="_blank" rel="noopener">{e(newer["h"])}</a></small>' if newer else ""
        lines.append(f'<li><b>{e(n["name"])}<i>{e(n["ship"])}</i></b><span>{e(n["place"])}</span><em>{jd(n["date"])}{"の配信" if n.get("note") else ""}・<a href="{e(url)}" target="_blank" rel="noopener">{e(n["by"])}の公式</a></em>{more}</li>')
    if not sel or "CN" in sel:
        for name, key in (("遼寧（中国）", "遼寧"), ("山東（中国）", "山東"), ("福建（中国）", "福建")):
            r = next((r for r in R if "CN" in r["ships"] and key in r["label"]), None)
            if r: lines.append(f'<li class="cn"><b>{name}</b><span>{e(r["h"])}</span><em>{jd(r["date"])}公表・<a href="{e(r["src"][1])}" target="_blank" rel="noopener">防衛省・統合幕僚監部の発表</a></em></li>')
    if not lines: return ""
    other = "" if sel else '<p class="jkc-note">アイゼンハワー、カール・ヴィンソン、ステニス、レーガン、フォード、ケネディは、このサイトが取り込んだ発表に、いまの場所が分かるものがありません。</p>'
    return (f'<section class="jkc-box jkc-now" id="{sid}"><h2>空母はいまどこ？ 公式が最後に発表した場所</h2>'
            f'<p><strong>空母の今の正確な位置は、公開されていません。</strong>下は、公式の発表にある「最後に分かっている場所と日付」です。今もそこにいるとはかぎりません。</p><ul>{"".join(lines)}</ul>{other}</section>')

def top(url="/"):
    R = rows(); PH = assign_photos(pick(R, url))
    if url == "/":
        return (nowbox(R) + f'<section class="jkc-box" id="jk-log"><h2>空母の実況タイムライン（公式発表）</h2><p>米海軍・横須賀市・防衛省の発表を、新しい順に1行ずつ。日付は発表や出来事の日です。</p>{log(R[:10], PH, url)}'
                f'<p class="jkc-go"><a href="/jikkyo/">実況タイムラインを全部見る（{len(R)}行） ›</a></p></section>')
    S = pick(R, url)
    title = {"/us/gw/": "ジョージ・ワシントンの実況タイムライン", "/us/": "米空母の実況タイムライン", "/cn/": "中国の空母の実況タイムライン"}[url]
    sel = {"/us/gw/": {"CVN 73"}, "/cn/": {"CN"}}.get(url)
    if url == "/us/": sel = {n["ship"] for n in load("jikkyo_now.json", [])}
    return (nowbox(R, sel) + f'<section class="jkc-box" id="jk-log"><h2>{title}</h2>{log(S, PH, url)}<p class="jkc-go"><a href="/jikkyo/">全部の実況タイムラインへ ›</a></p></section>')

QA = [("横須賀を拠点にしている米空母はどれ？", "ジョージ・ワシントン（CVN 73）です。米海軍で唯一の前方展開空母です。", "/us/gw/"),
      ("米海軍の原子力空母は何隻？", "このサイトの早見表では11隻です。ニミッツ級10隻と、フォード級のジェラルド・R・フォードです。", "/us/"),
      ("ジョージ・ワシントンが2回目に横須賀へ配備されたのはいつ？", "2024年11月22日です。", "/us/gw/"),
      ("ニミッツ級空母の全長はどのくらい？", "米海軍の事実資料では1,092フィート（332.85メートル）です。", "/us/gw/"),
      ("ニミッツ級の動力は？", "原子炉2基で、4つの軸を回します。", "/us/gw/"),
      ("中国の空母は何隻？", "遼寧・山東・福建の3隻です。", "/cn/"),
      ("福建を海上自衛隊が初めて確認したのはいつ？", "2025年9月11日です。", "/cn/"),
      ("CVNの番号とは？", "米空母の艦番号です。ジョージ・ワシントンはCVN 73です。", "/us/")]

def today_q():
    n = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)
    k = n.date().toordinal() % len(QA)
    items = "".join(f'<div class="jkc-q"{"" if i == k else " hidden"}><p class="q">{e(q)}</p><details><summary>答えを見る</summary><p>{e(a)} <a class="jkc-in" href="{u}">くわしく ›</a></p></details></div>' for i, (q, a, u) in enumerate(QA))
    js = "<script>(function(){var b=document.querySelectorAll('.jkc-q'),d=Math.floor((Date.now()+324e5)/864e5)+719163,k=d%b.length;for(var i=0;i<b.length;i++)b[i].hidden=i!==k})()</script>"
    return f'<section class="jkc-box" id="today-q"><h2>今日の質問</h2>{items}{js}</section>'

def monthly(R):
    M = {}
    for r in R: M.setdefault(r["date"][:7], []).append(r)
    out = []
    for n, (m, L) in enumerate(sorted(M.items(), reverse=True)):
        y, mm = m.split("-")
        cn = sum(1 for r in L if "CN" in r["ships"])
        main = "".join(f"<li>{jd(r['date'], False)}　{e(r['h'])}</li>" for r in L[:5])
        out.append(f'<details{" open" if n == 0 else ""}><summary>{y}年{int(mm)}月のまとめ（{len(L)}行・米空母{len(L) - cn}／中国{cn}）</summary><ul>{main}</ul></details>')
    return f'<section class="jkc-box" id="tsuki-matome"><h2>月のまとめ</h2>{"".join(out)}</section>'

GUIDE = '''<section class="jkc-box" id="jk-mikata"><h2>この実況の見かた</h2>
<p>このページは、空母について公の機関が出した発表を、日付の新しい順に1行ずつならべたものです。元にしているのは3つです。1つ目は米海軍の公式サイト（navy.mil）のニュースのうち空母に関係するもので、6時間ごとに自動で取り込みます。2つ目は横須賀市の報道発表と、市がまとめている空母の寄港の記録です。3つ目は中国の空母について防衛省・統合幕僚監部が出した発表で、このサイトの中国の空母のページに載せているものです。</p>
<p>行の日付は、2通りあります。米海軍の記事は<strong>配信日</strong>、防衛省の発表は<strong>公表日</strong>、横須賀市の行は<strong>入港や出港があった日</strong>です。米海軍の記事は、出来事の数日あとに配信されることがあります。たとえば、ジョージ・ワシントンが横須賀に戻ったのは12月12日ですが、米海軍の記事の配信日は12月15日です。行を読むときは、この違いに気をつけてください。</p>
<p>「現在地」を知りたい人が多いのですが、空母の今の正確な位置は公開されていません。このサイトは、予想や航路の推測を書きません。分かるのは、公式の発表にある「いつ、どこの港に着いた」「いつ、どこを出た」までです。発表がない期間は、どこにいるかは分からない、というのが正しい答えです。</p></section>
<section class="jkc-box" id="jk-kotoba"><h2>実況に出てくることば</h2><dl>
<dt>空母打撃群</dt><dd>空母と艦載機の部隊に、巡洋艦や駆逐艦などが加わったまとまりです。</dd>
<dt>前方展開</dt><dd>本国から離れた国の港を拠点にして活動することです。横須賀のジョージ・ワシントンがこの形です。</dd>
<dt>母港</dt><dd>艦がふだん拠点にする港です。2026年にはエイブラハム・リンカーンの母港がサンディエゴからブレマートンへ変わりました。</dd>
<dt>DPIA（入渠整備）</dt><dd>艦をドックに入れて行う、計画された整備です。</dd>
<dt>RCOH</dt><dd>原子炉の燃料交換を含む大きな改修です。空母の寿命のなかほどで行います。2026年の秋に、ハリー・S・トルーマンがこの改修のためにニューポート・ニューズ造船所へ向かいました。</dd>
<dt>CVN</dt><dd>原子力空母を表す記号で、うしろの数字が艦番号です。</dd></dl></section>
<section class="jkc-box" id="jk-goro"><h2>横須賀の空母を追いかけるには</h2>
<p>日本にいていちばん分かりやすいのは、横須賀市の発表です。原子力空母が横須賀港に入ったり出たりすると、市は日付と時刻を報道発表で知らせます。市の記録によると、ジョージ・ワシントンは2024年11月22日に横須賀へ着いたあと、2025年5月まで185日間とどまりました。その後も出港と帰港をくり返し、2025年12月11日から2026年5月10日までの長い寄港のあと、5月17日から23日の短い寄港をはさんで、12月12日に約7か月の展開を終えて戻りました。毎年の動きは同じではないので、次の出港の時期はここからは決められません。出港や入港があれば、このタイムラインに行を足します。</p></section>'''

def page():
    R = rows(); PH = assign_photos(R)
    title = "空母の実況タイムライン｜アメリカ空母はいまどこ？現在地の公式発表"
    desc = "アメリカ空母はいまどこ？米海軍・横須賀市・防衛省の公式発表を日付順に1行ずつ。ジョージ・ワシントンなど艦ごとの「最後に発表された場所と日付」、月のまとめ、RSS。今の正確な位置は公開されていません。"
    upd = max(R[0]["date"], "2026-12-27")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "空母.net", "item": DOMAIN + "/"}, {"@type": "ListItem", "position": 2, "name": "実況タイムライン", "item": DOMAIN + "/jikkyo/"}]},
        {"@type": "CollectionPage", "@id": DOMAIN + "/jikkyo/#webpage", "url": DOMAIN + "/jikkyo/", "name": title, "description": desc, "inLanguage": "ja", "dateModified": upd},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": r["h"]} for i, r in enumerate(R[:10])]}]}
    main = ('<section class="jkc-hero"><img src="/assets/hero.webp?v=1127" width="1344" height="752" alt="ちんあなご編集部のキャラクター" fetchpriority="high">'
            '<div><h1>空母の実況タイムライン</h1><p>アメリカ空母はいまどこ？ 公式の発表だけを、日付順に。</p>'
            '<p class="jkc-btn"><a href="#jk-now">速報：いまどこ？</a><a href="#jk-log">実況：タイムライン</a><a href="#tsuki-matome">月のまとめ</a><a href="/jikkyo/feed.xml">RSS</a></p></div></section>'
            + nowbox(R) + f'<section class="jkc-box" id="jk-log"><h2>実況タイムライン（全{len(R)}行）</h2>{log(R, PH, "/jikkyo/")}</section>' + today_q() + monthly(R) + GUIDE)
    return title, desc, ld, main

def feed():
    R = rows()[:40]
    it = "".join(f'<item><title>{e(r["h"])}</title><link>{DOMAIN}/jikkyo/#jk-log</link><guid isPermaLink="false">{e(r["date"] + "|" + r["key"])}</guid>'
                 f'<pubDate>{datetime.datetime.strptime(r["date"], "%Y-%m-%d").strftime("%a, %d %b %Y")} 00:00:00 +0900</pubDate><description>{e(r["label"] + "　" + r["s"] + "　出典：" + r["src"][0])}</description></item>' for r in R)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>空母の実況タイムライン｜空母.net</title>'
            f'<link>{DOMAIN}/jikkyo/</link><description>米海軍・横須賀市・防衛省の公式発表</description><language>ja</language>{it}</channel></rss>\n')

HEAD = f'<link rel="stylesheet" href="/assets/jikkyo.css?v={VER}"><link rel="alternate" type="application/rss+xml" title="空母の実況タイムライン" href="/jikkyo/feed.xml">'

def flags_tags():
    # 投票・コメント・通知は、プライバシーポリシーの文の OK が出るまで出さない（data/jikkyo_flags.json）。受け口（PHP）を上げてから true にする
    f = load("jikkyo_flags.json", {})
    out = ""
    if f.get("comments") or f.get("vote"): out += '<script src="/comments.php?a=js&amp;ev=%2F" defer></script>'
    if f.get("push"): out += '<script src="/jikkyo/push.js" defer></script>'
    return out
