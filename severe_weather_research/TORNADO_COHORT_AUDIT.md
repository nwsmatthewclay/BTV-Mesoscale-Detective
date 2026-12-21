# Tornado Cohort Audit — BTV CWA Geographic Eligibility

Updated: 2026-12-20

## Purpose

The source event-day catalog is a starting index, not a fully verified BTV-CWA tornado-track database. This audit checks geographic eligibility and track multiplicity against official NWS sources before environmental composites are calculated.

## Confirmed exclusions from the BTV-only cohort

### July 21, 2003 — Pownal to Bennington and western Windham County, Vermont

The historical event account describes a long-track tornado beginning in Pownal, continuing northeast through Bennington, and extending into western Windham County. NWS Burlington's service area excludes Bennington and Windham Counties; the documented track is therefore outside the BTV CWA and belongs in a Vermont-wide / regional comparison set, not the BTV-only cohort.

Secondary geographic documentation: https://anrweb.vt.gov/PubDocs/DEC/FoF/Production/PDFs/LocalHazardMitigationPlan_Bennington_Uploaded_2021_07_16_at_2_46_38PM.pdf

BTV service-area reference: https://www.weather.gov/media/btv/Skywarn/AdvancedSkywarnRadarSatellite.pdf

**Decision:** Exclude from the BTV-only ERA5 manifest. Preserve the event in the regional severe-weather history. Reconcile the original tornado report/track crosswalk before using it in any regional comparison.

## Confirmed exclusions from the BTV-only cohort

### July 26, 2011 — Kirkland, Oneida County, New York

NWS Binghamton documents **two separate EF0 tornado tracks** near Kirkland:
- Track 1: 12:55–12:56 PM EDT; 0.9 mi; 100–125 yd wide; 43.05 N, 75.43 W to 43.05 N, 75.41 W.
- Track 2: approximately 1:03 PM EDT; 0.1 mi; 100 yd wide; 43.03 N, 75.34 W to 43.03 N, 75.33 W.

Official source: https://www.weather.gov/bgm/pastSevereJuly262011

**Decision:** Exclude these two Kirkland tracks from the BTV-only cohort. The survey location is in Oneida County, far outside the BTV CWA. Preserve both tracks in a regional comparison archive. **This exclusion applies only to the Kirkland/Oneida County tornadoes. It does not exclude the separate July 26, 2011 Lemington, Vermont-to-Colebrook, New Hampshire EF0 tornado**, which touched down on the BTV side of the Connecticut River and is included as a distinct BTV event/track in the current EFC crosswalk. See `TORNADO_EFC_CROSSWALK_REVIEW.md` and `acquisition/tornado_tracks_historical_verified.csv`.

## Confirmed exclusions from the BTV-only cohort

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

**Decision:** Exclude from the BTV-only cohort. Retain in a Vermont-wide / regional comparison set. This is a confirmed Vermont tornado, but not a BTV-CWA tornado.

## Confirmed inclusion; track matching remains unresolved

### June 9, 2004 — St. Lawrence County, New York

NWS Burlington's event archive explicitly identifies the June 9, 2004 event as including **two F0 tornadoes in St. Lawrence County, New York**.

Official BTV event index: https://www.weather.gov/btv/recentwx  
Official BTV storm-report table: https://www.weather.gov/media/btv/events/09June2004/LSRBTV.pdf

The storm-report table contains a Richville tornado report at 4:45 PM EDT, 44.42 N, 75.39 W, with the remark “Tornado hit a house.” NCEI Storm Events provides two separate BTV-assigned tornado records that align with the NWS survey:

- **Event 5408602 — Chippewa Bay:** F0; NCEI coordinates 44.45000 N, 75.75000 W to 44.43000 N, 75.71667 W; 15:15–15:25 local standard time, converted to 20:15–20:25 UTC. NCEI lists 2.0 mi x 350 yd, while the NWS BTV event review describes approximately 3 mi x 1/4 mi; preserve this dimension discrepancy.
- **Event 5408603 — southeast of Gouverneur:** F0; NCEI single-point location 44.32000 N, 75.43333 W; 15:40–15:45 local standard time, converted to 20:40–20:45 UTC. NWS BTV describes a roughly 900-ft x 300-ft track; NCEI lists 0.2 mi x 100 yd. Treat the NCEI coordinate as a point, not endpoints.

The NCEI times overlap the radar TVS/circulation windows discussed in the BTV review. The Richville LSR is still not assigned one-to-one to either surveyed track.

**Decision:** Keep the event day in the BTV cohort and represent two distinct tracks. Use the NCEI endpoint pair for Chippewa Bay and the NCEI point for Gouverneur; preserve the NWS/NCEI size discrepancies.

## Cohort accounting implications

