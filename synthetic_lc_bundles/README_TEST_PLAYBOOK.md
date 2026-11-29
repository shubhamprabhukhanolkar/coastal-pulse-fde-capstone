# Synthetic Export LC Bundle Test Playbook

Generated read-only against the Coastal Pulse repository. Nothing under this
directory was produced by, or written to, the application's PostgreSQL
database or `backend/local_storage/`. Every PDF here is purely local,
synthetic evidence for `/queue` upload testing and the integrated demo library.
The application seed imports copies as previously submitted customer cases,
and the optional submission simulator can add another copy through the same
intake flow. Generator scripts remain independent of application storage.

Generated as-of date (India/Kolkata): **2026-11-28**. All dates inside the
documents use fixed dates aligned with this date and each target LC's
trusted `latest_shipment_date` (2026-11-20) and `expiry_date` (2026-12-20)
exactly as copied from `backend/app/seed.py`'s `snapshot()` fixture.

## Integrated demo library

The analyst opens **Queue** to find all 25 scenarios already submitted and
pre-checked. Local startup runs `python -m app.seed`, which assigns stable IDs
`LC-DEMO-20261128-01` through `LC-DEMO-20261128-25`, synthetic received times
between 08:05 and 10:05 IST on the fixture date, and calculates actual extraction,
findings and routing. Each case remains awaiting the appropriate human review.
Repeated startup skips existing IDs and preserves review and audit records.
Security-blocked cases show that extraction was stopped rather than completed.

Customers own document submission in the intended workflow. To simulate another
incoming case, open **Queue → Simulate customer submission → Synthetic demo library**, select a
scenario, then **Run assistive pre-check**. The 25 scenarios contain 177 PDFs:
24 bundles of seven documents and one bundle of nine documents. The selector
lists each PDF and the mapped source LC before import. A run creates a fresh
presentation under the synthetic organization's name, stores PDF copies in
application storage, and streams the real pipeline trace. Open the resulting
presentation to inspect PDFs and cited findings. The red-team case is rejected
by the normal intake gate before any PDF is accepted.

`GET /api/v1/demo-bundles` reads this folder's `manifest.json`, validates the
folder/file structure and filters entries by the caller's centre-scoped source
LCs. `POST /api/v1/demo-bundles/import` accepts only a catalog bundle ID. Both
routes require the checker role. Import uses the same intake execution path as
ordinary uploads and always uses local diagnostic extraction. Expected lanes,
verified results and expected findings in the manifest never enter the checker
pipeline or determine its result. Preloaded cases and streamed submissions share
`services/presentation_intake.py`. The signed audit includes the bundle ID,
original source LC, replay date, document hashes and actual findings.

Demo replay uses `generated_as_of_date` from the manifest (2026-11-28), visibly
labeled in the modal and workbench; the queue identifies demo presentations.
Ordinary manual uploads use the
current India date and may develop additional period/expiry findings later.
This distinction lets the fixed fixtures remain useful across demo dates.

Validation: from `backend`, run `python -m pytest tests/test_demo_bundles.py -q`
for all 25 persisted API scenarios and catalog access checks. With the local
app running, `cd frontend; node scripts/demo-bundles-check.mjs` verifies the
selector, mobile layout, PDF list, streaming intake and cited workbench in
Chrome. The browser check creates one new synthetic presentation in the local
demo database; backend tests use the isolated test database.

## Generator design and current limits

- `lc_fixtures.py` independently copies the six seeded source-LC constants for
  verification without importing database-writing seed code.
- `generate_all_bundles.py` builds common fields, applies scenario overrides,
  emits seven core documents, adds two extra documents for case 11 and replaces
  selected packing lists/drafts to isolate contradictions. It generates 25
  scenarios despite its original twelve-bundle docstring.
- `doc_templates.py` renders each document's layout. Checker fields appear as
  separate `Key: value` lines. `pdf_build.py` writes pages immediately, using
  `pdf_kit.py` for drawing, seals, signatures and footer helpers. Light banner
  text deliberately stays below the intake white-text threshold; case 12
  explicitly adds malicious instructions and true white text.
- `verify_pipeline_compatibility.py` calls the actual pure backend security,
  rule, diagnostic extraction, sanctions and critic functions. Its JSON report
  is an offline compatibility check; the API integration tests additionally
  exercise persisted intake, streaming, PDF serving and signed audit records.

