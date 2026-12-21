# NOAA Storm Events Screen — Provisional BTV Control Candidates

Updated: December 21, 2026

## Executive result

All **26 provisional control-candidate dates** were screened against the latest available annual NOAA/NCEI Storm Events Database details files for the corresponding years.

The screen searched for records with:
- Event type `Tornado`
- State of Vermont or New York
- Local-standard-time event begin date from one calendar day before through one calendar day after the candidate date

Results:

- **21 of 26 dates:** no Vermont or New York Storm Events tornado record was found in the three-calendar-day review window.
- **5 of 26 dates:** the database contains **9 tornado events** somewhere in New York during the review window.
- **0 of the 9 events** are assigned to NWS WFO BTV.
- The nine regional events are assigned to WFO BGM (5), ALY (2), and BUF (2), according to the NCEI `WFO` field.

The NCEI bulk format documentation defines `WFO` as the NWS forecast office / County Warning Area in which the event occurred, and documents `BEGIN_DATE_TIME` as local standard time in the county or zone. This screen therefore preserves local calendar dates and uses the WFO field as a CWA review aid rather than shifting times to UTC. Source: [NCEI Storm Data Bulk CSV Format](https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/Storm-Data-Bulk-csv-Format.pdf).

## NCEI severe-report context for the 21 no-statewide-tornado candidates

The same annual NCEI details files were also queried for **all event types**, restricted to WFO BTV and Vermont/New York, using the candidate's local-standard-time date. This confirms that these are documented severe-weather days rather than dates with no storm reports. Exact-date report counts and event-type breakdowns are in `acquisition/tornado_control_ncei_btv_report_counts.csv`.

Examples:
- **BTV001 / May 26, 2011:** 96 exact-date BTV-WFO records (64 hail, 25 thunderstorm wind, 6 flash flood, 1 flood).
- **BTV005 / July 6, 2011:** 59 records (51 thunderstorm wind, 6 hail, 2 lightning); the NCEI episode narrative describes the Vermont squall line and widespread wind damage.
- **BTV006 / May 17, 2025:** 26 records (13 thunderstorm wind, 7 hail, 6 flash flood).
- **BTV012 / July 9, 2007:** 29 records on July 9, plus 31 on the adjacent July 10–11 dates in the three-day event window.
- **BTV013 / July 1, 2004:** 21 records (17 hail, 3 thunderstorm wind, 1 lightning).
- **BTV030 / July 4, 2012:** 46 records (38 thunderstorm wind, 6 hail, 1 lightning, 1 heavy rain).

All 21 rows in this count register have zero Vermont/New York NCEI Tornado records in the +/-1 local-day screen. This is a database result, not proof that no unreported or unclassified tornado occurred. The report counts establish the severe-event mode and provide a reproducible cross-check for the candidate descriptions; they do not by themselves certify a non-tornadic control.

## Regional tornado activity found

These five candidate dates should **not** be treated as clean, regionally non-tornadic control days without additional justification. The records are outside the BTV WFO assignment, but they may still represent a broader regional severe-weather regime.

| Candidate | Candidate date | NCEI tornado event(s) | County / location | WFO | Review |
|---|---|---|---|---|---|
| BTV009 | 2012-07-23 | 400156 (EF1) | Oneida County, NY; Spencer Settlement to Stanwix Heights | BGM | Regional tornado activity; outside BTV WFO. Hold out of clean control pool pending review. |
| BTV018 | 2022-07-12 | 1044208 (EF1) | Ulster County, NY; Hurley to Kingston; event date 2022-07-13 | ALY | One-day-later event found by the date buffer; outside BTV WFO. Hold out of clean control pool pending review. |
| BTV022 | 2014-07-08 | 538088 (EF1); 531897 (EF0); 520552 (EF2); 520553 (EF1); 520551 (EF1) | Lewis, Warren, Madison, and Oneida Counties, NY | BUF, ALY, BGM | Five regional tornadoes on the candidate date. Strongest regional-confounding case; hold out of clean control pool. |
| BTV023 | 2013-07-19 | 471107 (EF0) | Monroe County, NY; Manitou Beach / Braddock Bay | BUF | Waterspout crossed a small land section and was recorded as a tornado; outside BTV WFO. Hold out pending review. |
| BTV028 | 2018-05-04 | 759729 (EF1); event date 2018-05-03 | Yates County, NY; Potter to Yatesville | BGM | One-day-earlier event found by the date buffer; outside BTV WFO. Hold out pending review. |

