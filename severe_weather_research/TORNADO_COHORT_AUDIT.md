# Tornado Cohort Audit — BTV CWA Geographic Eligibility

Updated: 2026-12-20

## Purpose

The source event-day catalog is a starting index, not a fully verified BTV-CWA tornado-track database. This audit checks geographic eligibility and track multiplicity against official NWS and NOAA/NCEI sources before environmental composites are calculated.

## Confirmed exclusions from the BTV-only cohort

### July 21, 2003 — Pownal to Bennington and western Windham County, Vermont

The historical event account describes a long-track tornado beginning in Pownal, continuing northeast through Bennington, and extending into western Windham County. NWS Burlington's service area excludes Bennington and Windham Counties; the documented track is therefore outside the BTV CWA and belongs in a Vermont-wide / regional comparison set, not the BTV-only cohort.

Secondary geographic documentation: https://anrweb.vt.gov/PubDocs/DEC/FoF/Production/PDFs/LocalHazardMitigationPlan_Bennington_Uploaded_2021_07_16_at_2_46_38PM.pdf

BTV service-area reference: https://www.weather.gov/media/btv/Skywarn/AdvancedSkywarnRadarSatellite.pdf

**Decision:** Exclude from the BTV-only ERA5 manifest. Preserve the event in the regional severe-weather history.

### July 26, 2011 — Kirkland, Oneida County, New York

NWS Binghamton documents two separate EF0 tornado tracks near Kirkland:
- Track 1: 12:55–12:56 PM EDT; 0.9 mi; 100–125 yd wide; 43.05 N, 75.43 W to 43.05 N, 75.41 W.
- Track 2: approximately 1:03 PM EDT; 0.1 mi; 100 yd wide; 43.03 N, 75.34 W to 43.03 N, 75.33 W.

Official source: https://www.weather.gov/bgm/pastSevereJuly262011

**Decision:** Exclude these two Oneida County tracks from the BTV-only cohort. Important distinction: the same calendar date also has a separate WFO BTV-associated NCEI EFC SED feature near the Vermont side of the Connecticut River (44.8933–44.8967 N, 71.5167–71.5081 W). That is a different location and a separate provisional BTV candidate; it is not either Kirkland track. The BTV-side feature is included provisionally with moderate confidence pending final CWA-boundary and original Storm Data review.

### August 21, 2019 — Windham, Windham County, Vermont

NWS Albany confirms an EF1 tornado in Windham, Vermont:
- Estimated time: 5:05 PM EDT.
- Estimated peak wind: 105–110 mph.
- Path length: 0.75 mi.
- Maximum width: 350 yd.
- Coordinates: 43.19 N, 72.73 W to 43.19 N, 72.72 W.

Official source: https://www.weather.gov/media/aly/Past_Events/2019/Tornado_Aug212019_Windham.pdf

NWS Burlington explicitly states it serves all Vermont except Bennington and Windham Counties. NWS Albany's coverage map lists Windham County in the Albany CWA.

BTV service-area source: https://www.weather.gov/media/btv/Skywarn/AdvancedSkywarnRadarSatellite.pdf  
NWS Albany coverage map: https://www.weather.gov/media/aly/Skywarn/APPENDIX%20D_2020.pdf

**Decision:** Exclude from the BTV-only cohort. Retain in a Vermont-wide / regional comparison set.

## Confirmed inclusion; track matching remains unresolved

### June 9, 2004 — St. Lawrence County, New York

NWS Burlington's event archive explicitly identifies the June 9, 2004 event as including two F0 tornadoes in St. Lawrence County, New York.

Official BTV event index: https://www.weather.gov/btv/recentwx  
Official BTV storm-report table: https://www.weather.gov/media/btv/events/09June2004/LSRBTV.pdf

The storm-report table contains a Richville tornado report at 4:45 PM EDT, 44.42 N, 75.39 W, with the remark “Tornado hit a house.” This LSR is a candidate link to the survey record, but available material does not establish a one-to-one match between the Richville report and either surveyed tornado track.

**Decision:** Keep the event day in the BTV cohort and represent two surveyed tracks. Do not infer that one LSR row equals one tornado track. Both tracks remain radar-context-only for time sampling until better occurrence-time evidence is found.

## Current cohort accounting — December 20, 2026

- Current provisional BTV ERA5 manifest: **18 event days**.
- Current track register: **22 individual tracks**, all with unique IDs.
- The 18 event days comprise the original 16-day working cohort plus the EFC-supported 2011-07-26 BTV-side SED candidate and 2026-05-29 DAT QC=Y EF0 event.
- The 2011-07-26 BTV-side record is distinct from the excluded Oneida County/BGM Kirkland tornadoes on the same date.
- The 2026-05-29 DAT feature is marked QC=Y and is treated as a high-confidence new candidate pending final WFO event-summary cross-check.
- Structural audit: **passed** — 18 manifest days, 22 track records, 22 unique track IDs, no integrity errors.

## Timing-quality classification

| Time basis | Track count | Handling |
|---|---:|---|
| Verified occurrence window | 6 | Time-anchored primary sample |
| Approximate occurrence window | 6 | Time-anchored primary sample |
| Approximate occurrence time | 6 | Time-anchored primary sample |
| Radar context only | 2 | Context only; not touchdown-time matched |
| Report time only | 1 | Context only |
| Event day only | 1 | Context only |