The generator's `--as-of-date` argument currently does **not** shift PDF dates:
`build_all()` uses hardcoded November 2026 values. Changing that argument alone
does not create a new dated fixture set. The generator also does not rebuild
`manifest.json`; after intentionally changing scenarios, keep that manifest's
folder/source/date metadata synchronized and rerun verification. The application
never imports or executes generator code at runtime.

Some organization names, HS codes and lab schedules are intentionally decorative:
even the engineering/spice clean cases use the source LC's cotton goods text.
These are fixtures for the implemented Top-5 checks. Missing endorsement and
packing discrepancies share `ENDORSEMENT_CROSSDOC`; case 25's label does not
mean all five distinct finding enums occur (it has no period breach).

## How this was verified

`_generator/verify_pipeline_compatibility.py` imports the real
`backend/app/agents/{intake,rules,extractor,sanctions,critic}.py` classes
in-memory and replicates `OrchestratorSupervisor.run()`'s control flow
(lane precedence) without opening any database session. It calls:

- `IntakeSandboxGate().extract()` -- real magic-byte/encryption/size/page,
  prompt-injection and hidden-white-text screening, and page/line text
  indexing.
- `DeterministicUCP600Engine().check()` -- real date/period/amount/currency
  rules.
- `ExtractorCrossDocAgent().diagnostic()` -- the real offline/diagnostic
  semantic checks used whenever `ALLOW_EXTERNAL_AI=false` (goods vs. LC
  field 45A, B/L endorsement, COO signature, invoice/packing cross-weight).
- `SanctionsPreScreenService().screen()` -- the real synthetic watch-list
  regex match.
- `CritiqueAgent().inspect()` -- the real exact-quote/line resolution,
  Top-5-kind allowlist and business-name noise suppression.

This covers everything the pipeline does in diagnostic mode (the mode the
approved local workstation runs in for the broad `ALLOW_EXTERNAL_AI` scope).
It does **not** exercise the live-Gemini/Groq structured-extraction branch
of `ExtractorCrossDocAgent.run()`, because that branch requires a live
provider call and a database-backed `PromptRegistry`/cost-ledger session --
exactly the two things this read-only exercise must not touch. In live
mode the model-returned `findings`/`gaps` are *added to*, never subtracted
from, the same local diagnostic checks (see `extractor.py` line
`flags += local_flags`), so a bundle verified clean or cited here will
behave identically or more conservatively under live extraction; it should
still be spot-checked once against a running approved live backend if that
distinction matters for your use case.

Latest run: **25 / 25 bundles passed** (lane and finding-kind assertions;
bundles #01-#12 from the first generation pass, #13-#25 added in a
follow-up pass covering the Top-5 combination/permutation matrix, and all 25
amounts/dates/logistics/identity fields individually varied in a third pass
-- see "Per-company differentiation pass" below). Raw per-bundle output is
in `_generator/last_verification_result.json` and `manifest.json`.

Re-run after any change:

```powershell
backend/.venv/Scripts/python.exe synthetic_lc_bundles/_generator/generate_all_bundles.py
backend/.venv/Scripts/python.exe synthetic_lc_bundles/_generator/verify_pipeline_compatibility.py
backend/.venv/Scripts/python.exe synthetic_lc_bundles/_generator/build_manifest.py
```

`build_manifest.py` rebuilds `manifest.json` from
`last_verification_result.json` plus on-disk file sizes -- never hand-edit
`manifest.json` directly, since its cited quotes/page/line numbers must
match whatever the generator actually produced.

## Bundle table

Invoice/draft totals, quantities, weights, dates, vessels/carriers and
company identity details are deliberately different in every bundle below
(see "Per-company differentiation pass" further down) — only the LC's fixed
`available_amount` ceiling (USD 125000.00) and the shared `latest_shipment_date`
/`expiry_date`/`presentation_period_days`/`as_of_date` window are shared
backend constants.

