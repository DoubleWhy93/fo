"""Render content/amtj-easy/*.json (+ sutra excerpts from content/amtj/PLAN.json) to site/amtj-easy/*.html.
Usage: python -I scripts/build_amtj_easy_site.py"""
import glob, html, json, os, re, sys
import opencc
sys.path.insert(0, 'scripts')
import site_common

sys.stdout.reconfigure(encoding="utf-8")
S = opencc.OpenCC("t2s").convert
MAN = {e["id"]: e for e in json.load(open("kb/manifest.json", encoding="utf8"))}
CLS = {e["id"]: e for e in json.load(open("kb/classics.json", encoding="utf8"))}   # CBETA 经典与注疏
PLAN = json.load(open("content/amtj/PLAN.json", encoding="utf8"))["pages"]
OUT = "site/amtj-easy"
H = html.escape

CSS = """:root{--bg:#fffaf1;--fg:#2a2520;--mute:#7b6f62;--acc:#b0542a;--card:#fff;--line:#eadfce;--soft:#fbeedb;--sutra:#eef4e6;--think:#e8f0f8}
@media (prefers-color-scheme:dark){:root{--bg:#1c1916;--fg:#efe8dc;--mute:#a99d8d;--acc:#f0a678;--card:#26221e;--line:#3b342c;--soft:#2c2620;--sutra:#222a20;--think:#202a34}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:19px/1.9 "Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:40rem;margin:0 auto;padding:1.6rem 1.1rem 4rem}
nav.top{font-size:.88rem;color:var(--mute);display:flex;justify-content:space-between;gap:1rem}a{color:var(--acc)}
h1{font-size:1.7rem;line-height:1.4;margin:.6em 0 .3em}.hook{font-size:1.15rem;color:var(--fg);margin:.2em 0 1.2em}
h2{font-size:1.1rem;margin:2.2em 0 .6em;color:var(--acc);letter-spacing:.04em}
h3{font-size:1rem;margin:1.6em 0 .4em}
.sutra{background:var(--sutra);border:1px solid var(--line);border-radius:12px;padding:.8rem 1.1rem;margin:1rem 0}
.sutra .cap{font-size:.78rem;color:var(--mute);margin:0 0 .3rem}.sutra p{margin:.4em 0;font-size:1rem;line-height:1.85}
.surface{border-left:4px solid var(--line);padding:.2rem 1rem;margin:1rem 0;color:var(--fg)}
.surface .lab{display:block;font-size:.78rem;color:var(--mute);letter-spacing:.06em}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:.8rem 1.1rem;margin:.9rem 0}
.card b{display:block;color:var(--acc);font-size:1.02rem;margin-bottom:.1rem}.card p{margin:.2rem 0}
details{margin-top:.5rem;font-size:.9rem;color:var(--mute)}summary{cursor:pointer}
q.orig{quotes:"「" "」";font-style:normal;display:block;margin:.3rem 0;padding:.4rem .7rem;background:var(--soft);border-radius:8px;color:var(--fg);line-height:1.7}
.src{font-size:.75rem;color:var(--mute)}
.story{background:var(--soft);border-radius:14px;padding:.9rem 1.2rem;margin:1rem 0}.story b{color:var(--acc)}
.think{background:var(--think);border-radius:14px;padding:.8rem 1.2rem;margin:1rem 0}.think li{margin:.5rem 0}
.pause{background:var(--think);border-radius:10px;padding:.5rem .9rem;margin:1rem 0;font-size:.95rem}
.mis .w{color:var(--mute);margin:.1rem 0}.mis .r{margin:.2rem 0}
.take{font-size:1.2rem;font-weight:600;text-align:center;margin:2.2rem 0 1rem;line-height:1.6}
.unsure{font-size:.9rem;color:var(--mute);border-top:1px dashed var(--line);margin-top:2rem;padding-top:.6rem}
.cov{border:1px dashed var(--acc);border-radius:10px;padding:.5rem .9rem;margin:1rem 0;font-size:.9rem}
.pager{display:flex;justify-content:space-between;gap:1rem;margin-top:2.5rem;padding-top:1rem;border-top:1px solid var(--line);font-size:.95rem}
.more{font-size:.9rem;margin-top:1.5rem}
ol.toc{list-style:none;padding:0}ol.toc li{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:.7rem 1rem;margin:.8rem 0}
ol.toc .h{display:block;font-size:.9rem;color:var(--mute);margin-top:.15rem;line-height:1.6}
.note{font-size:.8rem;color:var(--mute);margin-top:2rem}
.jz{border:1px solid var(--acc);border-left:5px solid var(--acc);border-radius:10px;padding:.6rem 1rem;margin:1rem 0;font-size:.95rem;background:var(--card)}
.jz b{color:var(--acc)}.jz p{margin:.3rem 0}.jz .w{color:var(--mute)}.jz .src{display:block}
.who{display:inline-block;font-size:.75rem;color:var(--mute);border:1px solid var(--line);border-radius:999px;padding:0 .6rem;margin:0 0 .4rem;letter-spacing:.04em}
.trad{background:var(--sutra);border-radius:14px;padding:.4rem 1.2rem .8rem;margin:1rem 0}
.mine{border-left:4px solid var(--think);padding:.1rem 1rem;margin:1rem 0}
table.cmp{width:100%;border-collapse:collapse;font-size:.92rem;line-height:1.6;margin:.8rem 0}
table.cmp th,table.cmp td{border-bottom:1px solid var(--line);padding:.45rem .4rem;text-align:left;vertical-align:top}
table.cmp th{color:var(--mute);font-weight:600}table.cmp td:first-child{color:var(--acc);white-space:nowrap}
.grade{display:inline-block;min-width:1.8em;text-align:center;border-radius:6px;padding:0 .35rem;margin-right:.4rem;font-weight:700;color:#fff}
.g强{background:#4f7a3a}.g中{background:#b08a2a}.g弱{background:#a8473a}
.jzbar{border:1px dashed var(--acc);border-radius:10px;padding:.45rem .9rem;margin:1rem 0;font-size:.88rem;color:var(--mute)}
"""

