"""Render content/hy-duidu/<series>/*.json (华严 对读: 十信位 / 十住品 / 十地品) to site/duidu/<series>/*.html,
plus the hub site/duidu/index.html (also links the 阿弥陀经 轻松读). Reuses the 对读 pieces of build_amtj_easy_site.
Usage: python -I scripts/build_hy_duidu.py"""
import glob, importlib.util, json, os, sys

sys.path.insert(0, "scripts")
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("be", os.path.join(here, "build_amtj_easy_site.py"))
be = importlib.util.module_from_spec(spec); spec.loader.exec_module(be)
import site_common

H, S = be.H, be.S
be.UP = "../../"   # 对读 pages sit two levels deep: site/duidu/<series>/
OUT = "site/duidu"
SERIES = [  # key, 位, the 注家 shown in the badge, intro
    ("shixin", "十信位", "智俨、法藏、澄观、李通玄等",
     "第二会普光明殿六品：名号、四谛、光明觉、问明、净行、贤首，讲的是信。每一品一页。为什么这么短？注家早有说法：十信“不成位”（法藏），是“住方便，摄在住中”（澄观），所以经里不像十住、十地那样一条条列出十种信；可“十信满心即摄五位成正觉”，信一满，后面各位都在里头了。"),
    ("shizhu", "十住位", "智俨、法藏、澄观、李通玄等",
     "《十住品》：从发心住到灌顶住，每一住一页，前面一页总说，后面一页结尾。"),
    ("shixing", "十行位", "智俨、法藏、澄观、李通玄等",
     "《十行品》：从欢喜行到真实行，每一行一页，前面一页总说，后面一页结尾。"),
    ("shihuixiang", "十回向位", "智俨、法藏、澄观、李通玄等",
     "《十回向品》：经文最长的一品，十种回向每种一页，前面一页总说，后面一页结尾。"),
    ("shidi", "十地位", "世亲、智俨、法藏、澄观、李通玄等",
     "《十地品》：菩萨修行最核心的十个阶位，每一地一页，外加经首和十山王结尾。"),
]


def shell(title, body, depth):
    return (f'<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{H(title)} · {site_common.SITE}</title><style>{be.CSS}{site_common.BAR_CSS}</style></head>"
            f"<body>{site_common.bar(depth, '对读')}<main>{S(body)}</main></body></html>")


def seg_title(seg):
    f = f"content/huayan/{seg[:3]}/{seg}.json"
    return json.load(open(f, encoding="utf8"))["title"] if os.path.exists(f) else seg


def body(d, p, prev, nxt, plan, who):
    ql = be.quotes_html
    cap = "".join(f"<p>{H(S(q['q']))}</p>" for q in d["sutra_key"])
    segs = "".join(f'<li><a href="../../huayan/{s[:3]}/{s}.html">第{int(s[1:3])}品 段 {int(s[-3:])}</a>　{H(seg_title(s))}</li>' for s in p["segs"])
    terms = "".join(f'<div class="card"><b>{H(t["term"])}</b><p>{H(t["plain"])}</p>{ql(t.get("quotes"))}</div>' for t in d["terms"])
    trad = f'<div class="trad"><span class="who">历代注疏 · {H(who)}</span>{be.paras_html(d["trad"]["paras"])}</div>'
    secs = ""
    for n, s in enumerate(d["sections"], 1):
        ex = ""
        if s.get("example"):
            e = s["example"]
            ex = f'<div class="story"><b>🌱 {H(e["title"])}</b><p>{H(e["text"])}</p>{ql(e.get("quotes"))}</div>'
        secs += f'<h3>{n}. {H(s["head"])}</h3>{be.paras_html(s["paras"])}{ex}{be.notes_html([x for x in d.get("notes", []) if x["sec"] == n])}'
    c = d["compare"]
    rows = "".join(f'<tr><td>{H(r["aspect"])}</td><td>{H(r["trad"])}</td><td>{H(r["lecturer"])}</td></tr>' for r in c["rows"])
    cmp_ = (f'<div class="mine"><span class="who">下面是整理者的看法，不是讲者说的</span>'
            f'<table class="cmp"><tr><th></th><th>注疏</th><th>讲者</th></tr>{rows}</table>{be.paras_html(c["paras"])}</div>')
    gr = "".join(f'<div class="card"><p><span class="grade g{H(g["grade"])}">{H(g["grade"])}</span>{H(g["claim"])}</p>'
                 f'<p>{H(g["why"])}</p>{ql(g.get("quotes"))}</div>' for g in d["grades"])
    jzbar = (f'<div class="jzbar">本页有 {len(d["notes"])} 条 📝 编者校注：是整理者对照经文、其他译本和注疏加的更正或补充，'
             '不是讲者原话，放在相关小节的末尾。</div>') if d.get("notes") else ""
    cov = (f'<div class="cov"><b>讲稿对这一部分讲得不多。</b>{H(d.get("coverage_note", ""))}</div>') if d.get("coverage") == "partial" else ""
    uns = ('<div class="unsure"><b>还没定论：</b><ul>' + "".join(f"<li>{H(x)}</li>" for x in d["unsure"]) + "</ul></div>") if d.get("unsure") else ""
    pager = ('<div class="pager"><span>' + (f'<a href="{prev["slug"]}.html">← {H(prev["name"])}</a>' if prev else "") + "</span><span>" +
             (f'<a href="{nxt["slug"]}.html">{H(nxt["name"])} →</a>' if nxt else "") + "</span></div>")
    return (f'<nav class="top"><span><a href="../index.html">对读</a> · <a href="index.html">{H(plan["title"])}</a></span><span>{p["order"]} / {len(plan["pages"])}</span></nav>'
            f'<h1>{H(d["title"])}</h1><p class="hook">{H(d["hook"])}</p>'
            f'<div class="sutra"><p class="cap">经文摘录 · 实叉难陀译八十华严 · {H(p["name"])}</p>{cap}'
            f'<details><summary>这一部分的全部经文和逐句白话</summary><ul>{segs}</ul></details></div>'
            f'<div class="surface"><span class="lab">经文讲了什么（整理者的白话概述）</span>{H(d["surface"])}</div>'
            f'{jzbar}{cov}<h2>🔑 先搞懂几个词</h2>{terms}'
            f'<h2>📜 古来的注家怎么读</h2>{trad}'
            f'<h2>🎙 讲者怎么读</h2>{secs}'
            f'<h2>⚖️ 两边到底差在哪</h2>{cmp_}'
            f'<h2>📏 讲者这几个说法，站不站得住</h2><p class="who">整理者打的分：强＝经文、注疏里能直接找到；中＝有点影子，但推得远了；弱＝基本是讲者自己加的</p>{gr}'
            f'<p class="take">✨ {H(d["takeaway"])}</p>{uns}{pager}'
            '<p class="note">“讲者”指华严书院讲稿的讲者；注疏原文取自 CBETA，点“看原文”可回查。“两边到底差在哪”和打分是整理者的看法。</p>')


