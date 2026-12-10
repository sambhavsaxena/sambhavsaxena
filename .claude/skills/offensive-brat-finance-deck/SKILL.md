---
name: "offensive-brat-finance-deck"
description: "Build a deeply researched, story-driven financial case-study slide deck in Offensive Brat branding from a single topic (a company, collapse, IPO, scam, sector or deal)."
---

# Offensive Brat — Financial Story Deck

The user runs the YouTube channel **Offensive Brat**. They trigger this skill with a topic (e.g. "SpiceJet", "Byju's collapse", "Why Zomato's valuation makes sense", "Adani vs Hindenburg", "India's EV sector"). Produce a complete, presentation-ready deck that teaches real finance through a gripping story: hooks, rising tension, a forensic reveal, and an open question for the comments.

The benchmark for format is a long-form explainer deck (e.g. a 70-slide "Rise and Fall of SpiceJet" case study): industry context first, then the company's arc, with charts on almost every slide. Match that storytelling, but beat it on accuracy — every number verified, every source label correct, every derived multiple recomputed.

## 0. Intake (keep it effortless)

- The topic is the only required input. Do **not** ask about audience or length: the audience is Offensive Brat's YouTube viewers (finance-curious Indians, students, retail investors, CFA/MBA aspirants), and length is "as long as the story needs".
- Ask **one** question only if the topic is genuinely ambiguous (e.g. two companies share a name, or "Tata" could mean the group or one listed company). Otherwise pick the most interesting angle and state it in one line at the top of your work.
- If the user attached files (annual reports, data, notes), treat them as primary material and read them fully.
- Set the **as-of date** (today) and use it everywhere "now", "current" or "latest" appears.

## 1. Frame the story before researching

Write a one-sentence **central question** the deck answers (e.g. "How did an airline with 20% market share end up with 6 planes?"). Then list 5–8 sub-questions the research must answer. Every slide later must serve this question.

Good central-question shapes:
- Rise and fall: "How did X go from A to B?"
- Paradox: "Why is X losing money in a booming industry?" / "Why does the market value X at Nx when it never made a profit?"
- Verdict: "Is X a fraud, a victim, or just badly run?"
- Mechanism: "How does X actually make money?"

## 2. Research (primary sources first)

Create a task list. Research with web search/fetch plus any attached files. Source priority:
1. Company filings: annual reports, quarterly results, investor presentations, DRHP/RHP, exchange disclosures (BSE/NSE, SEC EDGAR for US), auditor's reports, earnings-call transcripts.
2. Regulators and official data: SEBI, RBI, MCA, DGCA, TRAI, CCI, NCLT orders, ministries, IATA/industry bodies, World Bank/IMF for macro.
3. Reputable financial press (Business Standard, Mint, ET, Reuters, Bloomberg, FT) for timeline, quotes and context.
4. Never cite forums, Telegram, unsourced YouTube, or AI-generated summaries as a source.

Cover, at minimum:
- **Industry economics**: size and growth (CAGR), structure (market share, concentration), cost structure, capital intensity, pricing power, cyclicality, regulation, Porter's Five Forces, industry ROIC vs WACC or margin history, and the graveyard (who failed and why).
- **Company history**: founding, owners/promoters, key decisions, turning points, with exact dates.
- **Financials over the full arc** (at least 5–10 years where available): revenue, EBITDA, PAT, margins, cash and equivalents, debt, net worth, operating cash flow, free cash flow, working capital, capex/leases, share count/dilution, promoter holding and pledges.
- **Forensic checks**: other income and its makeup, exceptional items, liability write-backs, related-party transactions, contingent liabilities, receivables quality, capitalised costs, auditor opinion type (unqualified / qualified / adverse / disclaimer), emphasis of matter, going-concern notes, auditor resignations, restatements, regulatory actions.
- **Valuation and market view**: market cap, EV, P/E, EV/EBITDA, P/B vs peers, stock price at key moments, big investor entries/exits.
- **External shocks**: commodity prices, FX, rates, pandemics, regulation, competitor collapses.
- **Present day and what's next**: latest results, fundraising, legal cases, rumours (labelled as such), and stated plans.

### Fact sheet (mandatory)
Keep a working file `facts.csv` with one row per figure: `metric, value, unit, period, entity, source_title, source_url, page_or_table, accessed_date, notes`. Charts and claims may only use numbers from this file. If a figure can't be sourced, drop it or label it as an estimate, and say how it was estimated.

