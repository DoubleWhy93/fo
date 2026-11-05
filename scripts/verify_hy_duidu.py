"""Check content/hy-duidu/<series>/*.json (华严 对读 pages: 十信 / 十住 / 十地; same 对读 format as the 阿弥陀经 轻松读).
Usage: python -I scripts/verify_hy_duidu.py [file ...]   (default: every series)"""
import glob, importlib.util, json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ve", os.path.join(here, "verify_amtj_easy.py"))
ve = importlib.util.module_from_spec(spec); spec.loader.exec_module(ve)
SUTRA = "classics/T10n0279"
_plans = {}


def plan(series):
    if series not in _plans:
        _plans[series] = {p["slug"]: p for p in json.load(open(f"content/hy-duidu/{series}/PLAN.json", encoding="utf8"))["pages"]}
    return _plans[series]


def check(f):
    try:
        d = json.load(open(f, encoding="utf8"))
    except Exception as e:
        return [f"invalid JSON: {e}"]
    errs = []
    series = os.path.basename(os.path.dirname(os.path.abspath(f)))
    slug = d.get("slug")
    if slug not in plan(series) or os.path.splitext(os.path.basename(f))[0] != slug:
        errs.append("slug mismatch / not in PLAN")
    if d.get("format") != "duidu": errs.append('format must be "duidu"')
    cov = d.get("coverage")
    if cov not in ("lecture", "partial"): errs.append("coverage: lecture|partial")
    if cov == "partial": ve.lim(errs, "coverage_note", d.get("coverage_note"), 150, 6)
    ve.check_duidu(d, errs, min_lect=1000 if cov == "lecture" else 700)
    ve.check_notes(d, errs, len(d.get("sections", [])))
    sk = d.get("sutra_key", [])
    if not 2 <= len(sk) <= 6: errs.append(f"sutra_key: need 2-6 excerpts, got {len(sk)}")
    for i, q in enumerate(sk):
        if q.get("src") != SUTRA: errs.append(f"sutra_key[{i}].src must be {SUTRA}")
    ve.quotes(errs, "sutra_key", sk)
    if sum(len(q.get("q", "")) for q in sk) > 520: errs.append("sutra_key: excerpts total > 520 chars")
    uns = d.get("unsure", [])
    if len(uns) > 4: errs.append("unsure: at most 4")
    for i, s in enumerate(uns): ve.lim(errs, f"unsure[{i}]", s, 150)
    return errs


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    fs = sys.argv[1:] or sorted(glob.glob("content/hy-duidu/*/[0-9]*.json"))
    bad = 0
    for f in fs:
        e = check(f); bad += bool(e)
        print(os.path.relpath(f, "content/hy-duidu"), "OK" if not e else f"{len(e)} errors")
        for x in e[:10]: print("   -", x)
    print(f"\n{len(fs)} pages, {bad} with errors")
    sys.exit(1 if bad else 0)