- The current working ERA5 manifest contains **18 provisional BTV-CWA event days and 22 track records**.
- July 21, 2003 (southern Vermont / ALY) and August 21, 2019 (Windham County VT / ALY) are excluded from the BTV-only cohort.
- The two July 26, 2011 Kirkland/Oneida County NY tracks are excluded, but the separate Lemington, VT-to-Colebrook, NH tornado on the same date is included as a BTV-CWA border event.
- The two 2026 additions (May 29 in St. Lawrence County and June 18 in Vermont) are included; June 18 retains two distinct tracks but one independent event-day weight.
- Track count is not equal to event-day count. Track multiplicity must be preserved separately.

## Spatial sampling status — December 21, 2026

The current structural register contains 18 event days and 22 individual track records. The rebuilt ERA5 sampling plan contains **107 track-hour rows** and **91 event-day composite rows** across all 18 event days; each event-day composite's weights sum to 1.0. The spatial manifest contains **56 sample points across all 22 tracks and all 18 event days**: 17 tracks with endpoint pairs (51 points) and five tracks with sourced single-point locations.

- **Zero of the 22 tracks remain without a sourced spatial sample point.** The six previously unresolved tracks were matched to NCEI Storm Events records: June 1, 2004 Constable; June 9, 2004 Chippewa Bay and Gouverneur; July 8, 2004 Mooers; and July 18, 2008 North Cambridge EF0 and EF1. Of those six newly resolved records, four remain single-point geometries and two have endpoint pairs. Across the full 22-track register, five tracks are single-point-only (including the earlier May 9, 2009 Washington Village case); no endpoints were fabricated.
- The expanded profile extraction has passed with **32,683 vertical-profile rows** and **271 point/time samples** across all 22 tracks / 18 event days. It opened 40 unique GRIB files (20 hourly file pairs), flagged 1,849 below-ground rows, found zero spatial points without time rows, and reported zero extraction errors.
- The expanded MetPy diagnostics have passed with **107 primary track-hour rows**, **856 separate 3x3-neighborhood sensitivity rows**, 22 track-level summaries, and 18 event-day summaries. Every reported field has 100% valid coverage across the 107 primary rows; there are zero calculation errors, zero kinematic review rows, and no QA failures.
- All 18 event days and 22 tracks are now represented in the expanded profile and diagnostic outputs. The four formerly unsampled event days are no longer absent from the diagnostic composite.

Newly incorporated source details:

- **May 9, 2009 — Washington, VT:** the NWS PNS gives an approximate occurrence around 5 PM EDT; the official LSR table supplies one report location at 44.11 N, 72.43 W. This is retained as a report point only, not a surveyed track endpoint. PNS: https://www.weather.gov/media/btv/events/09May2009/PNS.pdf
- **July 16, 2009 — Williamstown, VT:** the NWS PNS provides an estimated time of 7:05 PM EDT and track endpoints 44.07 N, 72.53 W to 44.06 N, 72.48 W. PNS: https://www.weather.gov/media/btv/events/16Jul2009/PNS.pdf
- **March 26, 2021 — Middlebury, VT:** the NWS PNS provides track endpoints 44.0267 N, 73.1447 W to 44.0332 N, 73.1380 W. Its 1:50–1:55 PM EDT window differs from the event-analysis article's approximate 1:40 PM EDT touchdown description, so the register retains a widened 17:40–17:55 UTC approximate window and moderate timing confidence. PNS: https://www.weather.gov/media/btv/TORPNS_032621.pdf
- **June 5, 2010 — Craftsbury, VT:** EFC SED supplies endpoints 44.62 N, 72.42 W to 44.61 N, 72.38 W and an 18:30 UTC timestamp matching the LSR time. The time remains approximate because it matches report time. The rating is resolved to EF1: final NCEI Storm Events event 224127 explicitly lists Craftsbury Common EF1 and its episode narrative identifies a brief EF1 tornado, agreeing with the EFC SED rating.

The 56 spatial sample points and 107 track-hour plan rows represent sampling availability and metadata completeness, not proof that every tornado track is fully spatially resolved or that the ERA5 environment is locally representative. Five tracks remain single-point-only; those samples must not be described as complete path sampling.

## Six historical additions with approximate occurrence windows

The six tracks added to the spatially sampled cohort have explicit but approximate occurrence windows. NCEI `BEGIN_DATE_TIME` values are local standard time in these records and were converted to UTC using the reported `CZ_TIMEZONE` offset (EST-5, therefore +5 hours). The windows remain classified as approximate; the conversion does not make the original report time exact.

