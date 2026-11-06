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
    ("rufajie", "入法界", "智俨、法藏、澄观、李通玄等",
     "《入法界品》：全经最后一品，善财童子一路参访善知识。这一品没有分位的总览页，直接逐段对读。"),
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
    segs = "".join(f'<li>{duan_link(plan["series"], s, "")}　{H(seg_title(s))}　<a class="src" href="../../huayan/{s[:3]}/{s}.html">读本</a></li>' for s in p["segs"])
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
            f'<details open><summary>逐段读全文（每段都有注家与讲者的对读）</summary><ul>{segs}</ul></details></div>'
            f'<div class="surface"><span class="lab">经文讲了什么（整理者的白话概述）</span>{H(d["surface"])}</div>'
            f'{jzbar}{cov}<h2>🔑 先搞懂几个词</h2>{terms}'
            f'<h2>📜 古来的注家怎么读</h2>{trad}'
            f'<h2>🎙 讲者怎么读</h2>{secs}'
            f'<h2>⚖️ 两边到底差在哪</h2>{cmp_}'
            f'<h2>📏 讲者这几个说法，站不站得住</h2><p class="who">整理者打的分：强＝经文、注疏里能直接找到；中＝有点影子，但推得远了；弱＝基本是讲者自己加的</p>{gr}'
            f'<p class="take">✨ {H(d["takeaway"])}</p>{uns}{pager}'
            '<p class="note">“讲者”指华严书院讲稿的讲者；注疏原文取自 CBETA，点“看原文”可回查。“两边到底差在哪”和打分是整理者的看法。</p>')

def duan_file(series, seg):
    return f"content/hy-duidu/{series}/duan/{seg}.json"


def duan_link(series, seg, up):
    lab = f"第{int(seg[1:3])}品 段 {int(seg[-3:])}"
    if os.path.exists(duan_file(series, seg)):
        return f'<a href="{up}duan/{seg}.html">{lab}</a>'
    return f'<a href="{up}../../huayan/{seg[:3]}/{seg}.html">{lab}</a>'


SEGPLAN = {}


def seg_chunks(seg):
    pin = seg[:3]
    if pin not in SEGPLAN:
        SEGPLAN[pin] = {x["seg"]: x for x in json.load(open(f"content/huayan/{pin}/PLAN.json", encoding="utf8"))["segments"]}
    return SEGPLAN[pin][seg]["chunks"]


