# Wealth Radar · Commercial Opportunity Engine
Independent Data & Detours portfolio project for commercial growth and executive engagement in wealth management technology. No claim of access to private company data.

## Run the demo
Open `index.html` in a browser. All UI and seed data are embedded; no dependencies or key needed. For hosted refresh testing: `python -m http.server 8000` in this directory, then visit `http://localhost:8000`. Deploy this directory to GitHub Pages or Cloudflare Pages as a static site. Build after editing the template, engine or seed: `python scripts/build.py`.

## Suggested walkthrough
1. Quarter: base scenario $1M target, $400K closed, $300K expected pipeline; $300K gap, $1.2M unweighted qualified pipeline, 5 bookings and 25 outreach actions/week. Sales cycle exceeds time remaining, so prioritize existing pipeline.
2. Radar: 29 real firm records and 8 manually source-checked signals. Customer status is unknown until verified; exclusions can be set manually. Open Wealthspire to see two recent developments and scoring. Research priority is not buying intent. Unknown customer status requires verification.
3. Action plan: add selected accounts, view source-grounded rule-based briefs and draft outreach; no messages are sent. Manual relationship status and notes remain in local storage.
4. Switch to synthetic demo outcomes. Event ROI: $60K cost, $280K sourced ARR, $120K unique influenced-only ARR, $180K attributed won ARR, -50% realized contribution ROI. Outcomes do not belong to real firms. Edit opportunity IDs and log touchpoints. A meeting ID is stable across booking/attendance; opportunity ID is stable across progression.
5. Advisor value: scenario of hours saved, redeployment, held meetings, expected funded clients, AUM and annualized fee revenue. AUM is customer value, never software vendor revenue.
6. Data & methodology: evidence review, imports, exports and explicit score weights. Workspace state is browser-local; export JSON before changing devices or clearing storage. Import trusted local files only. No authentication or multi-user access.

## Refresh public firm data (optional)
The SEC monthly roster is published at https://www.sec.gov/data-research/sec-markets-data/information-about-registered-investment-advisers-exempt-reporting-advisers . The December 2026 registered adviser archive is `https://www.sec.gov/files/investment/data/other/information-about-registered-investment-advisers-exempt-reporting-advisers/ia120126.zip`. Download it manually, or run the script with the HTTPS URL and a descriptive `--user-agent 'Name contact@example.com'`. The network was blocked in the build environment; live SEC header mapping has not been validated. The parser prints detected headers and refuses to fabricate data if no qualifying rows match. For variants, normalize to CSV headers `crd,name,state,aum_billion,clients,advisors` (or edit aliases). RAUM in billions, clients are individuals, advisors should be consistently defined. Screen requires US location, RAUM >= $100M and a financial planning flag or >=100 individual clients. This is a coarse research filter, not a validated ideal customer profile for any particular vendor.

```sh
python scripts/refresh_sec.py ia120126.zip --as-of 2026-12-01 --limit 150
python scripts/compare_snapshots.py current.json previous.json --output data/refresh.json
```

Import the resulting `data/refresh.json` in the browser, or host it and use Load hosted refresh. Seed IDs are name-based; SEC IDs are CRD-based. Matching firms across legal entities and parent groups requires manual mapping; duplicates can exist and customer exclusions must be reconciled after import. Snapshot comparison uses CRD and comparable fields only; AUM change is not organic growth.

## Automated signals and optional AI
`python scripts/scan_signals.py --input data/seed.json --output data/refresh.json` fetches the configured RSS feeds for three starter accounts, matches aliases and classifies title keywords. Candidates are unverified until approved in UI. Add more feeds/aliases in `data/feeds.json`. The included GitHub Actions workflow runs weekly after enabling Actions and granting repository write permissions. For nested project folders, adjust workflow paths or run from project root. Network feeds were not tested live here; no scheduled workflow has been enabled. Run manually and inspect output. Refresh publication may require separate deployment trigger depending on hosting configuration.

Optional offline LLM briefs (requires API key, internet and API billing; never place keys in a public repo or browser):
```sh
export OPENAI_API_KEY='your-key'
python scripts/briefs.py --input data/seed.json --output data/refresh.json --limit 5
```
Only public firm fields and verified signals are submitted. API output appears as a review-required AI draft after import. Default browser briefs are deterministic, not LLM-generated. Model configurable with `--model`; live API execution not tested. Use input/output paths carefully so you do not overwrite an existing refresh. Do not submit private notes or workspace exports to the script.

## Attribution definitions and limits
Event cohort based on event dates; activities within selected day window. Sourced ARR credited to one explicit source event with linked engagement and creation in window. Influence requires linked progression for an existing opportunity; per-event influence is non-additive. Portfolio influenced-only excludes opportunities sourced within selected cohort. Won ARR credit assigned to source or earliest qualifying influence within cohort, not a causal estimate; across different cohort selections credit can change. Later wins are included as event cohort outcomes, not quarter-close bookings. Pipeline is historical generated/influenced amount, including subsequent won/lost opportunities, not current open pipeline. ROI = (recorded attributed realized contribution profit − event cost) / event cost; no cost means undefined. Costs/profit in $K; no realized contribution should be invented from ARR. The planner manually accepts closed/forecast ARR; it does not automatically add cohort outcomes. No actual CRM or financial integration.

## Tests
`node tests/test_engine.js` and `python tests/test_data.py` test core formulas, deduplication, canonical CSV normalization and RSS fixture detection. Browser smoke test performed with Chromium using embedded HTML content: all six screens rendered without JS errors, public/demo switching and metric checks passed. File URL navigation blocked by test environment; hosted deployment not tested. 

## Source data
Seed is a selected subset of public firm-level factual data, not a complete market map or a reproduction of a ranking. Sources, dates and unknowns are included in each record. Published RAUM and individual client counts from 2026 InvestmentNews analysis of Form ADV filings with differing filing dates. Company announcements provide commercial signal evidence; check links in-app. Source records are as of December 16, 2026. No invented CRDs, prior AUM or advisor headcounts. Scores and commercial inputs are illustrative hypotheses. Customer exclusions are configurable and require verification against the adopting organization’s own records.

## Data & Detours repository placement
This project lives in `wealth-growth-engine/` to preserve existing links. Run local commands from this directory. The bundled workflow is inactive in this nested directory; to enable it, move `wealth-growth-engine/.github/workflows/refresh.yml` to the repository root `.github/workflows/` after reviewing its permissions. Its working directory is already configured for this layout.
