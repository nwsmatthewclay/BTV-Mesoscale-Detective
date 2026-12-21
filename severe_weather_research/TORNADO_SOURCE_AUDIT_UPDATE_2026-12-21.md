# Tornado Source Audit Update — 21 December 2026

## IEM acquisition interruption and handling

The IEM monthly LSR acquisition job was attempted twice in workflow run [50861946777](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50861946777). Both attempts reused the cached historical monthly CSVs and then failed while requesting `iem_lsr_BTV_202604.csv`, with a runner-side `Network is unreachable` error connecting to `mesonet.agron.iastate.edu`. This is an external acquisition failure, not a source-QA or scientific calculation failure.

The partial artifacts were retained. They include the cached 2003–2025 event-month files, May 2026, the complete 26-candidate NCEI control screen, and the 85-row strict-local control sampling table. The April 2026 IEM month is absent and must not be interpreted as a no-report result.

The downloader now supports `--allow-incomplete`, records requested and missing months in its acquisition manifest, and completes with an explicit partial status. The IEM report crosswalk reads that manifest and flags event-day windows intersecting missing months as `SOURCE_GAP`. This permits available records to be audited without silently treating missing months as empty. Both tornado and control IEM acquisition steps use this mode. The IEM archive remains an incomplete, unofficial candidate source; official NWS products and NCEI Storm Events remain separate source records.

## April 16, 2026 official-source reconciliation

Although the April IEM monthly CSV could not be retrieved, NWS Burlington's official LSR product documents an EF1 tornado 2 SSE of Williamstown, Vermont, at 9:15 PM EDT on April 16, with maximum winds estimated at 90 mph. The product was issued at 10:04 PM EDT April 17. The NWS event review documents the associated supercell and a 1.75-inch hail report near Williamstown. This independently confirms the cohort event and its local occurrence window; it does not replace the missing IEM archive file.

Sources:
- NWS BTV LSRBTV, 18 April 2026 0204Z: https://mesonet.agron.iastate.edu/wx/afos/p.php?e=202604180204&pil=LSRBTV
- NWS BTV Williamstown EF1 review: https://www.weather.gov/btv/Williamstown-Vermont-EF-1-Tornado-April-16-2026

## Four strict-local control candidates

The archived NCEI Storm Events screen found no Vermont or New York tornado event in the +/-1 local-calendar-day window for any of the four strict-local candidates. The broader Northeast screen also found no tornado records in the event windows for these four dates. This is supporting negative evidence, not proof of universal absence.

| Event day | Severe-report samples | NCEI event context | Official BTV source review |
|---|---:|---|---|
| BTV002 — 10 June 2008 | 59 | No VT/NY or broader Northeast tornado record in +/-1 day | BTV review describes two rounds of severe storms, wind and hail, and explicitly concludes that no tornadoes developed across Burlington. |
| BTV016 — 30 August 2022 | 8 | No VT/NY or broader Northeast tornado record in +/-1 day | BTV review attributes the narrow corridor of extensive damage to a wet microburst / straight-line wind, with no tornado survey finding. |
| BTV020 — 18 May 2017 | 16 | No VT/NY or broader Northeast tornado record in +/-1 day | BTV survey identifies the Addison damage as an 80–100 mph microburst; the event summary also describes a second microburst in South Burlington. |
| BTV024 — 18 May 2004 | 2 | No VT/NY or broader Northeast tornado record in +/-1 day | BTV survey attributes the Rutland County damage to thunderstorm straight-line winds, estimated above 80–90 mph in the greatest-damage area. |

Official source references:
- 10 June 2008: https://www.weather.gov/media/btv/events/10June2008/10June2008.pdf
- 30 August 2022: https://www.weather.gov/btv/Review-of-the-Widespread-Wind-Damage-in-the-Champlain-Valley-on-August-30th-2022
- 18 May 2017: https://www.weather.gov/media/btv/events/2017-05-18%20Microbursts/summary.pdf
- 18 May 2004: https://www.weather.gov/media/btv/events/18May2004.pdf