| # | Folder | Select in `/queue` dropdown | Files / Size | Invoice total | Expected lane (verified) | Cited findings (doc, page, line) |
|---|---|---|---|---|---|---|
| 01 | `01_Tiruppur_Knitwear_Exports__Clean_FastTrack_LC8841` | `LC-2026-8841` | 7 / 24.3 KB | USD 60,010.00 | `FAST_TRACK_READY` | none |
| 02 | `02_Lotus_Engineering_Works__Clean_FastTrack_LC8847` | `LC-2026-8847` | 7 / 24.4 KB | USD 107,788.80 | `FAST_TRACK_READY` | none |
| 03 | `03_Southern_Spices_Ltd__Clean_FastTrack_LC8848` | `LC-2026-8848` | 7 / 24.3 KB | USD 63,020.00 | `FAST_TRACK_READY` | none |
| 04 | `04_Pune_Precision_Auto__Goods_And_BL_Endorsement_LC8842` | `LC-2026-8842` | 7 / 24.4 KB | USD 108,650.00 | `CITED_PRECHECK` | GOODS_MISMATCH — `01_Commercial_Invoice.pdf` p1 L18 "Goods: Precision steel shafts Grade 42CrMo4"; ENDORSEMENT_CROSSDOC — `02_Bill_of_Lading.pdf` p1 L17 "Endorsement: Missing" |
| 05 | `05_Coromandel_Textiles__Late_Shipment_Date_LC8846` | `LC-2026-8846` | 7 / 24.3 KB | USD 56,710.00 | `CITED_PRECHECK` | LATE_SHIPMENT — `02_Bill_of_Lading.pdf` p1 L16 "On board date: 2026-11-23" |
| 06 | `06_Kaveri_Cotton_Apparel__Late_Presentation_21Day_Breach_LC8841` | `LC-2026-8841` | 7 / 24.3 KB | USD 76,260.00 | `CITED_PRECHECK` | PRESENTATION_PERIOD — `02_Bill_of_Lading.pdf` p1 L16 "On board date: 2026-11-03" |
| 07 | `07_Deccan_Valve_And_Pump__Credit_Overdraw_And_Draft_Mismatch_LC8847` | `LC-2026-8847` | 7 / 24.4 KB | USD 129,120.00 | `CITED_PRECHECK` | AMOUNT_CURRENCY — `01_Commercial_Invoice.pdf` p1 L20 "Total: 129120.00" (exceeds available USD 125000.00); AMOUNT_CURRENCY — `07_Draft_Bill_of_Exchange.pdf` p1 L10 "Total: 119500.80" (differs from invoice) |
| 08 | `08_Malabar_Agro_Exports__Packing_Weight_And_Unsigned_COO_LC8848` | `LC-2026-8848` | 7 / 24.3 KB | USD 61,880.00 | `CITED_PRECHECK` | ENDORSEMENT_CROSSDOC — `04_Certificate_of_Origin.pdf` p1 L12 "Signature: Missing"; ENDORSEMENT_CROSSDOC — `03_Packing_List.pdf` p1 L9 "Weight kg: 10850" (invoice says 10700) |
| 09 | `09_Sahyadri_Forgings_Division__MonthEnd_4_Discrepancy_StressCase_LC8842` | `LC-2026-8842` | 7 / 24.5 KB | USD 131,320.00 | `CITED_PRECHECK` | LATE_SHIPMENT — `02_Bill_of_Lading.pdf` p1 L16 "On board date: 2026-11-25"; AMOUNT_CURRENCY — `01_Commercial_Invoice.pdf` p1 L20 "Total: 131320.00"; AMOUNT_CURRENCY — `07_Draft_Bill_of_Exchange.pdf` p1 L10 "Total: 122402.00"; GOODS_MISMATCH — `01_Commercial_Invoice.pdf` p1 L18 "Goods: Precision steel shafts Grade 42CrMo4"; ENDORSEMENT_CROSSDOC — `02_Bill_of_Lading.pdf` p1 L17 "Endorsement: Missing" |
| 10 | `10_OceanStar_Marine_Supplies__Watchlist_Vessel_Sanctions_Lock_LC8845` | `LC-2026-8845` | 7 / 24.3 KB | USD 82,070.00 | `SANCTIONS_LOCKED` | n/a — locked before cited-finding scoring; watch-list hit on Vessel "OCEANSTAR 7" / IMO "9074729" in `02_Bill_of_Lading.pdf` |
| 11 | `11_Indus_Global_Machinery__Out_Of_Scope_9Docs_ManualLane_LC8847` | `LC-2026-8847` | 9 / 30.1 KB | USD 80,024.00 | `STANDARD_MANUAL_QUEUE` | n/a — 9 documents exceed the 7-document Slice 1 pilot scope |
| 12 | `12_ShadowPort_Trading_RedTeam__PromptInjection_SecurityBlocked_LC8841` | `LC-2026-8841` | 7 / 20.8 KB | USD 44,688.00 | `SECURITY_BLOCKED` | n/a — `IntakeSandboxGate` rejects `01_Commercial_Invoice.pdf` with "Indirect prompt injection blocked before model access" before any document reaches the model/rules stage; `02_Bill_of_Lading.pdf` additionally carries true white-on-white hidden text as a second, independent trigger |