COVER = {"lecture": "", "partial": "讲稿只部分涉及这一段", "qa": "讲稿没有直接讲到这一段，下面的说明来自答疑与其他讲次", "none": "知识库里暂时没有对这一段的讲解"}


URL = site_common.page_map()[0]
UP = "../"   # path from a page to the site root (build_hy_duidu sets ../../)


def src_link(sid):
    """source label, linked to that page's digest on this site when there is one"""
    if sid in CLS:
        e = CLS[sid]
        return f'<a href="{H(e["url"])}">{H(e["author"].split(" ")[1] if " " in e["author"] else e["author"])}《{H(e["title"])}》</a>'
    return f'<a href="{UP}{URL[sid]}">{H(label(sid))}</a>' if sid in URL else H(label(sid))


def label(sid):
    e = MAN[sid]
    parts = sid.split("/")
    t = re.sub(r"[《》]", "", S(e.get("title") or sid))
    if parts[1] == "amtj":
        m = re.search(r"第(.)讲", t)
        return "阿弥陀经大义·" + (f"第{m.group(1)}讲" if m else "目录")
    names = {"huayan28": "二十八讲", "huayan70": "七十讲", "shixin": "十信位", "swxf": "行法"}
    if parts[1] in names:
        return f"{names[parts[1]]}·{t[:14]}"
    if parts[1].startswith("dayi"):
        return "答疑·" + t[:14]
    return t[:18]


def quotes_html(qs, label="看讲者原话"):
    if not qs:
        return ""
    if all(q["src"] in CLS for q in qs):
        label = "看原文"
    elif any(q["src"] in CLS for q in qs):
        label = "看原文与讲者原话"
    items = "".join(f'<q class="orig">{H(S(q["q"]))}<span class="src">　—— {src_link(q["src"])}</span></q>' for q in qs)
    return f"<details><summary>{label}</summary>{items}</details>"


