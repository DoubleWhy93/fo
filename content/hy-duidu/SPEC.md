# 《华严经》对读（十信位 / 十住品 / 十地品） — authoring spec

Same 对读 ("duidu") format as the 阿弥陀经 轻松读: **read `content/amtj-easy/SPEC.md`, final section "对读 format"** for the
voice, speaker separation, field shapes and limits, and study the approved exemplar
`content/amtj-easy/10-zhichi-mingzhao.json`. Differences for 十地品 are below.

Three series, each planned in `content/hy-duidu/<series>/PLAN.json` (do not edit): `shidi` (十地品 p26, one page per 地
+ 序 + 结尾), `shizhu` (十住品 p15, one page per 住 + 总说 + 结尾), `shixing` (十行品 p21, same
shape), `shihuixiang` (十回向品 p25, one page per 回向 + 总说 + 结尾; 第六回向 alone spans 61 segments — read it as a whole,
sample the 施 list, don't summarise every gift), `shixin` (第二会 p07–p12, one page per 品). Pages go to
`content/hy-duidu/<series>/<slug>.json`. Each page covers the segments in its `segs`; the full sutra text and line-by-line
白话 already exist in `content/huayan/pNN/<seg>.json` (site links to them). So a 对读 page reads **the unit as a whole**:
what this stage/品 is, what is practised, what it means. Several 住 share one segment (p15-s002 holds 住2–5): then
focus on your 住's lines only. Approved exemplar for this series: `content/hy-duidu/shidi/01-huanxi.json`.

## Fields that differ
- `sutra_key`: 2–6 short **key excerpts** of this 地's sutra text (≤520 chars total), verbatim from
  `classics/T10n0279` (`kb/sources/classics/T10n0279.md`, 十地品 portion) — e.g. the entry line, the defining line,
  the 波罗蜜 偏多 line. Shown as the 经文 box. `[{"q": "...", "src": "classics/T10n0279"}]`.
- `surface`: plain overview of what the sutra says in this 地 (≤700), in order, no lecturer/commentator reading.
- `coverage`: `lecture` (lectures discuss this 地 substantially; lecturer sections ≥1000 chars) or `partial`
  (lectures say little; ≥700 chars; add `coverage_note` ≤150 saying what the lectures do and don't cover).
  Never pad the lecturer side with your own reading — if he says little, say so.
- No `notes` unless there is a checkable error (wrong citation, contradiction with the sutra / 十地经 / 十地经论).

## Sources
- **Commentaries** (`trad`, every para quotes one): 世亲《十地经论》`classics/T26n1522` (the Indian 论 on this very text —
  foundational; its 经 wording is the older 菩提流支 translation), 澄观《华严经疏》`classics/T35n1735`, 法藏《探玄记》
  `classics/T35n1733` (on the 60卷 translation; wording differs), 李通玄《新华严经论》`classics/T36n1739`,
  智俨《搜玄记》`classics/T35n1732`; other translation: 尸罗达摩《佛说十地经》`classics/T10n0287`. The commentary files are
  whole texts: find your 品's chapter first (headings like 十住品第十五 in 澄观/李通玄; 法藏/智俨 follow the 60卷 numbering,
  e.g. 菩薩十住品第十一, 四諦品, 明難品, 賢首菩薩品) and quote only from it (or from a passage that explicitly discusses your
  topic). 世亲《十地经论》 and 《十地经》 are for 十地 only. Grep them for the 地 name (歡喜地/離垢地…, 初地/二地…, 第N地) and
  key phrases. Say who and when (北魏译世亲论, 唐法藏, 唐澄观, 唐李通玄). Quote; never put words in a commentator's mouth.
  李通玄 is a lay 居士 with a famously 行法/观心-oriented reading — when he is close to the lecturer, say so.
- **Lecturer** (`sections`, lecture quotes only): start from the quotes in the segment pages of your unit
  (`content/huayan/pNN/<seg>.json`, fields gist/plain[].meaning/terms/reading — reuse their quotes), then
  `python -I scripts/huayan_context.py <seg> <out.md>` bundles for your segments, and `content/huayan/pNN/CONVENTIONS.md` if present. Big lecture series: `pages/shixin/…` (十信位), `pages/swxf/…`
  (十住位 行法), `pages/huayan70/…`, `pages/huayan28/…`, `pages/zongshi/…` (see kb/manifest.json titles).
  Quotes verbatim (<=150 chars, src id in kb/manifest.json).

## Verify / build
`python -I scripts/verify_hy_duidu.py content/hy-duidu/<series>/<slug>.json` → 0 errors.
Build (orchestrator only): `python -I scripts/build_hy_duidu.py` → site/duidu/.