### Event-level observations

- **BTV009 / 2012-07-23:** NCEI Event 400156 documents an EF1 tornado in Oneida County, NY, assigned to WFO BGM.
- **BTV018 / 2022-07-12:** NCEI Event 1044208 occurred on July 13 in Ulster County, NY, and is assigned to WFO ALY. It is included because the screen uses a +/-1 calendar-day window.
- **BTV022 / 2014-07-08:** five tornado records occurred across Lewis, Warren, Madison, and Oneida Counties. The WFO assignments are BUF, ALY, and BGM. The existing IEM candidate notes also mention a funnel cloud near Potsdam that reportedly remained aloft; that report is not itself a touchdown confirmation.
- **BTV023 / 2013-07-19:** NCEI Event 471107 describes a waterspout that briefly crossed a small section of land near Braddock Bay in Monroe County, NY. It is included in the NCEI Tornado event type and assigned to WFO BUF.
- **BTV028 / 2018-05-04:** NCEI Event 759729 began May 3 in Yates County, NY, assigned to WFO BGM; it falls within the candidate's one-day buffer. The official NWS BTV May 4 event review states that the convective evolution precluded tornadoes in the BTV CWA. The broader regional screen also identifies nearby New Hampshire tornadoes on May 4, so retain this as a locally reviewed non-tornadic BTV event day but not a clean regional control. [NWS BTV May 4, 2018 event review](https://www.weather.gov/btv/Summary-of-the-Severe-High-Wind-and-Hydro-Event-on-May-4-2018).

These events are documented regional tornado activity, not BTV-CWA tornadoes. Their presence is still relevant to regional control selection: a day may be non-tornadic in the BTV CWA while tornadoes occur elsewhere in the broader region.

## Broader Northeast regional screen and proximity tiers

A second, deliberately broader screen was run against the same downloaded annual NCEI details files for nine Northeast states: Connecticut, Maine, Massachusetts, New Hampshire, New Jersey, New York, Pennsylvania, Rhode Island, and Vermont. This is a regional sensitivity screen, not a replacement for the Vermont/New York screen above.

The archive-level review found **63 tornado records across 14 of the 26 candidate dates** in the +/-1 local-calendar-day window. To keep distant regional activity from being treated as equivalent to nearby activity, event start coordinates were measured from KBTV airport (44.4719 N, 73.1533 W) using great-circle distance. A **250 km proximity tier** is used as a working near-field screen; it is a reproducible review threshold, not a CWA boundary or a meteorological definition.

- **5 candidate dates** had 14 tornado records within 250 km of KBTV: BTV003 (4), BTV009 (1), BTV022 (4), BTV027 (2), and BTV028 (3).
- **9 additional candidate dates** had 49 tornado records in the broader Northeast region, all more than 250 km from KBTV: BTV001 (11), BTV006 (3), BTV007 (1), BTV008 (1), BTV010 (1), BTV018 (1), BTV021 (14), BTV023 (2), and BTV029 (1).
- **12 candidate dates** had no Northeast regional tornado record in the reviewed window.
- Threshold sensitivity: at 200 km, 3 dates / 6 records; at 250 km, 5 dates / 14 records; at 300 km, 7 dates / 18 records.

The near-field dates should be held out of a strict regional clean-control pool pending review. The farther-away dates should remain in a separately labeled broad-Northeast sensitivity group rather than being automatically excluded from BTV-local controls. For example, BTV001 had 11 Pennsylvania tornado records in the broad screen, but none was within 250 km of KBTV; the BGM Milan, PA EF1 is about 396 km from KBTV. BTV003 is another important distinction: the BTV event review found no tornado with the Brookfield supercell, but the broader screen finds tornadoes in Connecticut and Maine on the same date, including four within 250 km.

The regional screen is reproducible in the updated acquisition script and emits event-level distances and per-candidate proximity tiers. The successful distance-aware run is [BTV-tornado-IEM-LSR-QA-122](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50828128238/artifacts/17448219129). The 250 km radius is intentionally explicit so it can be varied in sensitivity analyses.

## Primary-source reviews completed

