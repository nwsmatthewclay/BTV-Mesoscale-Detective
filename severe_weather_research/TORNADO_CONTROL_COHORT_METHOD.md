# BTV Tornado vs. Non-Tornadic Severe Control Cohort — Selection Protocol

## Purpose

Create a defensible comparison group for determining whether the environments associated with BTV-CWA tornado events differ from other severe-weather environments. The current 30-case severe-weather manifest supplies an initial pool of candidate comparison days, but it is **not** a validated non-tornadic control set.

## Initial candidate pool

- The 30-case manifest contains 30 severe-weather event days.
- Four days overlap known tornado event days already in the BTV tornado register: 2004-06-09, 2008-07-18, 2012-05-29, and 2022-07-18. These are excluded from the control candidate list.
- The remaining 26 dates are listed in `acquisition/tornado_control_candidates.csv`.
- Every one of those 26 is marked `screening_candidate_only` and `pending_official_review`. The absence of a tornado label in the original 30-case description is not proof that no tornado occurred. A dedicated workflow now retrieves the BTV IEM LSR archive around each candidate date and builds a separate tornado-keyword crosswalk for the control pool; this is a screening aid, not a substitute for official event review.

## First IEM LSR screen — December 20, 2026

The initial automated screen completed for all 26 candidate dates:

- 26 monthly IEM LSR files read, covering 2,113 raw rows.
- Six tornado/funnel-cloud keyword candidate rows appeared in the downloaded monthly files.
- Two rows matched a control-candidate date window: August 16, 2007 (funnel cloud report near South Hero) and July 8, 2014 (funnel cloud near Potsdam; remark says it remained aloft).
- **Zero matched explicit `TORNADO`-type LSR rows** were found in the 26 candidate date windows.
- Other tornado-type rows in the downloaded months (including June 9, 2004 and July 18, 2022) fell outside the corresponding control date windows and were not assigned to a candidate control.

This is encouraging screening evidence, but it is not enough to certify the 26 dates as non-tornadic. The IEM archive is incomplete; absence of a matched LSR does not establish absence of a tornado. The two funnel-cloud dates remain review items and should not be silently treated as ordinary controls.

The completed control crosswalk retains the same interpretation: 26 monthly files and 2,113 raw rows yielded six broad candidate rows overall (three explicit tornado-type rows, five remark mentions, two date-window candidates, and four unmatched/ambiguous rows). At the event-day level, no control date had a direct explicit-tornado-type match; BTV011 and BTV022 each had a remark-only date-window candidate. All 26 day-level assessments remain `REVIEW_REQUIRED` because the IEM archive is incomplete and `VALID` may represent survey/report time. These rows are source-review flags, not automatic clean-control certifications. See [source-audit artifact 17461399743](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50856524535/artifacts/17461399743).

## NWS source-review progress — December 21, 2026

The 26-candidate NCEI screen remains unchanged: 21 dates have no Vermont/New York NCEI tornado record in the +/-1-day window, while five have out-of-BTV regional tornado activity. Primary-source review now has three levels:

- **Seven survey/event reviews with explicit event-specific findings:** BTV002, BTV003, BTV010, BTV011, BTV016, BTV020, and BTV024. Findings include explicit no-tornado/no-touchdown statements for the described storms, surveyed straight-line-wind damage, or surveyed microburst damage. These are the strongest current candidates, but the findings are not blanket proof that every storm/location in the wider region was tornado-free.
- **Twelve additional event-summary reviews:** BTV001, BTV006, BTV007, BTV008, BTV012, BTV015, BTV017, BTV019, BTV021, BTV027, BTV029, and BTV030. These summaries document the dominant severe-weather modes but generally do not explicitly state that no tornado occurred. Their findings and limitations are in `acquisition/tornado_control_source_review_addendum.csv`.
- **Two dates still lacking an identified NWS event-summary source:** BTV005 (July 6, 2011) and BTV013 (July 1, 2004).

Near-miss/rotation-present cases now include BTV001 (TVS/rotation but surveyed straight-line wind), BTV003 (Brookfield supercell), BTV007 (mid-level mesocyclone), BTV010 (isolated supercell), BTV011 (funnel clouds without touchdown), and BTV017 (low-level rotation/tornado warning). Keep these separate from strict clean controls. BTV008, BTV006, and BTV030 are also retained as organized-supercell/bow-echo sensitivity cases. BTV027 has a BTV-local wet-microburst survey, but two GYX tornado records occur within 250 km; hold it out of a strict regional clean-control pool.

All 26 candidates now have a tiered disposition in `acquisition/tornado_control_disposition.csv`: four strict local control candidates (BTV002, BTV016, BTV020, BTV024); six near-miss/rotation/funnel cases; three organized-convection sensitivity cases; six event-summary-only provisional severe controls; five regional tornado-activity holdouts; one regional microburst holdout; and one broad-region sensitivity-only case. The four strict candidates are not final controls until their event-time and report-location sampling is independently reconciled with the tornado sampling pipeline.

