# 阿彌陀經 "easy" pages (rich format) — authoring spec

Goal: a companion to the detailed pages in `content/amtj/` that is **as full in substance but easier to follow**.
"Easy" means: everyday words, short sentences, terms explained before they're used, one idea per paragraph,
concrete examples, small pauses for the reader to think — **not** less content. A previous attempt cut each page to
~600 characters and was rejected as too thin. The rich exemplar to match in voice, depth and shape is
`content/amtj-easy/08-mingzhu.json` (about 2,300 characters of explanation). Each page must carry at least 80% of the
detailed page's explanation (and no less than 1,600 characters), enforced by the verifier.

Your only content source is the detailed page `content/amtj/<slug>.json` (plus the sources it quotes, if you need
to confirm context). **Re-explain it; do not add doctrine.** Keep every idea the detailed page carries, including its
examples, Q&A, glossary entries and open questions — explain them more plainly and in a better order.

## Hard rules
1. **No new doctrine, no stronger claims.** Anything you explain must be traceable to the detailed page's text and
   quotes. Keep attributions ("讲者说/讲者的读法"). Do not turn a lecturer's reading into a universal claim. Do not
   explain what the KB does not explain; say so under `unsure`.
2. **Plain Simplified Chinese.** Short sentences. Define a technical term the first time (in `terms`, using the
   lecturer's own plain explanation). Prefer concrete pictures and the lecturer's own examples. A little warmth and
   humour is welcome ("先停一下", direct address "你"); never flippant about the sutra, the Buddhas or the teaching;
   no slang; no emoji in the text (the template adds icons).
3. **Step by step.** Order sections so a newcomer can follow: what the passage asks → what the words mean → how the
   lecturer reads it → the apparent puzzle and his answer → what it means for the reader.
4. **Quotes**: `quotes` are verbatim Traditional text copied unchanged from a source page (<= 150 chars, `src` an id in
   `kb/manifest.json`); reuse the quotes in the detailed page. They are shown folded under "看讲者原话". Every
   section needs at least one, every term and misreading needs at least one.
5. **`surface`**: the plain *literal* meaning of the sutra passage as written, in your own words, covering the whole
   passage in order. The template labels it as the compiler's paraphrase. Do not import the lecturer's 行法 reading
   there — that belongs in the sections.
6. **`think` and `pause`** questions are open, concrete and answerable from the reader's own experience or from the
   passage. They must not assert doctrine or smuggle in a claim the KB does not make. Avoid yes/no where possible.

## JSON
```json
{
  "slug": "08-mingzhu",
  "title": "plain, curious title (<=30 chars)",
  "hook": "2-3 sentences that make the reader want to continue (<=260)",
  "surface": "plain literal paraphrase of the whole passage (<=700)",
  "terms": [ {"term": "<=16 chars", "plain": "lecturer's plain explanation, 2-4 sentences (<=300)", "quotes": [{"q": "verbatim Traditional", "src": "pages/amtj/amtj7"}]} ],
  "sections": [
    {
      "head": "<=28 chars",
      "paras": [ {"t": "one idea, plain (<=340 chars)", "quotes": [{"q": "...", "src": "..."}]} ],
      "example": {"title": "<=20", "text": "retell the lecturer's example fully (<=560)", "quotes": [{"q": "...", "src": "..."}]},
      "pause": "a small question to stop and think？"
    }
  ],
  "misreadings": [ {"wrong": "a natural wrong reading (<=90)", "right": "what the lecturer says instead (<=240)", "quotes": [{"q": "...", "src": "..."}]} ],
  "think": ["4-6 open questions？"],
  "takeaway": "one line to remember (<=90)",
  "unsure": ["0-4 points the sources leave open, in plain words (<=150 each)"],
  "coverage": "lecture",
  "coverage_note": "only when coverage is not lecture"
}
```
Limits: `terms` 2–5; `sections` 4–7 with 2–6 `paras` each (`example` and `pause` optional per section; use
several of each across the page); `misreadings` 2–4; `think` 4–6.
Copy `coverage` and a shortened `coverage_note` from the detailed page. On partial/qa pages keep the detailed
page's honesty about which parts are only the lecturer's general frame or the writer's inference.

## Verify
`python -I scripts/verify_amtj_easy.py content/amtj-easy/<slug>.json` must say 0 errors. Do not run the site
builder and do not edit scripts, PLAN, other pages, sources or digests. The old short version of your page is in
git history; overwrite `content/amtj-easy/<slug>.json` completely.

## 编者校注 `notes` (optional, added after the review of the lectures)
Editor's corrections, kept apart from the lecturer's text. Use only for checkable points: a wrong citation, a claim
the sutra text / Sanskrit / another translation contradicts, an unverified fact, or a well-known other reading.
```json
"notes": [ {"sec": 2, "level": "出处有误 | 与经文、梵本不合 | 存疑 | 另有说法",
            "said": "what the lecturer says (<=120)", "note": "plain correction (<=400)", "basis": "sources (<=160)"} ]
```
Rendered after section `sec` as a "📝 编者校注" box, with a one-line notice at the top of the page. Do not use notes
to argue with the lecturer's 行法 reading as such.

---
# 对读 format (`"format": "duidu"`) — current format for all 轻松读 pages

This replaces the rich format above. The reader wants to see **two readings side by side**: how the classical
commentators read the passage, and how the lecturer (《佛说阿弥陀经大义》) reads it — then a fair comparison and a
graded assessment of the lecturer's claims. **Exemplar: `content/amtj-easy/10-zhichi-mingzhao.json`** — match its
shape, depth and especially its voice.

## Voice (important — the user asked for this explicitly)
口语化、去 AI 味。像一个懂行的朋友在跟你聊：短句，少冒号、少排比，少“也就是说/值得注意的是/关键在于/
这一页把…摆出来看”这类套话；可以用“说白了”“咱们”“他话锋一转”“挺妙”“撞得最狠的是”。比喻说得白。
但对经、佛、注家、讲者都不轻浮，不用网络流行语，不用 emoji。

## Speakers must stay separate
- 经文 (sutra), 字面 `surface` (compiler's plain literal paraphrase, no 行法 reading).
- 📜 `trad` = 古来注家: every paragraph must quote a classics text (`src: "classics/<id>"`, see `kb/classics.json`,
  texts in `kb/sources/classics/<id>.md`). Main: 蕅益《要解》T37n1762; also 莲池《疏钞》X22n0424, 智者《义记》T37n1755,
  窥基《通赞疏》T37n1758, 元晓《疏》T37n1759, 善导 T37n1753/T47n1959, 玄奘本 T12n0367, 罗什本 T12n0366, 无量寿经 T12n0360.
  Say who said it and roughly when (明末蕅益, 唐窥基…). Don't invent what a commentator said — quote it.
- 🎙 `sections` = 讲者: lecture quotes only (`pages/...` ids from `kb/manifest.json`, reuse quotes from the
  detailed page `content/amtj/<slug>.json` and the old easy page). Attribute ("讲者说/他读成").
- ⚖️ `compare` and 📏 `grades` = 整理者 (compiler's own view). Be fair: say where the lecturer has a real foothold
  (e.g. 玄奘本 wording), where both sides share a deep layer, where they truly clash. The user leans 儒家 and enjoys
  noting 儒家 echoes on either side when they are genuinely there — don't force it.

## Shape
```json
{ "slug": "...", "format": "duidu", "title": "<=30", "hook": "20-260", "surface": "20-700",
  "terms": [ {"term":"<=16","plain":"20-300 — give both readings where they differ","quotes":[...]} ],   // 2-5
  "trad": {"paras": [ {"t":"20-360","quotes":[>=1 classics quote]} ]},                                 // 2-6
  "sections": [ {"head":"<=28","paras":[{"t":"20-340","quotes":[lecture quotes]}],                    // 3-6 sections, 2-6 paras
                 "example": {"title":"<=20","text":"30-560","quotes":[...]} } ],                       // example optional
  "compare": {"rows":[{"aspect":"<=12","trad":"<=40","lecturer":"<=40"}],                             // 3-8 rows
              "paras":[{"t":"20-360","quotes":[optional]}]},                                          // 2-5
  "grades": [ {"claim":"6-60","grade":"强|中|弱","why":"20-300","quotes":[>=1]} ],                      // 2-7
  "notes": [ ...编者校注 as above; "sec" = 1-based index into sections... ],
  "takeaway": "<=100", "unsure": ["<=150", ... <=4], "coverage": "lecture|partial|qa|none" }
```
Lecturer sections together must be >= 1000 characters. No `misreadings`, no `think`, no `pause`.
Grades: 强 = 经文或注疏有直接依据；中 = 有落脚处但推得远；弱 = 主要是讲者自己加的。
Quotes: verbatim (whitespace/variant chars are folded, punctuation is NOT), <=150 chars; copy exactly from the source file.
If the old easy page has `notes`, carry every one over (re-point `sec` to the matching new section).