The remaining event-day-only case is July 8, 2004 (Mooers, NY). The report-time-only case is June 1, 2004 (Burke/Constable town line). The two June 9, 2004 St. Lawrence County tracks remain radar-context-only. June 5, 2010 has been upgraded to approximate occurrence time using the EFC SED timestamp, which matches the LSR time; this remains moderate confidence.

## Spatial sampling status — December 20, 2026

The expanded spatial sample manifest contains **46 points across 16 tracks and 14 event days**:

- 15 tracks have endpoint pairs and generate start, midpoint, and end samples.
- One additional track has a single explicitly sourced report-location point. It remains a `reported_point` sample and is never labeled as a surveyed endpoint or midpoint.
- Six of the 22 tracks still have no defensible spatial sample point. No town/county centroids or inferred coordinates are substituted.
- The 18-event-day track-hour plan contains 183 rows; the deduplicated event-day/hour plan contains 146 rows. Each of the 18 event days has a total composite sampling weight of exactly 1.0.

### EFC-supported geometry updates

- **June 5, 2010 — Craftsbury, VT:** EFC SED supplies endpoints 44.62 N, 72.42 W to 44.61 N, 72.38 W and an 18:30Z timestamp matching the LSR time. The track now has endpoint samples; timing is approximate and confidence remains moderate. The EFC SED EF1 rating differs from the legacy EF0–EF1 range, which is retained pending rating reconciliation.
- **August 3, 2010:** EFC SED supplies endpoints 44.3359 N, 72.2191 W to 44.3369 N, 72.2168 W, EF0, 0.14-mi path, and 01:35Z Aug 4 time.
- **July 26, 2011 — BTV-side EFC record:** EFC SED supplies an EF0, 0.48-mi track at 21:14Z with endpoints 44.8933 N, 71.5167 W to 44.8967 N, 71.5081 W. This is a provisional BTV candidate near the VT/NH border; verify the CWA boundary and original Storm Data narrative.
- **May 29, 2012 — Wolcott, VT:** EFC SED supplies more precise endpoints 44.6965 N, 72.2609 W to 44.6928 N, 72.2592 W. NWS PNS timing is retained; the small EFC/PNS path-length difference is documented.
- **March 26, 2021 — Middlebury, VT:** EFC DAT QC=Y geometry independently confirms the NWS PNS endpoints 44.0267 N, 73.1447 W to 44.0332 N, 73.1380 W. The register retains a widened 17:40–17:55 UTC approximate window because PNS report timing differs from the event-analysis touchdown description.
- **July 18, 2022:** EFC DAT QC=Y polygon/line features confirm the two separate tracks and support their current endpoints.
- **July 13, 2023 — Benson to Hortonia, VT:** EFC SED supplies a 22:04Z occurrence-time estimate and a track from 43.7316 N, 73.3608 W to 43.7824 N, 73.1341 W. A DAT QC=Y feature has nearly identical geometry but a stormdate of July 14, 20:12Z. The register uses the SED time and DAT geometry, with the discrepancy explicitly documented. This case is no longer event-day-only; it is approximate occurrence time.
- **August 11, 2024:** EFC SED endpoints differ slightly from the NWS PNS path; retain PNS coordinates as primary and record the EFC difference.
- **June 10, 2025:** EFC SED endpoints confirm the NWS PNS path. A DAT QC=Y line feature has nearly identical geometry but a June 11 timestamp; use PNS/SED time and retain the DAT timestamp discrepancy.
- **April 16, 2026 — Williamstown, VT:** EFC DAT QC=Y supplies endpoints 44.0928 N, 72.5268 W to 44.0918 N, 72.5161 W. The SED timestamp 01:15Z Apr 17 matches the NWS local-evening event window; a separate DAT timestamp of 19:14Z Apr 16 conflicts, so retain NWS/SED timing and DAT geometry.
- **June 18, 2026 — Lincoln and Woodstock, VT:** EFC DAT QC=Y confirms the Lincoln track and supplies the previously missing Woodstock endpoints 43.5928 N, 72.6089 W to 43.6036 N, 72.5884 W.

## Control cohort status

Twenty-six provisional non-tornadic severe-weather candidate dates were assembled from the 30-case severe-weather manifest. The first IEM LSR screen read 26 monthly files (2,113 raw rows), found two matched funnel-cloud reports (August 16, 2007 near South Hero and July 8, 2014 near Potsdam), and found zero matched explicit tornado-type LSR rows in the 26 candidate date windows. This is screening evidence only; none of the 26 dates is yet a confirmed non-tornadic control. The two funnel-cloud dates require review.

## Remaining audit priorities

1. Complete source-level review of the provisional 2011-07-26 BTV-side SED case and the 2026-05-29 DAT QC=Y case.
2. Reconcile DAT/SED timestamp discrepancies for July 2023, June 2025, and April 2026 without replacing the NWS/SED event time with an inconsistent DAT timestamp.
3. Review the six tracks that still lack defensible spatial sample points; do not force complete spatial coverage.
4. Complete official NWS/NCEI verification of the 26 control candidates; IEM LSR absence is not proof of no tornado.
5. Add PWAT/DCAPE and validate a subset of ERA5 profiles against independent observed soundings.
6. Expand the historical sample before drawing local climatological thresholds or probabilities.

## Scientific handling

Use BTV-CWA membership as the inclusion criterion for the primary operational climatology. Keep out-of-CWA cases in a clearly labeled regional comparison set; do not silently discard them from the broader severe-weather history. Same-date tornadoes in different counties/WFOs must remain separate spatial tracks and be assigned to the correct CWA. Event-day weighting and track-level analyses remain distinct.
