"""Check content/hy-duidu/<series>/duan/<seg>.json — 逐段对读 (one page per 读本 segment).
Usage: python -I scripts/verify_hy_duan.py [file ...]   (default: every series)"""
import glob, importlib.util, json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ve", os.path.join(here, "verify_amtj_easy.py"))
ve = importlib.util.module_from_spec(spec); spec.loader.exec_module(ve)
CLASSIC = ve.CLASSIC


def series_segs(series):
    p = json.load(open(f"content/hy-duidu/{series}/PLAN.json", encoding="utf8"))
    return {s for pg in p["pages"] for s in pg["segs"]}


def seg_plan(seg):
    P = json.load(open(f"content/huayan/{seg[:3]}/PLAN.json", encoding="utf8"))
    return next(s for s in P["segments"] if s["seg"] == seg)


def check(f):
    try:
        d = json.load(open(f, encoding="utf8"))
    except Exception as e:
        return [f"invalid JSON: {e}"]
    errs = []
    series = os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(f))))
    seg = d.get("seg")
    if os.path.splitext(os.path.basename(f))[0] != seg or seg not in series_segs(series):
        errs.append("seg mismatch / not in this series' PLAN")
        return errs
    if d.get("format") != "duan": errs.append('format must be "duan"')
    ids = {c["id"] for c in seg_plan(seg)["chunks"]}
    for k in ("trad", "lecturer", "compare"):
        for j, p in enumerate(d.get(k, [])):
            if "at" in p and p["at"] not in ids: errs.append(f"{k}[{j}].at: not a chunk id of {seg}")
    ve.lim(errs, "title", d.get("title"), 30)
    ve.lim(errs, "gist", d.get("gist"), 300, 20)
    tp = d.get("trad", [])
    chunks = seg_plan(seg)["chunks"]
    slen = sum(len(c["text"]) for c in chunks)
    if not 2 <= len(tp) <= 12: errs.append(f"trad: need 2-12 paras, got {len(tp)}")
    tlen = sum(len(p.get("t", "")) for p in tp)
    need = max(450, int(0.8 * slen))
    if tlen < need: errs.append(f"trad too thin: {tlen} chars, need >= {need} (0.8x the {slen}-char sutra text)")
    if len(chunks) > 1:
        for c in chunks:
            if not any(p.get("at") == c["id"] for p in tp):
                errs.append(f"trad: chunk {c['id']} has no para with \"at\": every chunk needs the 注家 reading of it")
    for j, p in enumerate(tp):
        ve.lim(errs, f"trad[{j}].t", p.get("t"), 360, 20)
        ve.quotes(errs, f"trad[{j}].quotes", p.get("quotes"))
        if not any(CLASSIC(q.get("src")) for q in p.get("quotes", [])):
            errs.append(f"trad[{j}]: needs a quote from a classic text (classics/...)")
    lp = d.get("lecturer", [])
    if len(lp) > 10: errs.append("lecturer: at most 10 paras")
    for j, p in enumerate(lp):
        ve.lim(errs, f"lecturer[{j}].t", p.get("t"), 360, 20)
        ve.quotes(errs, f"lecturer[{j}].quotes", p.get("quotes"))
        if any(CLASSIC(q.get("src")) for q in p.get("quotes", [])):
            errs.append(f"lecturer[{j}]: quotes the lectures only")
    if not lp:
        ve.lim(errs, "lecturer_note (needed when lecturer is empty)", d.get("lecturer_note"), 200, 10)
    cp = d.get("compare", [])
    if not 1 <= len(cp) <= 6: errs.append(f"compare: need 1-6 paras, got {len(cp)}")
    for j, p in enumerate(cp):
        ve.lim(errs, f"compare[{j}].t", p.get("t"), 360, 20)
        ve.quotes(errs, f"compare[{j}].quotes", p.get("quotes"), need=False)
    gr = d.get("grades", [])
    if len(gr) > 6: errs.append("grades: at most 6")
    if lp and not gr: errs.append("grades: grade at least one lecturer claim when the lecturer speaks")
    for i, g in enumerate(gr):
        ve.lim(errs, f"grades[{i}].claim", g.get("claim"), 60, 6)
        if g.get("grade") not in ("强", "中", "弱"): errs.append(f"grades[{i}].grade: must be 强/中/弱")
        ve.lim(errs, f"grades[{i}].why", g.get("why"), 300, 20)
        ve.quotes(errs, f"grades[{i}].quotes", g.get("quotes"))
    for i, n in enumerate(d.get("notes", [])):
        if n.get("level") not in ("出处有误", "与经文、梵本不合", "存疑", "另有说法"):
            errs.append(f"notes[{i}].level: bad value")
        ve.lim(errs, f"notes[{i}].said", n.get("said"), 120, 6)
        ve.lim(errs, f"notes[{i}].note", n.get("note"), 400, 20)
        ve.lim(errs, f"notes[{i}].basis", n.get("basis"), 160, 4)
    uns = d.get("unsure", [])
    if len(uns) > 3: errs.append("unsure: at most 3")
    for i, s in enumerate(uns): ve.lim(errs, f"unsure[{i}]", s, 150)
    for k in ("sections", "terms", "think", "misreadings"):
        if k in d: errs.append(f"{k}: not used in 逐段对读")
    return errs


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    fs = sys.argv[1:] or sorted(glob.glob("content/hy-duidu/*/duan/p*.json"))
    bad = 0
    for f in fs:
        e = check(f); bad += bool(e)
        if e:
            print(os.path.relpath(f, "content/hy-duidu"), f"{len(e)} errors")
            for x in e[:10]: print("   -", x)
    print(f"\n{len(fs)} pages, {bad} with errors")
    sys.exit(1 if bad else 0)