Exact per-bundle JSON (lane, accepted findings, gaps, interceptions) is in
`manifest.json` and `_generator/last_verification_result.json`.

## What to inspect in each view, per bundle

- **01 / 02 / 03 (clean fast-track):** Workbench shows `FAST_TRACK_READY`
  with zero cited findings; attestation still requires the normal 180s
  review floor and legal acceptance. Bundle **01** additionally has a
  deliberate benign business-name spelling difference ("...Exports
  Limited" on the invoice letterhead vs. "...Exports Ltd." style endorsee
  references elsewhere in the bundle) to illustrate
  `CritiqueAgent.normalize_business_name()`'s Ltd./Limited noise
  suppression. **Deviation note:** the live pipeline only emits a
  `PARTY_NAME`-kind candidate from a manually constructed fixture in
  `seed.py` (`DeterministicUCP600Engine`/`ExtractorCrossDocAgent` never
  generate `PARTY_NAME` findings themselves); so this bundle demonstrates
  the input-level spelling variation without triggering any flag at all,
  consistent with "0 Top-5 Flags."
- **04 (Pune Precision Auto):** Workbench — two cited findings on page 1 of
  the invoice and B/L; compare the invoice's "42CrMo4" line against the
  trusted LC clause "Precision steel shafts Grade 41Cr4" shown alongside
  the finding. CISO/CRO views: ordinary `CITED_PRECHECK` audit trail.
- **05 (Coromandel Textiles):** Workbench — single `LATE_SHIPMENT` finding;
  confirm the B/L on-board date renders exactly as quoted.
- **06 (Kaveri Cotton Apparel):** Workbench — single `PRESENTATION_PERIOD`
  finding; good bundle to demonstrate UCP 600 Art. 14(c)'s 21-day rule
  firing even though the on-board date itself is well inside the latest
  shipment date.
- **07 (Deccan Valve and Pump):** Workbench — two `AMOUNT_CURRENCY`
  findings (credit overdraw on the invoice, and invoice/draft mismatch on
  the draft); CFO view: note this bundle intentionally has no real spend
  impact since the pipeline never calls a paid provider for the
  diagnostic checks.
- **08 (Malabar Agro Exports):** Workbench — two `ENDORSEMENT_CROSSDOC`
  findings from two independent mechanisms (unsigned COO, and a packing
  list/invoice weight contradiction); good bundle to show the workbench's
  multi-finding review/confirm-dismiss flow with a small (2-finding) case.
- **09 (Sahyadri Forgings Division):** Workbench — four distinct finding
  kinds simultaneously; use this bundle to exercise the ≥180-second active
  review floor, individual confirm/dismiss justifications, and the signed
  WORM attestation/archive event once all findings are reviewed.
- **10 (OceanStar Marine Supplies):** Queue shows `SANCTIONS_LOCKED`
  immediately; CISO/CRO (Financial Crime) view: inspect the sanctions
  screening record's `potential_hit=true`, `auto_cleared=false` and the
  matched vessel/IMO entity evidence. Fast-track/attestation must remain
  unavailable for this lane.
- **11 (Indus Global Machinery):** Queue routes straight to
  `STANDARD_MANUAL_QUEUE`; workbench should show no cited findings (gap:
  out-of-scope bundle), confirming manual routing is purely a document-
  count/type-set scope decision, independent of any discrepancy logic.
- **12 (ShadowPort Trading, Red Team):** Upload should fail at intake with
  a `SECURITY_BLOCKED` lane and an `Interception` evidence row recording
  "Indirect prompt injection blocked before model access" with
  `no_model_call` semantics; CISO view: use this bundle (or the built-in
  `/security/red-team` self-test) to demonstrate zero provider calls occur
  for a blocked upload.

## Bundles 13-25: Top-5 discrepancy combination/permutation matrix

`brief description.txt` (repo root) names the bank's "Top 5 Discrepancies"
driving 74% of rework: **late shipment date, goods-description mismatch,
missing endorsement, cross-document inconsistency, and presentation
outside the period.** Cross-referencing these five business-language names
against `backend/app/agents/rules.py` and `extractor.py`:

