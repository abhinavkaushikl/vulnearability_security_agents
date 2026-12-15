<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img alt="Website Security & Performance Assessment System" src="assets/banner-dark.svg">
  </picture>
</p>

<p align="center">
  <img src="assets/badges/controls.svg" alt="144 controls">
  <img src="assets/badges/automatable.svg" alt="25 of 144 automatable">
  <img src="assets/badges/llm.svg" alt="qwen3 local">
  <img src="assets/badges/safety.svg" alt="passive by default">
  <img src="assets/badges/tests.svg" alt="116 tests passing">
</p>

<p align="center"><b>
  <a href="#the-honest-headline">The honest headline</a> ·
  <a href="#install">Install</a> ·
  <a href="#run">Run</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#the-user-behaviour-agent">Behaviour agent</a> ·
  <a href="#results-carry-two-vocabularies">Results</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#test">Test</a> ·
  <a href="#safety">Safety</a>
</b></p>

An agentic assessment system that drives a real browser against a website,
evaluates it against the **144-control rule pack** in [`Rules/`](Rules/),
measures performance under several network profiles, and writes a structured
report.

`Rules/` is the source of truth. **No security rule is hardcoded** — adding a
Markdown file adds controls with zero code change.

> **Read [`CLAUDE.md`](CLAUDE.md)** for the full architecture and module
> reference — this README is the short version.

<table>
<tr>
<td width="25%" valign="top">

**📋 Rules, not code**

17 families, 144 controls, parsed from GFM tables in [`Rules/`](Rules/). A new
family is a new Markdown file — the loader never changes.

</td>
<td width="25%" valign="top">

**🧭 Honest coverage**

102 of 144 controls can't be proven from a browser. The system says
`UNKNOWN` with a reason instead of inventing a verdict.

</td>
<td width="25%" valign="top">

**🧪 Anti-fabrication gate**

Every `PASS`/`FAIL` is checked against the actual evidence text. An
ungrounded verdict is downgraded in code, not by asking the model nicely.

</td>
<td width="25%" valign="top">

**🧍 A second agent**