Seven of the 21 candidates without a statewide NCEI tornado record have direct NWS Burlington survey/event reviews with explicit no-tornado, straight-line-wind, or microburst findings for the described storms:

- **BTV002 — June 10, 2008:** The official BTV event review states that no tornadoes developed across Burlington on June 10. It notes that photographs of the low shelf cloud showed no vertical rotating column and that radar sampling supported the no-tornado conclusion. [NWS BTV June 10, 2008 event review](https://www.weather.gov/media/btv/events/10June2008/10June2008.pdf).
- **BTV001 — May 26, 2011:** NWS BTV documented a TVS/low-level rotation with the Passumpsic/Orange supercell but states no tornado developed; surveys attributed the reviewed damage to straight-line winds.
- **BTV003 — July 21, 2010:** The official BTV review states that no tornado occurred with the Brookfield supercell, as verified by the NWS storm survey team. The review describes limited/broad rotation aloft and straight-line wind damage. [NWS BTV July 21, 2010 event review](https://www.weather.gov/media/btv/events/21Jul2010/21Jul2010.pdf).
- **BTV011 — August 16, 2007:** The official BTV survey states that funnel clouds were observed near Plattsburgh/Cumberland Head but none appeared to touch down; the surveyed damage was attributed to straight-line thunderstorm winds. [NWS BTV August 16, 2007 survey PNS](https://www.weather.gov/media/btv/events/16Aug2007/PNSBTV.pdf).
- **BTV007 — October 1, 2019:** The Massena hail-producing storm had a mid-level mesocyclone/rotation on radar; the NWS summary does not identify a touchdown.
- **BTV010 — May 27, 2014:** The official BTV post-storm review says the NWS damage survey attributed the surveyed damage to straight-line winds. This supports the classification of the surveyed damage, but is not a blanket statement that no tornado occurred anywhere in the region. [NWS BTV May 27, 2014 supercell review](https://www.weather.gov/media/btv/events/2014-05-27/Isolated_Supercell.pdf).
- **BTV024 — May 18, 2004:** The official BTV event review says the survey team attributed the Rutland County damage to thunderstorm straight-line winds. This is strong evidence for the surveyed damage mechanism, but not a universal proof of no tornado anywhere on the date. [NWS BTV May 18, 2004 event review](https://www.weather.gov/media/btv/events/18May2004.pdf).
- **BTV020 — May 18, 2017:** The official BTV review documents two surveyed microburst areas, including an 80–100 mph microburst in Addison, and includes the event's local storm report summary. The surveyed damage mechanism was microburst/straight-line wind, making this a useful survey-reviewed non-tornadic severe-weather candidate. [NWS BTV May 18, 2017 microburst review](https://www.weather.gov/media/btv/events/2017-05-18%20Microbursts/summary.pdf).
- **BTV016 — August 30, 2022:** The official BTV event review explicitly describes the event as non-tornadic and documents a long-lived wet-microburst-producing storm across the Champlain Valley. This is a strong non-tornadic wind-damage comparison case. [NWS BTV August 30, 2022 review](https://www.weather.gov/btv/Review-of-the-Widespread-Wind-Damage-in-the-Champlain-Valley-on-August-30th-2022).

These seven are the strongest event-specific primary-source findings. BTV028 is a separate regional-match case: NWS BTV documented no tornadoes in its CWA on May 4, even though the NCEI buffer finds tornado activity in nearby/adjacent regions. Keep the scope narrow: they support no tornado touchdown for the described/surveyed storms, not an assertion that every location in the wider region was tornado-free.

## Additional event-summary and limited-scope survey reviews — December 21, 2026

Fourteen additional candidates now have limited-scope primary-source reviews, comprising event summaries, an NCEI/Climate Office episode narrative, and one survey-specific no-tornado finding for a single supercell. These findings are recorded in `acquisition/tornado_control_source_review_addendum.csv`. They are **not equivalent to an explicit no-tornado survey finding**; the summaries generally describe the dominant hazards without stating that every storm was non-tornadic.

| Candidate | Date | Primary-source finding | Handling |
|---|---|---|---|
| BTV001 | 2011-05-26 | NWS survey found straight-line wind damage and states no tornado developed with the Passumpsic/Orange supercell despite a TVS/rotation signature. | Near-miss sensitivity; no blanket all-event clearance. |
| BTV001 | 2011-05-26 | NWS survey found straight-line wind damage and explicitly states no tornado developed with the Passumpsic/Orange supercell despite a TVS/rotation signature. | Near-miss sensitivity; not a clean control. |
| BTV005 | 2011-07-06 | NCEI episode narrative and Vermont Climate Office review document an organized squall line and widespread wind damage; no touchdown identified in the narratives. | Provisional severe-wind candidate; no dedicated NWS event-summary PDF located. |
| BTV006 | 2025-05-17 | Large hail, isolated wind damage, flash flooding, and a long-lived supercell; no touchdown identified in summary. | Provisional event-summary review only. |
| BTV007 | 2019-10-01 | Large hail near Massena; radar showed a mid-level mesocyclone/rotation; no touchdown identified in summary. | Rotation-present sensitivity. |
| BTV008 | 2013-09-11 | Multiple mini-supercells and a bow echo produced wind damage and large hail; no touchdown identified in review. | Organized-convection sensitivity. |
| BTV012 | 2007-07-09 | Three-day review documents severe storms, hail, wind, and flooding; no touchdown identified in text. | Provisional; July 9 not explicitly cleared. |
| BTV013 | 2004-07-01 | Event review documents numerous hail reports, wind damage, multiple storm clusters, and pulse-like cells; no touchdown identified. | Provisional event-summary review only. |
| BTV015 | 2003-06-29 | Event review documents severe wind, hail, and heavy rainfall; no touchdown identified in text. | Provisional event-summary review only. |
| BTV017 | 2022-07-21 | Strong low-level rotation prompted a tornado warning; review does not identify a confirmed touchdown. | Near-miss sensitivity; not a clean control. |
| BTV019 | 2019-07-30 | Damaging winds, including 76 mph at North Hero; no touchdown identified in review. | Provisional event-summary review only. |
| BTV021 | 2017-05-01 | Bow echo and damaging winds across northern NY; storms weakened into Vermont; no touchdown identified. | Broad-region sensitivity only. |
| BTV027 | 2018-06-18 | NWS survey identifies the Waitsfield damage path as a wet microburst. | BTV-local microburst comparison; regional near-field holdout. |
| BTV029 | 2013-06-02 | Damaging winds and hail; SPC outlook had 2% tornado probability; no touchdown identified in review. | Provisional; retain broad-region sensitivity. |
| BTV030 | 2012-07-04 | Widespread wind, hail, a bow echo, and a St. Lawrence Valley supercell; no touchdown identified in review. | Organized-convection sensitivity; provisional. |

All 21 no-statewide-record candidates now have at least one official event-summary, survey, or NCEI/Climate Office narrative review. BTV005 (July 6, 2011) is the exception to the NWS event-summary set: its review uses the NCEI episode narrative and Vermont State Climate Office summary because no dedicated NWS BTV event-summary PDF was located. For the other 14, the event-summary review narrows the questions but does not certify a null label; complete local storm-report, Storm Data, and survey/DAT cross-checks before promotion to a strict control.

## Near-miss / rotation-present sensitivity cohort

These dates should not be mixed into a strict clean-control pool. They are useful as a separate comparison group for storms that displayed documented rotation, funnel features, or a tornado warning without a confirmed BTV-area tornado record:

- **BTV003 — July 21, 2010:** The NWS BTV survey explicitly found no tornado with the Brookfield supercell, despite broad rotation aloft. The regional screen nevertheless finds four tornado records within 250 km in Connecticut/Maine.
- **BTV010 — May 27, 2014:** The isolated supercell had a hook-like reflectivity structure and rotation; the NWS survey attributed the reviewed damage to straight-line winds. This is a strong near-miss case for storm-structure comparison.
- **BTV011 — August 16, 2007:** Funnel clouds were observed, but the NWS survey states none appeared to touch down.
- **BTV017 — July 21, 2022:** The NWS BTV review documents long-tracked supercells and a tornado warning prompted by strong low-level rotation. The NCEI regional screen has no tornado record for the date, but this case still needs an explicit source review before assigning a final no-tornado label.
- **BTV028 — May 4, 2018:** The NWS BTV review states the convective evolution precluded tornadoes in the BTV CWA, while the regional screen finds nearby New Hampshire tornadoes and a Yates County, NY event in the one-day buffer.

This group can help separate "no tornado and little rotation" controls from "rotation present but no confirmed touchdown" cases. Keep the near-miss group separate from both confirmed tornado cases and clean non-tornadic controls.

## Candidates with no statewide NCEI tornado record in the review window

The following 21 candidates had no matching Vermont or New York NCEI Tornado event in the +/-1 local-calendar-day window. Seven have direct survey/event reviews with explicit no-tornado, straight-line-wind, or microburst findings; 14 additional candidates have limited-scope event/survey narrative reviews; none remains without an event-source narrative review:

BTV001, BTV002, BTV003, BTV005, BTV006, BTV007, BTV008, BTV010, BTV011, BTV012, BTV013, BTV015, BTV016, BTV017, BTV019, BTV020, BTV021, BTV024, BTV027, BTV029, and BTV030.

This is a **database screen only**, not a verified non-tornadic label. The existing IEM screen identified a funnel-cloud report for BTV011 north of South Hero. The original NWS Burlington storm-survey PNS issued August 17, 2007 explicitly states that funnel clouds were observed in the Plattsburgh/Cumberland Head storm but none appeared to touch down; the survey attributed the damage in the reviewed areas to straight-line thunderstorm winds. This is strong primary-source evidence against a tornado touchdown for the surveyed August 16 outbreak, although the date should remain labeled as a source-reviewed candidate rather than a universal proof of no tornado anywhere. [NWS BTV PNSBTV, August 17, 2007](https://www.weather.gov/media/btv/events/16Aug2007/PNSBTV.pdf).

## Tiered control disposition — December 21, 2026

The 26 candidates are now assigned explicit, non-binary dispositions in `acquisition/tornado_control_disposition.csv`:

| Disposition | Count | Candidate IDs |
|---|---:|---|
| Strict local control candidates (not yet final) | 4 | BTV002, BTV016, BTV020, BTV024 |
| Near-miss / rotation / funnel sensitivity | 6 | BTV001, BTV003, BTV007, BTV010, BTV011, BTV017 |
| Organized-convection sensitivity | 3 | BTV006, BTV008, BTV030 |
| Event-summary-only provisional severe controls | 6 | BTV005, BTV012, BTV013, BTV015, BTV019, BTV029 |
| Regional tornado-activity holdouts | 5 | BTV009, BTV018, BTV022, BTV023, BTV028 |
| Regional microburst holdout | 1 | BTV027 |
| Broad-region sensitivity only | 1 | BTV021 |

The four strict local candidates have the strongest current support for a non-tornadic local severe-weather comparison, but they are **not yet a finalized control sample**. Their event-time and report-location sampling still needs to be matched to the tornado pipeline. The 14 summary-only/organized-convection cases remain sensitivity candidates rather than verified nulls. Do not collapse the tiers into one undifferentiated control group.

## Recommended cohort handling

1. Keep all 26 dates in the candidate register with their original provenance.
2. Exclude the five regional-tornado dates from the **primary clean-control pool** for now. Preserve them in a separate regional-tornado-activity sensitivity group.
3. Perform direct LSR/Storm Data/DAT cross-checks for the 14 event-summary/narrative-reviewed cases. BTV005 has an NCEI/UVM narrative review but no dedicated NWS event-summary PDF was located. Only the seven survey/event reviews with explicit no-tornado, straight-line-wind, or microburst findings can advance toward a strict non-tornadic label, and even those findings apply to the described/surveyed storms rather than every location in the region.
4. Review the WFO assignment and county/track for every regional match. Do not equate statewide NY tornado activity with a BTV-CWA tornado.
5. Do not label a candidate as a verified null solely because no NCEI or IEM tornado record was found. Storm Events and LSR archives are valuable source checks, not proof of absence.

## Reproducibility

The workflow discovers the latest available revision of each annual NCEI details CSV from the official directory index rather than hardcoding revision suffixes. It downloaded 14 annual files for the 26 candidate dates and saved the exact filenames in `ncei_source_file_manifest.csv`.

Outputs:
- `ncei_control_tornado_screen.csv` — one row per candidate date, with state-wide, BTV-WFO, other-WFO, and unknown-WFO counts.
- `ncei_control_tornado_matches.csv` — event-level records including NCEI event ID, WFO, county, time, coordinates, EF rating, and narrative.
- `ncei_source_file_manifest.csv` — annual source-file revisions used.