def duan_body(d, seg, plan, wei_page, prev, nxt, who):
    ql = be.quotes_html
    rb = json.load(open(f"content/huayan/{seg[:3]}/{seg}.json", encoding="utf8"))
    plain = {x["id"]: x.get("t", "") for x in rb.get("plain", [])}
    chunks = seg_chunks(seg)
    num = {c["id"]: k for k, c in enumerate(chunks, 1)}
    many = len(chunks) > 1

    def paras(ps):
        return "".join(f"<p>{H(x['t'])}</p>{ql(x.get('quotes'))}" for x in ps)

    # interleave: each chunk → 白话 → 注家 on it → 讲者 on it; paras without "at" (or on a one-chunk segment) go after
    at = lambda k, cid: [x for x in d.get(k, []) if many and x.get("at") == cid]
    rest = lambda k: [x for x in d.get(k, []) if not (many and x.get("at") in num)]
    txt = ""
    for k, c in enumerate(chunks, 1):
        sut = "".join(f"<p>{H(S(l))}</p>" for l in c["text"].split(chr(10)) if l.strip())
        txt += '<div class="sutra">' + (f'<p class="cap">经文 {k} / {len(chunks)}</p>' if many else "") + f"{sut}</div>"
        if plain.get(c["id"]):
            txt += f'<div class="surface"><span class="lab">白话</span>{H(plain[c["id"]])}</div>'
        if at("trad", c["id"]):
            txt += f'<div class="trad"><span class="who">📜 注家怎么解这一块</span>{paras(at("trad", c["id"]))}</div>'
        if at("lecturer", c["id"]):
            txt += f'<div class="story"><b>🎙 讲者怎么读这一块</b>{paras(at("lecturer", c["id"]))}</div>'
        if at("compare", c["id"]):
            txt += f'<div class="mine"><span class="who">⚖️ 整理者</span>{paras(at("compare", c["id"]))}</div>'
    trad = (f'<h2>📜 古来的注家怎么读{"整段" if many else "这一段"}</h2><div class="trad"><span class="who">历代注疏 · {H(who)}</span>{paras(rest("trad"))}</div>'
            if rest("trad") else "")
    if d.get("lecturer"):
        lect = f'<h2>🎙 讲者怎么读{"整段" if many else "这一段"}</h2>{paras(rest("lecturer"))}' if rest("lecturer") else ""
    else:
        lect = f'<h2>🎙 讲者怎么读</h2><div class="cov">{H(d.get("lecturer_note", ""))}</div>'
    jz = be.notes_html(d.get("notes", []))
    cmp_ = (f'<h2>⚖️ 两边差在哪</h2><div class="mine"><span class="who">下面是整理者的看法，不是讲者说的</span>{paras(rest("compare"))}</div>'
            if rest("compare") else "")
    gr = ""
    if d.get("grades"):
        gr = ('<h2>📏 讲者的说法，站不站得住</h2><p class="who">强＝经文、注疏里能直接找到；中＝有点影子，但推得远了；弱＝基本是讲者自己加的</p>'
              + "".join(f'<div class="card"><p><span class="grade g{H(g["grade"])}">{H(g["grade"])}</span>{H(g["claim"])}</p>'
                        f'<p>{H(g["why"])}</p>{ql(g.get("quotes"))}</div>' for g in d["grades"]))
    uns = ('<div class="unsure"><b>还没定论：</b><ul>' + "".join(f"<li>{H(x)}</li>" for x in d["unsure"]) + "</ul></div>") if d.get("unsure") else ""
    lab = lambda x: f"段 {int(x[-3:])}"
    pager = ('<div class="pager"><span>' + (f'<a href="{prev}.html">← 第{int(prev[1:3])}品 {lab(prev)}</a>' if prev else "") + "</span><span>" +
             (f'<a href="{nxt}.html">第{int(nxt[1:3])}品 {lab(nxt)} →</a>' if nxt else "") + "</span></div>")
    return (f'<nav class="top"><span><a href="../../index.html">对读</a> · <a href="../index.html">{H(plan["title"])}</a>'
            + ("" if plan.get("duan_only") else f' · <a href="../{wei_page["slug"]}.html">{H(wei_page["name"])}</a>') + f'</span><span>第{int(seg[1:3])}品 {lab(seg)}</span></nav>'
            f'<h1>{H(d["title"])}</h1><p class="hook">{H(d["gist"])}</p>'
            f'<h2>📖 经文、白话，逐块对读</h2>{txt}<p class="src">白话取自<a href="../../../huayan/{seg[:3]}/{seg}.html">读本</a>（整理者依字面所译）。</p>'
            f'{trad}{lect}{jz}{cmp_}{gr}{uns}{pager}'
            '<p class="note">“讲者”指华严书院讲稿的讲者；注疏原文取自 CBETA，点“看原文”可回查。对照和打分是整理者的看法。</p>')


def duan_toc(key, plan):
    """series index: the 逐段对读 list (every segment of the 品, in order)"""
    seen, rows = set(), ""
    for pg in plan["pages"]:
        for sg in pg["segs"]:
            if sg in seen: continue
            seen.add(sg)
            ok = os.path.exists(duan_file(key, sg))
            rows += (f'<li>{duan_link(key, sg, "")}　{H(seg_title(sg))}'
                     + ("" if ok else '<span class="h">逐段对读还没做，先链到读本</span>') + "</li>")
    n = sum(os.path.exists(duan_file(key, sg)) for sg in seen)
    return f'<h2>📖 逐段读全文（已做 {n} / {len(seen)} 段）</h2><ol class="toc">{rows}</ol>'