Conventions:
- Indian companies: fiscal year ends in March. Label as FY24 (Apr 2023–Mar 2024), never as a bare "2024" that could mean a calendar year. State the convention once on an early slide.
- Currency: ₹ crore for Indian figures (₹1 lakh crore = ₹1,00,000 crore). Convert USD at the rate for the relevant date, and state the rate. Keep units consistent within a chart.
- Prefer consolidated figures. Say "standalone" when you use standalone figures.

## 3. Analysis: compute, don't eyeball

Run all arithmetic in code (Python): growth rates, CAGRs, margins, ratios, "X times" multiples, percentage changes, and adjusted vs reported profit. Save the script. Typical high-value analyses:
- Revenue growth vs cost-line growth (shows operating leverage turning against the company).
- Reported vs adjusted profit (strip write-backs, one-offs and other income).
- Cash vs commitments (cash vs daily burn, cash vs order book, cash vs debt due).
- Cash runway = cash ÷ monthly burn.
- Ownership changes over time and who funded the losses.
- Peer comparison on 4–6 metrics (liquidity, margins, leverage, utilisation, valuation).
- A simple unit-economics breakdown (e.g. revenue and cost per seat-km, per order, per user).

Sanity-check every headline number: does the multiple match its two inputs? Do segment percentages sum to ~100%? Does the same metric show the same value everywhere it appears?

## 4. Story architecture

Length is driven by the story: typically 40–90 slides. Every slide must earn its place. Use this spine and adapt it to the topic:

1. **Cold open (1–3 slides)**: the most shocking current fact or headline ("Flights halted", "Auditor resigns"). No context yet.
2. **The contrast (1–2)**: "But it wasn't always like this." Then/now charts (market share, fleet, valuation, users).
3. **The setup question**: "What happened to X?" in a punchline banner.
4. **Understand the arena first (6–12)**: why this industry is hard or easy. Famous quotes (verified), structural problems one per slide ("Problem 1: …"), the growth story, the graveyard, Porter's Five Forces table, profitability data, current market structure. End with the insight: "Industry growth ≠ industry profitability" or its equivalent.
5. **Origin (3–5)**: founding, the business model's pillars, the early tailwind.
6. **Acts (each 5–12 slides)**: rise → decision → consequence. Each act gets:
   - a decision slide (what management chose, and the before/after comparison table),
   - evidence charts,
   - the mechanism (why it hurt or helped, e.g. expense growth vs revenue growth),
   - a cliffhanger transition ("And that is exactly what happened…", "Then came the biggest shock").
7. **The forensic reveal (3–6)**: the thing most viewers missed: adjusted vs reported profit, the auditor's opinion, related-party flows, cash that isn't really there. Explain the accounting concept in one slide (e.g. the four audit opinion types) before applying it.
8. **Present day (2–5)**: the latest numbers, fundraising, legal or regulatory status, rumours (clearly labelled as reports, with the source and date).
9. **Both sides (1–2)**: the bull case vs the bear case, or management's claim vs the auditor's/critics' view, presented fairly.
10. **Open question (1)**: a genuine, debatable question for the comments ("Should airport operators be allowed to own airlines?", "Would you invest at this valuation?").
11. **Master summary (1–2)**: the whole story in 6–8 short paragraphs or a visual timeline.
12. **Lessons / framework (1–2)**: 3–5 transferable investor lessons (e.g. "Growth funded by a weak balance sheet is fragile").
13. **Sources slide(s)**: a full list of sources.
14. **Outro**: Offensive Brat CTA (subscribe, comment your answer).

### Hooks and open loops
- Open each act with a hook: a startling number, a reversal ("Finally, a profit… but something was fishy"), a famous quote, or a question.
- Keep 2–3 open loops running ("Remember this ₹58 crore profit — we'll come back to it"), and pay each one off later.
- Use transition slides sparingly but deliberately: one big line, no chart.
- Tone: sharp, witty, irreverent, a little savage, in the spirit of the channel name. Light Hinglish punchlines are fine where natural. Roast **decisions and numbers**, not people's identity. Never use slurs or stereotypes, and never make unsourced allegations of fraud or crime against real people. Say "the auditor flagged" or "reports allege", with a source. Keep opinions clearly framed as opinions.

## 5. Slide rules