def build():
    hub = []
    for key, wei, who, intro in SERIES:
        plan = json.load(open(f"content/hy-duidu/{key}/PLAN.json", encoding="utf8"))
        out = f"{OUT}/{key}"
        os.makedirs(out, exist_ok=True)
        pages = {}
        for f in sorted(glob.glob(f"content/hy-duidu/{key}/[0-9]*.json")):
            d = json.load(open(f, encoding="utf8"))
            pages[d["slug"]] = d
        order = [p for p in plan["pages"] if p["slug"] in pages]
        for i, p in enumerate(order):
            prev = order[i - 1] if i else None
            nxt = order[i + 1] if i + 1 < len(order) else None
            open(f"{out}/{p['slug']}.html", "w", encoding="utf8").write(
                shell(f"{pages[p['slug']]['title']} · {plan['title']}对读", body(pages[p["slug"]], p, prev, nxt, plan, who), 2))
        toc = "".join(
            (f'<li><a href="{p["slug"]}.html">{H(p["name"])}：{H(pages[p["slug"]]["title"])}</a><span class="h">{H(pages[p["slug"]]["hook"][:70])}…</span></li>'
             if p["slug"] in pages else f'<li>{H(p["name"])}<span class="h">还没做</span></li>') for p in plan["pages"])
        idx = (f'<nav class="top"><a href="../index.html">对读</a></nav><h1>《华严经》{H(plan["title"])} · 对读</h1>'
               f'<p class="hook">{H(intro)}每页先看关键经文和白话概述，再把古来注家（{H(who)}）怎么读、讲者怎么读摆在一起，看两边差在哪、讲者的说法站不站得住。注疏原文都取自 CBETA，点开就能核对。</p>'
               f'<ol class="toc">{toc}</ol><p class="note">经文：实叉难陀译《大方广佛华严经》（CBETA T10n0279）。讲解取自华严书院公开讲稿，版权归原作者。</p>')
        open(f"{out}/index.html", "w", encoding="utf8").write(shell(f"{plan['title']}对读", idx, 2))
        hub.append(f'<a class="tile" href="{key}/index.html"><b>{H(wei)} · {H(plan["title"])}</b><span>{H(intro)} 已做 {len(order)} / {len(plan["pages"])} 页</span></a>')
        print(f"{key}: {len(order)} pages")
    hub.append('<a class="tile" href="../amtj-easy/index.html"><b>阿弥陀经 · 轻松读</b><span>十四段，蕅益、莲池、窥基、善导等和讲者对着读。已做 14 / 14 页</span></a>')
    hb = ('<h1>对读：古来注家和讲者，对着读</h1>'
          '<p class="hook">同一段经，古来的注家怎么读，华严书院的讲者怎么读？每页把两边摆在一起：哪里相通，哪里撞上，讲者的说法有多少依据（强、中、弱）。注疏原文取自 CBETA，可以逐字核对。</p>'
          f'<div class="grid">{"".join(hub)}</div>')
    open(f"{OUT}/index.html", "w", encoding="utf8").write(shell("对读", hb, 1))


if __name__ == "__main__":
    build()