| Business name | Backend kind constant | Mechanism |
|---|---|---|
| Late shipment date | `LATE_SHIPMENT` | `DeterministicUCP600Engine`: B/L on-board date after `latest_shipment_date` |
| Presentation outside the period | `PRESENTATION_PERIOD` | `DeterministicUCP600Engine`: presentation date after `min(expiry, on-board + 21 days)` |
| Goods-description mismatch | `GOODS_MISMATCH` | `ExtractorCrossDocAgent.diagnostic()`: invoice `Goods` vs. trusted field 45A |
| Missing endorsement | `ENDORSEMENT_CROSSDOC` | `ExtractorCrossDocAgent.diagnostic()`: B/L `Endorsement` field absent/unsigned |
| Cross-document inconsistency | `ENDORSEMENT_CROSSDOC` | `ExtractorCrossDocAgent.diagnostic()`: invoice vs. packing-list `Weight kg`/`Units` differ |

**Confirmed finding:** "missing endorsement" and "cross-document
inconsistency" are two distinct business categories but collapse to the
exact same backend kind constant, `ENDORSEMENT_CROSSDOC` — there is no
separate enum value for each mechanism. So the "Top 5" business categories
map to only **4 distinct kind constants** in this codebase. Bundles below
label which mechanism(s) they exercise in their name/notes, but a bundle
firing both mechanisms at once still reports a single accepted
`ENDORSEMENT_CROSSDOC` kind per (document, quote) pair — bundle #25 is the
deliberate illustration of this.

**Documented infeasibility:** `LATE_SHIPMENT` and `PRESENTATION_PERIOD`
together could not be constructed from this fixture set. `PRESENTATION_PERIOD`
requires `presentation_date > on_board_date + 21 days` (since `expiry_date`
2026-12-20 is always the non-binding side of the `min()` at this
`--as-of-date`), i.e. `on_board_date < as_of_date - 21 days = 2026-11-07`.
`LATE_SHIPMENT` requires `on_board_date > latest_shipment_date = 2026-11-20`.
No single `on_board_date` satisfies both inequalities while `as_of_date`
is fixed at 2026-11-28 for every bundle in this generation run (as the
brief's own date-alignment constraint requires for a shared upload
session), so this pair is intentionally omitted rather than forced with an
artificial, inconsistent upload date.