def build_duan(key, plan, who):
    """逐段对读 pages: site/duidu/<series>/duan/<seg>.html (three levels deep)."""
    order, owner = [], {}
    for pg in plan["pages"]:
        for sg in pg["segs"]:
            if sg not in owner:
                owner[sg] = pg; order.append(sg)
    done = [sg for sg in order if os.path.exists(duan_file(key, sg))]
    if not done:
        return 0
    os.makedirs(f"{OUT}/{key}/duan", exist_ok=True)
    be.UP = "../../../"
    for i, sg in enumerate(done):
        d = json.load(open(duan_file(key, sg), encoding="utf8"))
        prev = done[i - 1] if i else None
        nxt = done[i + 1] if i + 1 < len(done) else None
        open(f"{OUT}/{key}/duan/{sg}.html", "w", encoding="utf8").write(
            shell(f"{d['title']} · {plan['title']}逐段对读", duan_body(d, sg, plan, owner[sg], prev, nxt, who), 3))
    be.UP = "../../"
    return len(done)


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
        if plan.get("duan_only"):
            idx = (f'<nav class="top"><a href="../index.html">对读</a></nav><h1>《华严经》{H(plan["title"])} · 逐段对读</h1>'
                   f'<p class="hook">{H(intro)}每段先看经文和白话，再把古来注家（{H(who)}）怎么读、讲者怎么读摆在一起，看两边差在哪、讲者的说法站不站得住。注疏原文都取自 CBETA，点开就能核对。</p>'
                   f'{duan_toc(key, plan)}<p class="note">经文：实叉难陀译《大方广佛华严经》（CBETA T10n0279）。讲解取自华严书院公开讲稿，版权归原作者。</p>')
            open(f"{out}/index.html", "w", encoding="utf8").write(shell(f"{plan['title']}逐段对读", idx, 2))
            nduan = build_duan(key, plan, who)
            nall = len(plan["pages"][0]["segs"])
            hub.append(f'<a class="tile" href="{key}/index.html"><b>{H(plan["title"])} · 逐段对读</b><span>{H(intro)} 已做 {nduan} / {nall} 段</span></a>')
            print(f"{key}: {nduan} 逐段")
            continue
        idx = (f'<nav class="top"><a href="../index.html">对读</a></nav><h1>《华严经》{H(plan["title"])} · 对读</h1>'
               f'<p class="hook">{H(intro)}每页先看关键经文和白话概述，再把古来注家（{H(who)}）怎么读、讲者怎么读摆在一起，看两边差在哪、讲者的说法站不站得住。注疏原文都取自 CBETA，点开就能核对。</p>'
               f'<ol class="toc">{toc}</ol>{duan_toc(key, plan)}<p class="note">经文：实叉难陀译《大方广佛华严经》（CBETA T10n0279）。讲解取自华严书院公开讲稿，版权归原作者。</p>')
        open(f"{out}/index.html", "w", encoding="utf8").write(shell(f"{plan['title']}对读", idx, 2))
        nduan = build_duan(key, plan, who)
        hub.append(f'<a class="tile" href="{key}/index.html"><b>{H(wei)} · {H(plan["title"])}</b><span>{H(intro)} 已做 {len(order)} / {len(plan["pages"])} 页</span></a>')
        print(f"{key}: {len(order)} pages, {nduan} 逐段")
    hub.append('<a class="tile" href="../amtj-easy/index.html"><b>阿弥陀经 · 轻松读</b><span>十四段，蕅益、莲池、窥基、善导等和讲者对着读。已做 14 / 14 页</span></a>')
    hb = ('<h1>对读：古来注家和讲者，对着读</h1>'
          '<p class="hook">同一段经，古来的注家怎么读，华严书院的讲者怎么读？每页把两边摆在一起：哪里相通，哪里撞上，讲者的说法有多少依据（强、中、弱）。注疏原文取自 CBETA，可以逐字核对。</p>'
          f'<div class="grid">{"".join(hub)}</div>')
    open(f"{OUT}/index.html", "w", encoding="utf8").write(shell("对读", hb, 1))


if __name__ == "__main__":
    build()