The 85 control report samples span only the four candidate event days and are weighted equally by event day (0.25 each); reports within a day share that day's weight. Their sample role remains `severe_report_context_only`, not storm initiation or storm-inflow sampling. The comparison remains a small descriptive pilot, not a predictive or inferential result.

## Remaining source-audit gates

1. Re-run the updated acquisition workflow and inspect its missing-month manifest and per-event coverage flags.
2. Confirm the report-level IEM crosswalk for every available month and preserve April 2026 as an official-NWS-confirmed event with an IEM archive gap.
3. Continue manual source reconciliation for the May 29, 2026 DAT QC=Y case, the June 5, 2010 rating discrepancy, and remaining DAT/SED timestamp differences.
4. Retain the five single-point-only track geometries without inferred endpoints.
5. Do not promote the tornado cohort to final/frozen status until those source checks are documented.


## June 18, 2026 event-date reconciliation — important source metadata conflict

A closer review of the two-track 2026-06-18 event found a date-field conflict in the preliminary NWS PNS for the South Lincoln tornado. The PNS was issued on June 19 and its structured `Start Date` field also says 06/19/2026 at 1:31 PM EDT. However, the dedicated NWS BTV event write-up is explicitly titled **The Vermont Tornadoes of 18 June 2026** and describes both the Lincoln tornado (approximately 1731–1733 UTC) and the Woodstock tornado (approximately 1835–1838 UTC) as occurring on June 18. It states that the damage surveys were conducted on June 19. The PNS structured date therefore conflicts with the dedicated event chronology.

The working cohort retains **June 18, 2026** as the event date and retains the two existing occurrence windows because the dedicated NWS event write-up explicitly dates both tornadoes to June 18. This is a source discrepancy, not a reason to silently shift the ERA5 samples by 24 hours. Keep the PNS field conflict visible in the source notes until the issuing office's original event records / DAT timestamps are reconciled.

Sources:
- NWS BTV recent event archive, listing “The Vermont Tornadoes of 18 June 2026”: https://www.weather.gov/btv/recentwx
- Dedicated event summary PDF: https://www.weather.gov/media/btv/events/18June2026_Vermont_Tornadoes.pdf
- Full-text mirror of the preliminary event write-up: https://www.researchgate.net/publication/408311360_The_Vermont_Tornadoes_of_18_June_2026
- NWS PNS for South Lincoln, issued 19 June 2026: https://preview-forecast.weather.gov/product.php?format=TXT&glossary=0&issuedby=BTV&product=PNS&site=PPG&version=8

The dedicated event write-up identifies the two tornadoes as EF1, with Lincoln near York Hill Road and Woodstock in the Ottauquechee River Valley. The PNS provides Lincoln's 0.31-mi / 200-yd survey geometry and 105-mph peak wind, while the EFC DAT QC=Y line feature provides the Woodstock endpoints and 1.3442-mi path. Preserve these source-specific details and the date conflict; do not change the cohort date or time based on the PNS field alone.

## Re-run verification — workflow 50890728516

The corrected partial-archive workflow completed successfully on commit `e4300ef4c99ac4b511c218c57f35abe16a84a037`: [run 50890728516](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50890728516). Both `acquire-and-qa` and `acquire-control-era5` completed successfully. The event-day register validator passed and confirmed exactly 18 event days / 22 tracks. Both new unit-test modules passed: all five event-register tests and all four IEM archive-coverage tests.

The tornado IEM acquisition manifest reports 18 requested monthly files, with April 2026 and June 2026 unavailable. The QA crosswalk contains 18 event days; 16 have available +/-1-day archive coverage and two are explicitly marked `SOURCE_GAP`: BTV-20260416 (2026-04-16; missing 2026-04) and BTV-20260618 (2026-06-18; missing 2026-06). The corresponding QA summary reports 18 monthly files read, 1,494 raw rows, 16 candidate rows, 14 explicit tornado-type rows, 12 remark-only rows, zero unmatched/ambiguous rows, and two event windows with incomplete coverage. These are IEM candidate counts only; the official NWS confirmations and the June 18/19 date-field conflict documented above remain separate evidence.