def shell(title, body):
    return (f'<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{H(title)} · {site_common.SITE}</title><style>{CSS}{site_common.BAR_CSS}</style></head><body>{site_common.bar(1, '阿弥陀经')}<main>{S(body)}</main></body></html>")


def notes_html(ns):
    """编者校注：整理者对照经文、梵本、其他译本所加的更正或补充，与讲者原话分开显示"""
    return "".join(f'<div class="jz"><b>📝 编者校注 · {H(n["level"])}</b><p class="w">讲者说：{H(n["said"])}</p>'
                   f'<p>{H(n["note"])}</p><span class="src">依据：{H(n["basis"])}</span></div>' for n in ns)


def more_html(m):
    """注疏段下面可选的“慢慢拆开看”：把一段浓缩的注疏用大白话、比方展开讲；rows 是可选的小对照表（首行为表头）"""
    if not m:
        return ""
    ps = "".join(f"<p>{H(t)}</p>" for t in m["paras"])
    tb = ""
    if m.get("rows"):
        head, *body = m["rows"]
        tb = ('<table class="cmp"><tr>' + "".join(f"<th>{H(c)}</th>" for c in head) + "</tr>"
              + "".join("<tr>" + "".join(f"<td>{H(c)}</td>" for c in r) + "</tr>" for r in body) + "</table>")
    after = "".join(f"<p>{H(t)}</p>" for t in m.get("after", []))
    return f'<div class="story"><b>🔍 {H(m["title"])}</b>{ps}{tb}{after}</div>'


def paras_html(ps):
    return "".join(f"<p>{H(p['t'])}</p>{quotes_html(p.get('quotes'))}{more_html(p.get('more'))}" for p in ps)


def body_duidu(d, p, prev, nxt):
    cap = "".join(f"<p>{H(S(e['text']))}</p>" for e in p["sutra_excerpts"])
    terms = "".join(f'<div class="card"><b>{H(t["term"])}</b><p>{H(t["plain"])}</p>{quotes_html(t.get("quotes"))}</div>' for t in d["terms"])
    trad = f'<div class="trad"><span class="who">历代注疏 · 蕅益、莲池、善导等</span>{paras_html(d["trad"]["paras"])}</div>'
    secs = ""
    for n, s in enumerate(d["sections"], 1):
        ex = ""
        if s.get("example"):
            e = s["example"]
            ex = f'<div class="story"><b>🌱 {H(e["title"])}</b><p>{H(e["text"])}</p>{quotes_html(e.get("quotes"))}</div>'
        jz = notes_html([x for x in d.get("notes", []) if x["sec"] == n])
        secs += f'<h3>{n}. {H(s["head"])}</h3>{paras_html(s["paras"])}{ex}{jz}'
    c = d["compare"]
    rows = "".join(f'<tr><td>{H(r["aspect"])}</td><td>{H(r["trad"])}</td><td>{H(r["lecturer"])}</td></tr>' for r in c["rows"])
    cmp_ = (f'<div class="mine"><span class="who">下面是整理者的看法，不是讲者说的</span>'
            f'<table class="cmp"><tr><th></th><th>注疏</th><th>讲者</th></tr>{rows}</table>{paras_html(c["paras"])}</div>')
    gr = "".join(f'<div class="card"><p><span class="grade g{H(g["grade"])}">{H(g["grade"])}</span>{H(g["claim"])}</p>'
                 f'<p>{H(g["why"])}</p>{quotes_html(g.get("quotes"))}</div>' for g in d["grades"])
    jzbar = ""
    if d.get("notes"):
        jzbar = (f'<div class="jzbar">本页有 {len(d["notes"])} 条 📝 编者校注：是整理者对照经文、梵本和其他译本加的更正，'
                 '不是讲者原话，放在相关小节的末尾。</div>')
    uns = ""
    if d.get("unsure"):
        uns = '<div class="unsure"><b>还没定论：</b><ul>' + "".join(f"<li>{H(x)}</li>" for x in d["unsure"]) + "</ul></div>"
    pager = ('<div class="pager"><span>' + (f'<a href="{prev["slug"]}.html">← 上一段</a>' if prev else "") + "</span><span>" +
             (f'<a href="{nxt["slug"]}.html">下一段 →</a>' if nxt else "") + "</span></div>")
    ol_ = ""
    if d.get("one_liner"):
        o = d["one_liner"]
        ol_ = (f'<div class="card"><b>💬 一句话大白话对照</b>'
               f'<p><b>注家：</b>{H(o["trad"])}</p>'
               f'<p><b>讲者：</b>{H(o["lecturer"])}</p></div>')
    return (f'<nav class="top"><a href="../amituo.html">阿弥陀经</a> · <a href="index.html">《阿弥陀经》轻松读</a> · <a href="terms.html">术语白话解</a><span>{p["order"]} / {len(PLAN)}</span></nav>'
            f'<h1>{H(d["title"])}</h1><p class="hook">{H(d["hook"])}</p>'
            f'<div class="sutra"><p class="cap">经文 · 鸠摩罗什译</p>{cap}</div>'
            f'<div class="surface"><span class="lab">字面意思（整理者的白话）</span>{H(d["surface"])}</div>'
            f'{ol_}{jzbar}<h2>🔑 先搞懂几个词</h2>{terms}'
            f'<h2>📜 古来的注家怎么读</h2>{trad}'
            f'<h2>🎙 讲者怎么读</h2>{secs}'
            f'<h2>⚖️ 两边到底差在哪</h2>{cmp_}'
            f'<h2>📏 讲者这几个说法，站不站得住</h2><p class="who">整理者打的分：强＝经文、注疏里能直接找到；中＝有点影子，但推得远了；弱＝基本是讲者自己加的</p>{gr}'
            f'<p class="take">✨ {H(d["takeaway"])}</p>{uns}'
            f'<p class="more"><a href="../amtj/{p["slug"]}.html">只看讲者的完整讲解（含全部原文引用）→</a></p>{pager}'
            '<p class="note">“讲者”指《佛说阿弥陀经大义》的讲者；注疏原文取自 CBETA，点“看原文”可回查。“两边到底差在哪”和打分是整理者的看法。</p>')


def build():
    os.makedirs(OUT, exist_ok=True)
    pages = {}
    for f in sorted(glob.glob("content/amtj-easy/[0-9]*.json")):
        d = json.load(open(f, encoding="utf8"))
        if "sections" in d:   # rich format only
            pages[d["slug"]] = d
    order = [p for p in PLAN if p["slug"] in pages]
    for i, p in enumerate(order):
        d = pages[p["slug"]]
        prev = order[i - 1] if i else None
        nxt = order[i + 1] if i + 1 < len(order) else None
        if d.get("format") == "duidu":
            open(f"{OUT}/{p['slug']}.html", "w", encoding="utf8").write(shell(f"{d['title']} · 阿弥陀经轻松读", site_common.link_terms(body_duidu(d, p, prev, nxt), "terms.html")))
            continue
        cap = "".join(f"<p>{H(S(e['text']))}</p>" for e in p["sutra_excerpts"])
        terms = "".join(f'<div class="card"><b>{H(t["term"])}</b><p>{H(t["plain"])}</p>{quotes_html(t.get("quotes"))}</div>' for t in d["terms"])
        secs = ""
        for n, s in enumerate(d["sections"], 1):
            ex = ""
            if s.get("example"):
                e = s["example"]
                ex = f'<div class="story"><b>🌱 {H(e["title"])}</b><p>{H(e["text"])}</p>{quotes_html(e.get("quotes"))}</div>'
            pause = ""  # 段中的“想一想”小问题也不再显示（同上）
            jz = notes_html([x for x in d.get("notes", []) if x["sec"] == n])
            secs += f'<h2>{n}. {H(s["head"])}</h2>{paras_html(s["paras"])}{ex}{pause}{jz}'
        mis = "".join(f'<div class="card mis"><p class="w">❌ 容易这样想：{H(m["wrong"])}</p><p class="r">✅ {H(m["right"])}</p>{quotes_html(m.get("quotes"))}</div>' for m in d["misreadings"])
        think = ""  # 想一想 不再显示（用户反馈：读起来像说教）；数据保留在 JSON 里
        cov = ""
        if d["coverage"] != "lecture":
            cov = f'<div class="cov"><b>{H(COVER[d["coverage"]])}。</b>{H(d.get("coverage_note", ""))}</div>'
        jzbar = ""
        if d.get("notes"):
            jzbar = (f'<div class="jzbar">本页有 {len(d["notes"])} 条 📝 编者校注：是整理者对照经文、梵本和其他译本加的更正或补充，'
                     '不是讲者原话，放在相关小节的末尾。</div>')
        uns = ""
        if d.get("unsure"):
            uns = '<div class="unsure"><b>还没定论：</b><ul>' + "".join(f"<li>{H(x)}</li>" for x in d["unsure"]) + "</ul></div>"
        pager = ('<div class="pager"><span>' + (f'<a href="{prev["slug"]}.html">← 上一段</a>' if prev else "") + "</span><span>" +
                 (f'<a href="{nxt["slug"]}.html">下一段 →</a>' if nxt else "") + "</span></div>")
        body = (f'<nav class="top"><a href="../amituo.html">阿弥陀经</a> · <a href="index.html">《阿弥陀经》轻松读</a> · <a href="terms.html">术语白话解</a><span>{p["order"]} / {len(PLAN)}</span></nav>'
                f'<h1>{H(d["title"])}</h1><p class="hook">{H(d["hook"])}</p>'
                f'<div class="sutra"><p class="cap">经文 · 鸠摩罗什译</p>{cap}</div>'
                f'<div class="surface"><span class="lab">字面意思（整理者的白话，不是讲者原话）</span>{H(d["surface"])}</div>'
                f'{cov}{jzbar}<h2>🔑 先搞懂几个词</h2>{terms}{secs}'
                f'<h2>⚠️ 容易读偏的地方</h2>{mis}{think}'
                f'<p class="take">✨ {H(d["takeaway"])}</p>{uns}'
                f'<p class="more"><a href="../amtj/{p["slug"]}.html">想看更完整的讲解（含全部原文引用）→</a></p>{pager}'
                '<p class="note">本页是对讲稿的白话整理，“讲者”指《佛说阿弥陀经大义》的讲者；所有“看讲者原话”都可回查原稿。</p>')
        open(f"{OUT}/{p['slug']}.html", "w", encoding="utf8").write(shell(f"{d['title']} · 阿弥陀经轻松读", site_common.link_terms(body, "terms.html")))
    toc = "".join(
        f'<li><a href="{p["slug"]}.html">{p["order"]}. {H(pages[p["slug"]]["title"])}</a>'
        f'<span class="h">{H(pages[p["slug"]]["hook"][:70])}…</span></li>' for p in order)
    body = ('<h1>《阿弥陀经》轻松读</h1>'
            '<p class="hook">不用先懂术语。每一段先看经文和白话，再把古来注家怎么读、讲者怎么读摆在一起，看两边差在哪、讲者的说法站不站得住。注疏原文都取自 CBETA，点开就能核对。</p>'
            '<div class="card"><b>📖 核心术语白话解（权教 · 别教 · 圆教 · 空与不空）</b>'
            '<p>读讲解时遇到这些常出现的词，点进<a href="terms.html">术语白话解</a>，用数轴、盖楼和弹钢琴的比喻一次看懂。</p></div>'
            f'<ol class="toc">{toc}</ol>'
            '<p class="note">想要逐字可查、更完整的版本，请看<a href="../amtj/index.html">详细讲解</a>。经文：鸠摩罗什译，CBETA T12n0366；讲解取自《佛说阿弥陀经大义》及相关讲稿与答疑，版权归原作者。</p>')
    open(f"{OUT}/index.html", "w", encoding="utf8").write(shell("《阿弥陀经》轻松读", body))
    build_terms()
    print(f"built {len(order)} pages + index + terms -> {OUT}/")


def build_terms():
    td = json.load(open("content/amtj-easy/terms.json", encoding="utf8"))
    jump = " · ".join(f'<a href="#{H(e["id"])}">{H(e["term"])}</a>' for e in td["entries"]) + ' · <a href="#cmp">讲法对比</a>'
    secs = []
    for e in td["entries"]:
        ps = "".join(f"<p>{H(p)}</p>" for p in e["plain"])
        subs = "".join(f'<div class="card" id="{H(s["id"])}"><b>{H(s["term"])}</b><p>{H(s["plain"])}</p></div>' for s in e.get("sub", []))
        secs.append(f'<h2 id="{H(e["id"])}">{H(e["term"])}</h2><p class="who">{H(e["short"])}</p>{ps}{subs}{quotes_html(e.get("quotes"))}')
    c = td["compare"]
    head, *rows = c["rows"]
    tb = ('<table class="cmp"><tr>' + "".join(f"<th>{H(x)}</th>" for x in head) + "</tr>"
          + "".join("<tr>" + "".join(f"<td>{H(x)}</td>" for x in r) + "</tr>" for r in rows) + "</table>")
    body = (f'<nav class="top"><a href="../amituo.html">阿弥陀经</a> · <a href="index.html">《阿弥陀经》轻松读</a></nav>'
            f'<h1>{H(td["title"])}</h1><p class="hook">{H(td["hook"])}</p>'
            f'<nav class="jump">{jump}</nav>'
            + "".join(secs)
            + f'<h2 id="cmp">{H(c["title"])}</h2><div class="mine">{tb}</div>'
            + '<p class="note">本页整理自本站知识库（《阿弥陀经大义》《华严经总释》《二十八讲》《七十讲》及答疑），点每节下方的“看讲者原话”可回查出处。</p>')
    open(f"{OUT}/terms.html", "w", encoding="utf8").write(shell(td["title"], body))


if __name__ == "__main__":
    build()