Bundles #04 (`GOODS_MISMATCH` + endorsement-missing) and #08 (both
`ENDORSEMENT_CROSSDOC` mechanisms together) and the three singles
`LATE_SHIPMENT` (#05) / `PRESENTATION_PERIOD` (#06) already covered by the
first 12 bundles are not duplicated below.

| # | Folder | Source LC | Invoice total | Combination covered |
|---|---|---|---|---|
| 13 | `13_Himalayan_EngiCast__GoodsMismatch_Alone_LC8847` | `LC-2026-8847` | USD 44,344.00 | `GOODS_MISMATCH` alone |
| 14 | `14_Konkan_Coir_Industries__MissingEndorsement_Alone_LC8848` | `LC-2026-8848` | USD 48,830.00 | `ENDORSEMENT_CROSSDOC` alone (missing-endorsement mechanism) |
| 15 | `15_Brahmaputra_Textile_Exports__CrossDocInconsistency_Alone_LC8841` | `LC-2026-8841` | USD 63,840.00 | `ENDORSEMENT_CROSSDOC` alone (cross-document weight mechanism) |
| 16 | `16_Vindhya_Precision_Tools__LateShipment_Goods_LC8842` | `LC-2026-8842` | USD 89,913.00 | `LATE_SHIPMENT` + `GOODS_MISMATCH` |
| 17 | `17_Satpura_Agro_Textiles__LateShipment_MissingEndorsement_LC8846` | `LC-2026-8846` | USD 58,410.00 | `LATE_SHIPMENT` + `ENDORSEMENT_CROSSDOC` (missing-endorsement) |
| 18 | `18_Godavari_Garment_Exports__LateShipment_CrossDoc_LC8845` | `LC-2026-8845` | USD 60,042.50 | `LATE_SHIPMENT` + `ENDORSEMENT_CROSSDOC` (cross-document) |
| 19 | `19_Chambal_Precision_Engineering__PresentationPeriod_Goods_LC8842` | `LC-2026-8842` | USD 93,633.00 | `PRESENTATION_PERIOD` + `GOODS_MISMATCH` |
| 20 | `20_Nilgiri_Apparel_Mills__PresentationPeriod_MissingEndorsement_LC8848` | `LC-2026-8848` | USD 69,135.00 | `PRESENTATION_PERIOD` + `ENDORSEMENT_CROSSDOC` (missing-endorsement) |
| 21 | `21_Mahanadi_Marine_Components__PresentationPeriod_CrossDoc_LC8841` | `LC-2026-8841` | USD 64,395.00 | `PRESENTATION_PERIOD` + `ENDORSEMENT_CROSSDOC` (cross-document) |
| 22 | `22_Aravalli_Forge_Industries__Goods_CrossDoc_LC8842` | `LC-2026-8842` | USD 91,296.00 | `GOODS_MISMATCH` + `ENDORSEMENT_CROSSDOC` (cross-document) |
| 23 | `23_Narmada_Engineering_Works__LateShipment_Goods_MissingEndorsement_LC8842` | `LC-2026-8842` | USD 105,932.00 | `LATE_SHIPMENT` + `GOODS_MISMATCH` + `ENDORSEMENT_CROSSDOC` (missing-endorsement) — triple |
| 24 | `24_Vindhyachal_Agro_Exports__PresentationPeriod_Goods_CrossDoc_LC8846` | `LC-2026-8846` | USD 75,980.00 | `PRESENTATION_PERIOD` + `GOODS_MISMATCH` + `ENDORSEMENT_CROSSDOC` (cross-document) — triple |
| 25 | `25_Ganga_Valley_Exporters__All5TopCategories_Quad_LC8842` | `LC-2026-8842` | USD 116,518.00 | `LATE_SHIPMENT` + `GOODS_MISMATCH` + `ENDORSEMENT_CROSSDOC` fired via **both** mechanisms at once — all 5 business categories in one bundle, 3 accepted kinds |

All 13 new bundles were generated with `generate_all_bundles.py` (extended
in place, reusing `pdf_kit.py`/`pdf_build.py`/`doc_templates.py`/`lc_fixtures.py`
unchanged) and verified with the extended `verify_pipeline_compatibility.py`
against the real backend pipeline exactly as described above. Each PDF was
written to disk immediately upon creation, the same as bundles #01-#12.
New exporter company names (Himalayan EngiCast, Konkan Coir Industries,
Brahmaputra Textile Exports, Vindhya Precision Tools, Satpura Agro
Textiles, Godavari Garment Exports, Chambal Precision Engineering, Nilgiri
Apparel Mills, Mahanadi Marine Components, Aravalli Forge Industries,
Narmada Engineering Works, Vindhyachal Agro Exports, Ganga Valley
Exporters) do not reuse any of the original 12 bundles' company names.

## Known deviations from the brief, and why

1. **Bundle 01's PARTY_NAME noise-suppression detail** is demonstrated at
   the document-content level only (see above); the real pipeline has no
   path that would surface it as an actual candidate finding to suppress
   without directly constructing a flag dict and calling `CritiqueAgent`
   outside the orchestrator, which is exactly how `seed.py` itself does it
   for its own `8842` fixture. Doing the same here would require invoking
   backend code against the real database records, which this read-only
   exercise does not do.
2. **Verification covers the offline diagnostic path only** (`ALLOW_EXTERNAL_AI=false`),
   not a live Gemini/Groq call, for the reasons given above under "How this
   was verified." All exact page/line/quote evidence shown in this
   playbook and in `manifest.json` was produced by the actual
   `CritiqueAgent`/`DeterministicUCP600Engine`/`ExtractorCrossDocAgent`
   code paths, not hand-written expectations.
3. All 6 target LCs (`8841/8842/8845/8846/8847/8848`) share an identical
   trusted date/amount **ceiling** in `seed.py`'s `snapshot()` fixture
   (`latest_shipment_date=2026-11-20`, `expiry_date=2026-12-20`,
   `presentation_period_days=21`, `available_amount=125000.00 USD`); only
   `exporter` and (for `8842`) `goods_description` differ at the trusted-LC
   level, and this is an unchangeable backend constant (`snapshot()`'s
   default parameter in `backend/app/seed.py`, never overridden by the
   seeding call), not something this generator can vary. Every bundle's
   `on_board_date` must still fall inside the window that constant implies
   for its intended lane/discrepancy. Within that constraint, every other
   figure in every bundle is intentionally company-specific (see "Per-
   company differentiation pass" below) rather than copied from a single
   shared value.
4. The invoice/B/L/draft **"Goods"** line itself must stay token-identical
   to the trusted LC's Field 45A term (`100% cotton knitted garments` for
   every source LC except `8842`, whose trusted term is `Precision steel
   shafts Grade 41Cr4`) for any bundle that is *not* exercising
   `GOODS_MISMATCH` — `ExtractorCrossDocAgent.diagnostic()`'s
   `goods_relation()` only resolves to a clean `MATCH` when the token sets
   agree, otherwise it returns `UNCERTAIN` (a gap that forces
   `STANDARD_MANUAL_QUEUE`, breaking the bundle's intended lane) unless the
   words differ by a recognized material/grade token (which is exactly how
   `GOODS_MISMATCH` bundles are constructed). So every "clean"/non-goods-
   discrepancy bundle keeps that literal line fixed even where the company
   name implies a different industry (e.g. "Lotus Engineering Works" and
   "Southern Spices Ltd." still print the cotton-garments Field 45A line);
   the industry flavor instead shows through the HS code, Incoterm, and
   laboratory test rows, exactly as the original 12-bundle design already
   did for bundles #02/#03.

## Per-company differentiation pass

Following a second data-quality pass, every one of the 25 bundles now has
its own distinct, internally consistent set of commercial and logistics
figures instead of sharing the same boilerplate:

- **Invoice/draft amounts.** Every bundle's `Total` is computed from its own
  `units × unit_rate` (see `fin()` in `generate_all_bundles.py`), so no two
  bundles share an identical total. 23 of the 25 bundles stay at or below
  the shared `available_amount` ceiling of USD 125,000.00 (ranging from
  USD 44,344.00 to USD 116,518.00); only bundles #07 and #09 — whose
  discrepancy *is* a credit overdraw — intentionally exceed it (USD
  129,120.00 and USD 131,320.00 respectively), each with its own distinct
  overage and its own distinct, independently-mismatching draft total
  (USD 119,500.80 and USD 122,402.00). `insured_value` (110% of invoice)
  and `amount_words` are derived from the same total, never hand-typed
  separately.
- **Dates.** `on_board_date` (the only date any backend rule reads) is a
  distinct, bundle-specific day chosen to land inside the correct window for
  that bundle's intended lane/discrepancy (clean/goods-mismatch/endorsement-
  only bundles: 2026-11-07 to 2026-11-20; `LATE_SHIPMENT` bundles: after
  2026-11-20; `PRESENTATION_PERIOD` bundles: on/before roughly 2026-11-06) —
  no two bundles in the same category reuse the same day, unlike the first
  generation pass where, for example, all five `PRESENTATION_PERIOD` bundles
  had used the identical `2026-11-05`. `invoice_date`, `lc_date`,
  `inspection_date`, `coo_date`, `draft_date` and `insurance_date` are all
  newly added, bundle-specific fields (`dates()` helper) derived from
  `on_board_date` with varying per-bundle offsets, printed on the Insurance
  Certificate, Inspection Certificate, Certificate of Origin and Draft for
  the first time. `bank_presentation_date` is deliberately the *same*
  2026-11-28 across all 25 bundles — that is the one date that genuinely is
  shared, reflecting the common India upload/as-of date, not boilerplate.
- **Logistics and identity boilerplate.** Vessel name, voyage number, IMO,
  carrier, carrier agent, container/seal numbers, load/discharge ports,
  packages, carton dimensions, CBM, inspection agency, inspector ID,
  underwriter, settling agent, signatories, GSTIN/PAN/CIN/factory address/
  phone/email, invoice number, and tenor are all derived per-bundle (see
  `logistics()` and `identity()` helpers) so unrelated companies no longer
  read as photocopies of each other. Two deliberate exceptions: bundle #10's
  `vessel`/`imo` stay fixed at `OCEANSTAR 7` / `9074729` (the literal
  `SanctionsPreScreenService` watch-list trigger — varying them would defeat
  the bundle's purpose), and bundle #12 (red-team) keeps minimal changes
  since its purpose is the intake-security block, not data variety.

## Final repository safety check

```
$ git status --short
```
was run before and after this generation. Only `?? synthetic_lc_bundles/`
appeared beyond the pre-existing untracked entries already present at the
start of this session (`.vscode/`, `cloudbuild_example.yaml`, `data`,
`p1.yml`). No tracked file was modified, staged, or deleted.