The control IEM acquisition manifest reports all 26 requested monthly files present, with no missing months. Its crosswalk covers all 26 control candidate days with complete +/-1-day archive coverage. The downstream control ERA5 job also completed and regenerated artifact [17478506305](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50890728516/artifacts/17478506305); its comparison output remains explicitly descriptive-only (18 tornado event days vs. four strict-local control days, equal event-day weighting, no predictive or causal claims).

The source gap is therefore contained and correctly represented: it does not change the 18-day / 22-track scientific cohort, and it does not invalidate the fully covered control archive. Do not interpret the two missing IEM months as zero reports or claim that the IEM crosswalk independently verifies those two tornado days.

## Additional historical source reconciliations — December 21, 2026

### June 5, 2010 — Craftsbury EF1 rating resolved

The final NCEI Storm Events record, event 224127, explicitly lists Craftsbury Common as an EF1 tornado and its episode narrative describes a brief EF1 tornado in Craftsbury. This agrees with the EFC SED EF1 rating. The verified track register now uses EF1 rather than the prior EF0–EF1 range. The SED endpoint pair and 2.09-mi path remain unchanged; the 18:30Z timestamp remains approximate because it matches the LSR report time. Source: https://www.ncei.noaa.gov/stormevents/eventdetails.jsp?id=224127.

### August 3, 2010 — Peacham primary survey source reconciliation complete

The cached NCEI Storm Events 2010 details file identifies event 242662 as a BTV-assigned **NWS Storm Survey** record for Peacham, Caledonia County: EF0, 0.14-mi path, 50-yd width, coordinates 44.3359N/-72.2191W, and 20:35–20:36 local standard time. Converting local standard time to UTC gives 01:35–01:36Z on August 4, while the local event date remains August 3. The episode narrative describes an isolated supercell crossing Peacham near Foster Pond and a convergent debris field indicative of a tornado; the event narrative describes hundreds of softwood trees downed, uprooted, or snapped. The EFC SED endpoints and 01:35Z timestamp match this record. The verified track register now cites event 242662 and retains the August 3 local date / August 4 UTC timestamp distinction. Source: https://www.ncei.noaa.gov/stormevents/eventdetails.jsp?id=242662.

### May 29, 2026 — North Hammond / Chippewa Bay, NY

The NWS DAT feature remains the primary geometry source and is marked QC=Y. The DAT line supplies EF0 geometry, a 0.0997-mi path, endpoints, and 22:08Z. The NCEI Storm Events narrative says video indicated an EF0 tornado touched down in a nearby corn field, toppled an apple tree, and lifted a well cover into a barn window. A secondary survey digest of the NWS DAT reports 22:07–22:08Z, 75-mph peak wind, 0.1-mi path, and 40-yd width: https://nationalstorms.com/tornadoes/new-york/2026-05-29-st-lawrence-county/. The 2026 track register now uses a 22:07–22:08Z occurrence window and retains the DAT endpoints. No separate BTV event-summary narrative was located; the current event inclusion is supported by the QC=Y NWS DAT survey and NCEI narrative, while final NCEI Storm Data publication remains pending. Do not represent the final Storm Data record as complete.

## EFC DAT timestamp reconciliation — July 2023 and June 2025

A closer comparison of the EFC DAT stormdate fields against the official BTV/SED occurrence times shows that these are not simple local-time-to-UTC or midnight rollover differences:

