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

Produce a source-verified control register, then acquire/reuse ERA5 profiles for only the validated controls. Compare event-day distributions with one equal contribution per event day and publish uncertainty/sample-size information alongside all differences.


## 30-case pilot grouping

The companion `acquisition/case_classification.csv` assigns the 30-case pilot to three distinct groups:

- **4 tornado event days** — BTV004, BTV014, BTV025, BTV026.
- **24 provisional non-tornadic severe candidates** — no explicit tornado-type LSR was matched in the first IEM screen; not yet source-verified.
- **2 funnel-cloud candidates** — BTV011 and BTV022; retained separately rather than mixed into ordinary controls.

Phase 4/5 group summaries reduce hourly/site observations to one mean per event-day case before computing group statistics. This avoids pseudo-replication from treating multiple hours or sites as independent events. The 24-hour means are environmental context, not tornado-touchdown-time samples. With only four tornado event days, the results are exploratory and should not be used to set local thresholds or probabilities.