| Track ID | Event | Approximate UTC window | Spatial status | Source note |
|---|---|---|---|---|
| BTV-TOR-20090509-01 | May 9, 2009 — Washington Village, VT | 21:00–21:05Z | Single point | NWS BTV PNS and LSR; 44.11N, 72.43W is a reported location, not a track endpoint or midpoint. |
| BTV-TOR-20040601-01 | June 1, 2004 — Constable, NY | 22:05–22:08Z | Single point | NCEI event 5408506; BTV LSR near Burke/Constable town line at about 22Z. |
| BTV-TOR-20040609-01 | June 9, 2004 — Chippewa Bay, NY | 20:15–20:25Z | Endpoint pair | NCEI event 5408602; NWS survey confirms F0; NWS path length about 3 mi versus NCEI 2 mi. |
| BTV-TOR-20040609-02 | June 9, 2004 — southeast of Gouverneur, NY | 20:40–20:45Z | Single point | NCEI event 5408603; NWS survey confirms second F0 and describes a roughly 900-ft by 300-ft path. |
| BTV-TOR-20040708-01 | July 8, 2004 — Mooers, NY | 19:15–19:20Z | Single point | NCEI event 5413920; retrospective NWS BTV review confirms the prior Mooers F0. |
| BTV-TOR-20080718-01 | July 18, 2008 — North Cambridge Road, VT (EF0) | 19:27–19:35Z | Single point | NCEI event 128100; first touchdown in the NWS shared eyewitness window. |
| BTV-TOR-20080718-02 | July 18, 2008 — Route 108 farmstead, VT (EF1) | 19:28–19:29Z | Endpoint pair | NCEI event 128102; second touchdown, kept separate from the broader damage corridor. |

The six time windows are retained as `approximate_occurrence_window` in the verified track register. Do not silently promote them to exact touchdown times. The NCEI standard-time conversion is documented per track in the source notes and should be preserved if the sample manifest is regenerated.

## Single-point track geometry review — five tracks

These five tracks have a sourced location and occurrence-time context but no defensible coordinate pair in the current verified register. A report point is not a track endpoint, midpoint, or path geometry. The ERA5 workflow samples the documented point only; no endpoints are inferred from path length, county, narrative direction, or neighboring tracks.