- **July 13, 2023 — Benson to Hortonia EF0:** the cohort's SED occurrence estimate is 22:04Z July 13. The DAT QC=Y geometry matches the surveyed path, but its stormdate is 20:12Z July 14, **22 h 08 min later**. NWS BTV's Advanced Skywarn training material independently confirms the July 13 Benson-to-Hortonia EF0 track; SPC storm reports list the Hortonia and Hyde Manor tornado reports at 22:15Z and 22:21Z July 13. Keep the SED/NWS event time and DAT geometry; do not use the DAT stormdate as occurrence time. Sources: https://www.weather.gov/media/btv/Skywarn/AdvancedSkywarnRadarSatellite.pdf#page=96 and https://tornadolivemap.com/reports/2023-07-13/.
- **June 10, 2025 — Beekmantown EF0:** the official NWS BTV survey places touchdown at approximately 3:38–3:40 PM EDT (19:38–19:40Z June 10). The DAT QC=Y line geometry matches the surveyed path, but its stormdate is 22:27Z June 11, **about 26 h 48 min after the NWS survey midpoint**. Retain NWS survey/PNS occurrence time and geometry; use the DAT line only as geometry corroboration. Source: https://www.weather.gov/btv/A-Review-of-the-Beekmantown-New-York-EF-0-Tornado-on-10-June-2025.

These examples reinforce the provenance rule: EFC combines DAT survey footprints and Storm Events records; DAT geometry can be valuable while individual timestamp fields require separate validation. The official NWS/SED occurrence chronology remains primary. The EFC itself describes the distinction between DAT and SED inputs and notes that the catalog is for research/informational use, not a substitute for certified Storm Events records: https://www.ncei.noaa.gov/products/event-footprint-catalog.

The EFC crosswalk review now records the offsets and explicit handling. No event date, track geometry, ERA5 valid time, or cohort count was changed by this documentation update.

## Register, sampling-plan, and EFC rebuild verification

The source-register updates triggered three successful GitHub Actions workflows from the latest source-data commits:

- [Sampling plan run 50898569591](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50898569591) — success; artifact 17479053160.
- [EFC download/crosswalk run 50898569585](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50898569585) — success; artifact 17478724662.
- [Cohort integrity audit run 50898570411](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50898570411) — success; artifact 17480836028.

The rebuilt integrity artifact reports 18 event days, 22 track records, 22 unique track IDs, 17 tracks with complete endpoint pairs, five tracks with sourced report points only, zero errors, and zero warnings. The sampling-plan artifact reports 107 track-hour rows, 91 event-day composite rows across all 18 event days, all 22 tracks time-anchored, zero full-event-day-only samples, and event-day composite weights summing to 1.0. The spatial summary reports 56 sample points (17 start/midpoint/end triplets plus five sourced report points); the five report points remain explicitly distinct from path geometry.

The EFC artifact redownloaded all 17 annual files (2010–2026; 72,564,402 bytes) and returned 17 WFO BTV-associated features: eight SED and nine DAT, with all nine DAT features marked QC=Y. The refreshed crosswalk preserves the July 2023 and June 2025 DAT timestamp anomalies as unmatched next-date rows rather than silently joining them to the wrong event day. It also confirms the 2026 May 29 and June 18 line geometries and the April 16 SED/DAT records. The automated same-local-date crosswalk is still a first-pass aid; manual source reconciliation remains the gate for all register changes.

The five point-only tracks are now explicitly enumerated in TORNADO_COHORT_AUDIT.md: June 1, 2004 Constable; June 9, 2004 southeast of Gouverneur; July 8, 2004 Mooers; July 18, 2008 North Cambridge EF0; and May 9, 2009 Washington Village. The audit table was corrected to include Washington Village and to distinguish the four newly resolved point-only records from the five total point-only tracks in the complete cohort.

The May 29, 2026 track window update (22:07–22:08Z) and the June 5/August 3 historical metadata updates did not change the selected ERA5 hour for their tracks. These successful runs rebuild the sampling plan and integrity artifacts; they do not recalculate the previously generated ERA5 diagnostics.