A separate report-time sampling manifest is now being built for the four strict local candidates. It selects NCEI WFO BTV reports on the candidate local date using **Thunderstorm Wind >=50 kt** and **Hail >=1.00 in**, requires report coordinates and times, converts NCEI local standard time to UTC using `CZ_TIMEZONE`, and assigns the nearest ERA5 hourly analysis. Each event day receives equal total weight (0.25); reports within that day share its weight equally. This prevents the 59-report BTV002 day from dominating the four-day control group, but reports within a day are not statistically independent and dense report clusters can still influence that day's mean; retain report counts and unique-county coverage in the source sampling summary alongside the event-day composites. This is explicitly a **severe-report context sample**, not storm initiation, storm motion, or a tornado-touchdown sample. The verified sample contains 85 reports: BTV002 has 59 reports (56 wind, 3 hail) across 14 counties from 16:35Z June 10 to 01:21Z June 11; BTV016 has 8 wind reports across 4 counties from 20:13Z to 21:29Z August 30; BTV020 has 16 reports (13 wind, 3 hail) across 7 counties from 21:25Z May 18 to 00:03Z May 19; and BTV024 has 2 reports (1 wind, 1 hail) in 1 county from 20:50Z to 21:00Z May 18. The 85 reports map to 15 unique ERA5 hours. All four days sampled, no duplicate NCEI event IDs, event-day weights sum to 1.0, and report-sample weights sum to 0.9999999979 (rounding tolerance). Report-to-ERA5 offsets range from -29 to +30 minutes. See [source-audit run 50856524535](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50856524535) and [sampling artifact 17461399743](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50856524535/artifacts/17461399743).

 The 14 summary/organized-convection cases remain sensitivity candidates, not verified nulls.

The NCEI annual details files were additionally queried for all event types at WFO BTV in Vermont/New York on the exact local-standard-time candidate date. `acquisition/tornado_control_ncei_btv_report_counts.csv` records exact-date report counts and type breakdowns for all 21 no-statewide-tornado candidates, with adjacent-day counts shown separately. These records establish the documented severe-weather mode (wind, hail, flood, lightning) but do not independently certify a non-tornadic null.

**Important:** an event summary that does not mention a tornado is not an explicit no-tornado finding. Do not promote the 12 summary-only cases to verified null controls solely on that basis. Complete local LSR, Storm Data narrative, and available survey/DAT/EFC cross-checks first.

## Required verification before control status

1. Search NWS Local Storm Reports for tornado/funnel-cloud reports in the BTV CWA on each date.
2. Search NOAA/NCEI Storm Events Database for tornado events in the same counties and date window.
3. Check NWS Damage Assessment Toolkit (DAT) and the NOAA/NCEI Event Footprint Catalog for modern cases where available.
4. Review the relevant WFO event summary, PNS, survey, and Storm Data narrative.
5. If any tornado report is found, or the event classification remains ambiguous, do not use that day as a non-tornadic control. Move it to an ambiguous/tornado-review list.

## Sampling and comparison rules

- The independent statistical unit is the **event day**, not an individual report, track, or hourly sounding.
- Separate non-tornadic wind and hail controls where sample size permits; do not assume they represent the same storm mode.
- Use event-time sampling when a defensible occurrence/report window exists. Report-time-only or event-day-only cases belong in a separate context-only dataset, not the touchdown-environment comparison.
- For controls without a tornado path, use only source-backed severe-report locations or a documented storm corridor. Do not invent a track midpoint.
- Match or stratify by season, geographic subregion, hazard type, and time of day where possible.
- Keep the tornado and control cohort source audits, sampling plans, and event-day weights reproducible and separate.
- Do not calculate local tornado thresholds or skill scores until the control labels and timing/location quality have been independently reviewed.

## Next deliverable

Complete report-level and survey/DAT cross-checks for the 14 limited-scope event/survey narrative and organized-convection candidates, reconcile event-time and report-location sampling for the four strict local candidates, and promote only explicitly supported dates into a source-verified control register. Then acquire/reuse ERA5 profiles for validated controls. Compare event-day distributions with one equal contribution per event day using `processing/compare_tornado_vs_control_era5.py`. Report sample sizes, medians, and interquartile ranges; do not add p-values, thresholds, tornado probabilities, or skill claims from a four-day strict-control sample.


## 30-case pilot grouping

The companion `acquisition/case_classification.csv` assigns the 30-case pilot to three distinct groups:

- **4 tornado event days** — BTV004, BTV014, BTV025, BTV026.
- **24 provisional non-tornadic severe candidates** — no explicit tornado-type LSR was matched in the first IEM screen; not yet source-verified.
- **2 funnel-cloud candidates** — BTV011 and BTV022; retained separately rather than mixed into ordinary controls.

Phase 4/5 group summaries reduce hourly/site observations to one mean per event-day case before computing group statistics. This avoids pseudo-replication from treating multiple hours or sites as independent events. The 24-hour means are environmental context, not tornado-touchdown-time samples. With only four tornado event days, the results are exploratory and should not be used to set local thresholds or probabilities.