| Track ID | Event | Current point source | Geometry limitation / disposition |
|---|---|---|---|
| BTV-TOR-20040601-01 | June 1, 2004 — Constable, NY | [NCEI event 5408506](https://www.ncei.noaa.gov/stormevents/eventdetails.jsp?id=5408506); point 44.93333 N, 74.28333 W; [BTV LSR archive](https://mesonet.agron.iastate.edu/wx/afos/p.php?pil=LSRBTV&e=200406020000) reports a tornado near the Burke/Constable town line. | Point-only. No coordinate-bearing endpoint pair in the current BTV LSR/NCEI record. Retain the Fountain Street point. |
| BTV-TOR-20040609-02 | June 9, 2004 — southeast of Gouverneur, NY | [NCEI event 5408603](https://www.ncei.noaa.gov/stormevents/eventdetails.jsp?id=5408603); point 44.32000 N, 75.43333 W; [NWS BTV June 9 survey](https://www.weather.gov/media/btv/events/09June2004/09June2004.pdf) describes a roughly 900-ft by 300-ft path and includes Figure 21, a surveyed path map. | Point-only. The survey dimensions do not establish track orientation or endpoints. Preserve the NWS/NCEI size discrepancy. |
| BTV-TOR-20040708-01 | July 8, 2004 — Mooers, NY | [NCEI event 5413920](https://www.ncei.noaa.gov/stormevents/eventdetails.jsp?id=5413920); point 44.95000 N, 73.56667 W; [NWS BTV 2025 Beekmantown review](https://www.weather.gov/btv/A-Review-of-the-Beekmantown-New-York-EF-0-Tornado-on-10-June-2025) identifies the prior Clinton County F0 tornado near Mooers on July 8, 2004. | Point-only. Original 2004 primary survey geometry remains a source-review priority; do not treat the NCEI point as an endpoint. |
| BTV-TOR-20080718-01 | July 18, 2008 — North Cambridge Road, VT (EF0) | [NCEI event 128100](https://www.ncei.noaa.gov/stormevents/eventdetails.jsp?id=128100); point 44.6993 N, 72.8428 W; [NWS BTV July 18 survey](https://www.weather.gov/media/btv/events/18July2008/18July2008.pdf) provides the first touchdown location and shared eyewitness time window. | Point-only. Keep separate from the second EF1 touchdown, which has its own endpoint pair. |
| BTV-TOR-20090509-01 | May 9, 2009 — Washington Village, VT | [NWS BTV May 9 PNS](https://www.weather.gov/media/btv/events/09May2009/PNS.pdf) and LSR; point 44.11 N, 72.43 W; approximate 5 PM EDT occurrence and 0.5-mi path. | Point-only. The cited PNS/LSR location is a report point; no endpoint pair is supplied. |

**Source-geometry notes:** The June 9, 2004 NWS survey confirms the Gouverneur track and gives its dimensions, but the accessible text does not supply endpoint coordinates; the figure is retained as supporting survey evidence, not converted into a line. The July 18, 2008 NWS map depicts a broader 6–7 mile damage corridor that includes straight-line wind damage and two separate brief tornado touchdowns; that corridor is not a defensible geometry for the EF0 track alone. The May 9, 2009 PNS describes a west-to-east-southeast path through Washington Village but provides no endpoint pair. The 2025 NWS BTV review confirms the 2004 Mooers tornado but adds no track geometry.

**Current disposition:** retain all five point-only geometries as sourced sample locations. Continue looking for primary survey maps or coordinate-bearing records, but do not delay the cohort or manufacture line geometry. If new official endpoints are found, update the track register and sampling manifest together and rerun the affected ERA5 samples.

## Remaining audit priorities

1. **Complete — EFC 2010–2026 crosswalk:** the 17 WFO BTV-associated features have been reviewed as SED vs. DAT records, with geometry and timestamp discrepancies retained in `TORNADO_EFC_CROSSWALK_REVIEW.md`. EFC documentation: https://www.ncei.noaa.gov/products/event-footprint-catalog and https://www.ncei.noaa.gov/sites/default/files/2026-08/EFC%20Data%20Information%20Sheet_v6.pdf.
2. Complete source-level verification for remaining historical event dates and tracks. All 22 tracks now have occurrence-time anchors in the working manifest, but several are approximate and source confidence varies; time anchoring is not equivalent to fully verified survey metadata.
3. Reconcile the catalog's event-day date with actual local occurrence date and UTC timestamp, especially cross-midnight cases and EFC DAT/SED discrepancies.
4. Check original event-day sources for dates that appear inconsistent with the NWS BTV event archive, including the provisional May 29, 2026 DAT case.
5. Maintain track-level CWA decisions for dates containing both BTV and neighboring-WFO events. The July 26, 2011 Lemington track is included; the two separate Kirkland/Oneida County BGM tracks are excluded.
6. Revisit the five explicitly listed single-point tracks only if a primary survey map or coordinate-bearing source becomes available; retain the current sourced points and do not fabricate endpoints or path midpoints.
7. Only after these checks, freeze the cohort manifest for the final tornado composites.

## Scientific handling

Use BTV-CWA membership as the inclusion criterion for the primary operational climatology. Keep out-of-CWA cases in a clearly labeled regional comparison set; do not silently discard them from the broader severe-weather history. Event-day weighting and track-level analyses remain distinct.

## Event-day register synchronization — December 21, 2026

A final cross-register check found that the IEM LSR acquisition register had retained two previously excluded out-of-CWA dates (July 21, 2003 and August 21, 2019) and omitted two newer BTV event days (April 16 and June 18, 2026). The event-day register has been corrected to the current BTV cohort: **18 event days / 22 individual tracks**.

The new `acquisition/validate_tornado_event_day_register.py` check requires exact agreement among:
- Event-day IDs and dates in `tornado_event_days.csv`;
- Event dates in `tornado_era5_manifest.csv`;
- Track-level event-day IDs, dates, and per-day track counts in the historical and 2026 track registers.

The acquisition workflow now runs this validator and its unit tests before downloading IEM reports. The validation and test steps passed in [workflow run 50861946777](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50861946777). This is a register-consistency correction; it does not change the underlying 18-day ERA5 diagnostic artifact, which already used the current track/manifest cohort.

## IEM source-window coverage verification — December 21, 2026

The corrected acquisition workflow completed successfully in [run 50890728516](https://github.com/nwsmatthewclay/BTV-Mesoscale-Detective/actions/runs/50890728516). The register validator passed with **18 event days and 22 tracks**; the five event-register unit tests and four IEM archive-coverage tests all passed.

The IEM tornado archive has 18 requested monthly files, with **April 2026 and June 2026 unavailable**. The generated crosswalk marks exactly two event windows as `SOURCE_GAP`: April 16, 2026 and June 18, 2026. The other 16 event windows have complete requested-month coverage. The IEM QA summary reports 1,494 raw rows and 16 candidate rows; candidate counts remain source-audit leads, not independent event confirmation. The April Williamstown EF1 and June 18 Vermont tornadoes remain supported by their separate official NWS event sources; the June 18/19 PNS date-field discrepancy remains unresolved and explicitly documented above.

The separate control IEM archive is complete for all 26 requested monthly files and all 26 control candidate windows. This source coverage result does not convert the four strict-local comparison cases into a climatological null sample; their ERA5 values remain report-time context only.