The same repo ships a [User Behaviour Agent](#the-user-behaviour-agent) — an
autonomous visitor that scores what a real person would experience.

</td>
</tr>
</table>

---

## The honest headline

The rule pack is an enterprise e-commerce audit baseline, not a list of
website checks. Of its 144 controls, its own `Auto?` column marks:

```
 25  P     passive automation possible          ███▌
 17  P/M   hybrid — partial browser evidence    ██▍
 96  M     needs staging / authorized testing   █████████████▌
  6  No    not provable from a website at all   ▊
```

**102 of 144 are unreachable from any browser.** This system loads all of
them, evaluates what the evidence supports, and returns `UNKNOWN` *with a
stated reason* for the rest. It reports coverage, not a score — because the
pack says so itself:

> `PCI-10`: *"Never treat a web header/SSL scan as proof of PCI compliance."*

---

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

Optional local model — improves coverage, but the system runs without it:

```bash
ollama pull qwen3-coder     # any qwen2.5-coder / qwen2.5 build also works
```

## Run

```bash
# Print the plan and the exact request budget WITHOUT touching the target
python -m app.main --url https://example.com --dry-run

# Full assessment
python -m app.main --url https://example.com

# Subset
python -m app.main --url https://example.com \
    --families NET,WEB --network-profiles fast,3g --iterations 2 --skip-performance
```

| Flag | Effect |
|---|---|
| `--url` | target (required) |
| `--config`, `--policy` | YAML paths (default `config.yaml`, `policy.yaml`) |
| `--network-profiles` | e.g. `fast,4g,3g,slow` |
| `--families` | evaluate a subset, e.g. `NET,WEB` |
| `--skip-performance` | security only |
| `--no-llm` | deterministic only; unreachable controls become `UNKNOWN` |
| `--headed` | show the browser |
| `--output` | report directory override |

Exit codes: `0` completed/partial · `1` failed · `2` bad URL · `3` LLM
required but absent · `4` blocked by the target · `130` interrupted.

Output lands in `artifacts/<assessment_id>/` — Excel workbook, screenshots,
logs.

### The web interface

The same pipeline, driven from a browser instead of a terminal — one portal
offering both agents (Security here, [Behaviour](#the-user-behaviour-agent)
below):

```bash
python -m app.api.server        # API on 127.0.0.1:8000  <- the entry point
cd web && npm run dev           # interface on :3000
```

Built on Next.js 15, React 19 and Tailwind 4. With
`NEXT_PUBLIC_AGENTQA_API` unset, the interface falls back to a local
simulation with hardcoded findings — for design work, never a result.

---

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="pipeline diagram" src="assets/banner-dark.svg">
</picture>

```
LOAD_RULES → PLAN → COLLECT_EVIDENCE → ┬→ EVALUATE (parallel, zero traffic)
                                       └→ PERFORMANCE (sequential, owns network)
                                          → AGGREGATE → PERSIST
```

* **One instrumented page load** feeds 15 of 22 evidence collectors. A full
  run is ~17 page-equivalent hits — quieter than one human browsing session.
* **The LLM never drives the browser** and never computes a statistic. It
  interprets Markdown rules (cached forever), judges evidence, and writes
  prose.
* **Rule evaluations run in parallel** because they read a frozen in-memory
  bundle. **Network profiles run in series** because they share one uplink —
  running them concurrently would measure contention, not the profile.
* **A verdict citing evidence that was never collected is rejected** by a
  deterministic post-check in Python and downgraded to `UNKNOWN`.

<details>
<summary><b>One rule governs the layout</b> — reasoning and execution never touch the browser at the same level</summary>

```
Markdown row
   → SecurityRule                 (positional table parse)
   → RuleInterpretation           (LLM, cached on content_hash)
   → evidence projection          (generic, keyed by CollectorCode)
   → LLM proposal                 (rule text + projected evidence)
   → deterministic validation     (Python — the important stage)
   → SecurityResult
```

There is no `if control_id == "WEB-01"` anywhere in `app/`. ~102 of 144
controls resolve to `NOT_TESTABLE` with **zero** LLM calls, driven entirely
by the pack's own `Auto?` column. **LLM calls per run (warm cache):** ~42
evaluations + 1 summary.

See [`CLAUDE.md` §3](CLAUDE.md#3-architecture) for the full module-by-module
walkthrough.

</details>

## The User Behaviour Agent

A second product surface, sharing nothing with the security assessment but
the browser, the LLM provider, the traffic budget and the safety layer.
`Rules/` is not consulted here at all — it answers a different question.

| | Security assessment | User Behaviour Agent |
|---|---|---|
| asks | is this control satisfied? | what would a real user experience? |
| source of truth | `Rules/` — 144 controls | the site itself |
| interaction | one instrumented page load | an autonomous session, ~20–60 actions |
| output | coverage, per-control verdicts | a UX score, findings, a journey |
| entry points | `python -m app.main` · `POST /analyze` | `python -m app.behaviour` · `POST /behaviour` |

```bash
python -m app.behaviour --url https://example.com
python -m app.behaviour --url https://example.com --dry-run   # plan + budget only
python -m app.behaviour --url https://example.com --no-llm     # deterministic
```

```
OBSERVE → UNDERSTAND → PLAN → DECIDE ⇄ ACT → MEASURE → OBSERVE AGAIN
                                                 │
                                        expected? ── no → ADAPT ──┐
                                            │ yes                │
                                            └────────── REPORT ◄──┘
```

<details>
<summary><b>What the agent will not do</b></summary>

A classifier (`app/behaviour/safety.py`) decides this once, per element,
before the model ever sees the page.

* **FORBIDDEN, never dispatched:** place order · buy now · pay · transfer
  funds · delete · close account · cancel an order · unsubscribe · empty the
  cart · reset password · publish · post a comment · send a message · any
  credential, card or identity field.
* **SENSITIVE, approached and never completed:** sign in · sign up ·
  checkout · contact forms · start a trial.
* **No form is ever submitted**, except a search box the agent fills from
  the site's own words. Off-site links are inventoried and never followed.

Scoring (`app/behaviour/scoring.py`) covers seven components — Interaction
Speed, Navigation, Responsiveness, Visual Experience, Accessibility,
Interaction Reliability, Scroll Experience — and a component with no
observations scores `None` rather than zero. See
[`CLAUDE.md` §15](CLAUDE.md#15-the-user-behaviour-agent) for the full loop,
the four clocks, and nine recorded gaps/decisions.

</details>

## Results carry two vocabularies

The pack defines six result values; the delivery contract wants four. Both
are persisted, so a reader can always tell *"we looked and could not
decide"* from *"this is out of scope for a browser."*

| Pack-native | Contract |
|---|---|
| `PASS` / `FAIL` / `N/A` | `YES` / `NO` / `NOT_APPLICABLE` |
| `WARN` / `NOT_TESTABLE` / `INFORMATIONAL` | `UNKNOWN` |

## Configuration

`config.yaml` — browser, traffic limits, network profiles, LLM, storage.
`policy.yaml` — organizational thresholds the pack references but never
defines (HSTS max-age, TLS baseline, performance SLOs). Unset thresholds
produce `WARN` rather than a fabricated verdict.

## Test

```bash
pytest                    # 116 tests
pytest tests/unit         # no network, no browser
pytest tests/integration  # real Chromium against a LOCAL fixture site only
```

Integration tests bind `127.0.0.1` and never touch a public website.

---

## Safety

Authorized, defensive, passive by default. This system does **not**
implement exploitation, brute force, credential attacks, authentication
bypass, DoS, CAPTCHA solving, anti-bot evasion, IP rotation or crawling. It
submits no forms and attempts no logins in passive mode.

If a target challenges or rate-limits the assessment, it **stops, records
the response, and reports it** — there is no bypass path in the code.

`GOV-02` requires written authorization before active testing. **Assess only
targets you are authorized to test.**

---

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/footer-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/footer-light.svg">
    <img alt="" src="assets/footer-dark.svg">
  </picture>
</p>