- **Action titles**: each title states the takeaway in ≤ 12 words ("While revenue grew, profitability was hit hard"), never a label ("Revenue FY10–14").
- **One idea per slide.** At most 2 charts, or 1 chart + 1 text block, or 1 table.
- **Punchline banner**: an optional bottom banner with the "so what" in one line.
- **Every chart has**: a title, units (₹ crore, %, count), periods on the axis in FY format, values labelled directly on bars/points, and a source line that matches the actual source of *that* data. Bar charts start at zero. Don't use dual axes unless necessary. Use negative values below the axis in the alert colour.
- **Chart choice**: trend = line or column; then vs now = two bars; composition = stacked bar or a donut with ≤ 6 slices; comparison across companies = horizontal bar; flow of events = timeline or numbered stages; cause-effect loop = cycle diagram.
- **Quotes**: only verified quotes, kept short, with attribution and date. Paraphrase otherwise.
- **Tables**: for audit items, decision comparisons, Porter's forces, and peer metrics. Keep them ≤ 7 rows.
- **Images**: do not use company logos, photos of real people, film/TV stills, or copyrighted images. Use names in text, icons, and simple shapes.
- **Speaker notes**: write the voice-over script for every slide (60–150 words). This is the narration for the video: conversational, with the hook line first.

## 6. Branding: Offensive Brat

First, check whether an Offensive Brat **Design System** artifact exists (via the Artifact tool's list of artifacts by type "Design System"). If it does, use it and it overrides the defaults below. Otherwise, use these defaults:

- **Wordmark**: "OFFENSIVE BRAT" in bold uppercase, top-right of every content slide. Footer left: "YouTube · Offensive Brat". Footer right: slide number.
- **Palette**: background #0F0F12 (near-black); primary text #F4F4F0 (off-white); accent #FF3B30 (signal red: banners, key bars, negative values); secondary accent #FFC83D (amber: highlights, the one number that matters); neutral #8A8A93 (gridlines, secondary series); positive #2ECC71 (used sparingly for gains).
- **Type**: headlines in a heavy grotesk (Archivo Black / Inter Black), body and charts in Inter. Titles are large and left-aligned or centred consistently.
- **Motifs**: rounded-corner chart cards with a thin off-white border; a red punchline banner; a subtle grid texture on the background; amber circles to highlight a key number.
- **Cover**: a big provocative title ("The Rise and Fall of X" / "X: Genius or Scam?"), a subtitle with the central question, the Offensive Brat wordmark, and the as-of date.
- **Outro slide**: "What's your take? Comment below 👇", the open question repeated, and "Subscribe to Offensive Brat".

## 7. Build

1. Research and analysis come first, with `facts.csv` and the analysis script done, **before** opening any deck template.
2. Write a slide-by-slide outline (`outline.md`): slide number, action title, content/chart spec, data rows from `facts.csv`, source, and a speaker-note draft. Send the outline to the user only if they are watching and the topic is contentious. Otherwise proceed.
3. Have the Artifact tool list the available types. If a **Slides** type exists, create the deck from it and follow the instructions it returns: charts as live data where the type supports it, speaker notes in the type's notes field. If no Slides type exists, or the user asked for a .pptx, load the `pptx` skill and build a PowerPoint file. Load the `dataviz` skill before building charts.
4. Build in stages (act by act), not in one pass.

## 8. Verify (never skip)

Before delivering, run a verification pass, ideally by a separate agent that didn't build the deck:
- Recompute every derived number (multiples, CAGRs, % changes, adjusted profit) from `facts.csv` in code.
- Check every chart's source line matches the source in `facts.csv` for those exact data points.
- Check consistency: the same metric has the same value across slides; FY labels are consistent; units match.
- Check that time-sensitive claims ("currently", "latest", "now") are true as of the as-of date.
- Check that every claim about wrongdoing is attributed and sourced.
- Open/render the deck, and check for overflowing text, unreadable charts, and broken layouts.
Fix everything found, then deliver.

## 9. Deliver

Reply briefly with:
- one line on the angle and the slide count,
- any figures that couldn't be verified or were estimated,
- a YouTube package: 3 title options, a thumbnail text idea (≤ 4 words), a description with chapter timestamps by act (approximate, from the speaker notes at ~140 words/min), and the source list,
- one natural next step (e.g. "Want a quiz deck or a 2-page summary for the description?").