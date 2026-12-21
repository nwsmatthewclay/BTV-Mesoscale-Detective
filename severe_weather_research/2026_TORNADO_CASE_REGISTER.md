# BTV Tornado Research — 2026 Case Register

Updated: 2026-12-13  
Status: working research register; not a final climatological analysis.

## Scope and counting rules

The raw catalog contained 17 historical candidate days through 2025. The 2026 additions include April 16, May 29, and June 18. The current working acquisition set is 18 event days / 22 track rows after excluding two confirmed out-of-CWA dates (July 21, 2003; August 21, 2019) and incorporating the July 26, 2011 Lemington, VT-to-Colebrook, NH EF0 cross-border event and the May 29, 2026 St. Lawrence County EF0 event. The August 11, 2024 Pikes Corner event is now confirmed by an official NWS BTV PNS as a brief EF-U tornado (unknown rating), and is included. June 1, 2004 is confirmed by an official BTV LSR and NCEI Storm Events event 5408506, which supplies a Constable point/time; June 9, 2004 has two NCEI BTV-assigned F0 records with one endpoint pair and one point; July 8, 2004 Mooers has an NCEI point/time record. August 3, 2010 is supported by NOAA-derived county Storm Data summaries, although its original NWS survey record remains to be retrieved. This is not yet the frozen final cohort. Event days and individual tornado tracks are different units: June 18 contains two distinct surveyed tornado tracks. Do not collapse them into one track or count each track as a separate independent synoptic event day.

A case enters the verified-track subset only when supported by an NWS damage survey or official NWS public information statement. IEM LSR rows remain candidate reports until cross-checked; LSR report/valid time may be delayed from actual occurrence time.

## April 16, 2026 — Williamstown, Vermont EF1

NWS BTV event analysis: https://www.weather.gov/btv/Williamstown_Tornado_April_16_2026

- Rating EF1; estimated peak wind 90 mph; path length 0.54 mi; maximum width 200 yd.
- Local occurrence: approximately 9:15–9:18 PM EDT April 16.
- UTC occurrence: approximately 01:15–01:18 UTC April 17. The ERA5 manifest therefore requests both April 16 and April 17 UTC.
- Broader event context: supercells crossed northern New York into southern/central Vermont; hail up to 1.75 inches and damaging-wind impacts occurred elsewhere in the event. Do not assign those broader impacts to the tornado track itself.
- NWS discussion describes CAPE exceeding 1000 J/kg over southern/central Vermont by mid/late afternoon, 0–6-km shear 60+ kt, a shortwave/500-hPa jet-streak influence, and an inverted-V/low-level dry-layer signal in a NAM 3-km Rutland sounding. These are NWS-source diagnostics, not ERA5-derived values.
- QA flag: the article's pre-storm discussion appears to contain a 2025 year typo. Preserve this as a source QA note.
- Exact track endpoints still need transcription from the NWS survey/map.

## June 18, 2026 — two Vermont EF1 tornadoes

NWS BTV event index: https://www.weather.gov/btv/recentwx  
Dedicated NWS event PDF: https://www.weather.gov/media/btv/events/18June2026_Vermont_Tornadoes.pdf

The dedicated PDF link is listed by NWS BTV but has not yet been retrieved for direct inspection. Track values below are working values cross-checked against NWS PNS / NWS DAT-derived survey listings; verify against the PDF before final publication.

### South Lincoln, Addison County
- EF1; estimated peak wind 105 mph; path 0.31 mi; max width 200 yd.
- On ground 17:31–17:33 UTC (1:31–1:33 PM EDT).
- NWS PNS coordinates: start 44.1014 N, 73.0156 W; end 44.1046 N, 73.0113 W.

### Western Woodstock, Windsor County
- EF1; estimated peak wind 100 mph; path approximately 1.34 mi; max width 550 yd.
- On ground 18:35–18:38 UTC (2:35–2:38 PM EDT).
- The 1.34-mi / 550-yd values are from an NWS DAT-derived survey listing; final confirmation against the original NWS PDF remains outstanding.

## Track-level dataset

See `tornado_tracks_2026.csv` in this directory. Unknown coordinates are left blank rather than inferred.

## ERA5 acquisition

See `tornado_era5_manifest.csv` and `download_tornado_era5.py`.

- Inclusive UTC daily windows are explicit in the manifest.
- April 16 local evening requires April 16 and April 17 UTC.
- June 18 requires the full event day to capture pre-convective and both tornado windows.
- Historical cases use full UTC event days until reliable track-specific times are verified.
- Pressure-level and single-level GRIBs are stored by case and UTC date.
- The workflow is manual-dispatch only; it is not triggered automatically by commits.

ERA5 is for the synoptic/mesoscale environment, not tornado-scale circulation.

## Evidence hierarchy and safeguards

1. NWS damage survey / official NWS event analysis.
2. Official NWS PNS or LSR with coordinates and time.
3. NOAA Storm Data / NCEI when available.
4. IEM LSR archive as cross-check, not sole confirmation.
5. Secondary sources as leads only.

Keep track-level extraction separate from event-day weighting. Do not treat the original all-hazard catalog time/location bounds as tornado-specific. Historical entries with unresolved geographic inclusion or identity remain provisional.


## Historical cases verified in the current audit pass

These cases have official WFO BTV event reviews and should be represented as track-level records, while keeping the independent event day as the composite sampling unit.

### July 21, 2003 — southern Vermont tornado (exclude from BTV-only cohort)
- NWS Albany's historical account documents a long-track tornado beginning near North Pownal, continuing through Bennington, and ending near Stratton Pond in western Windham County.
- The documented track is in Bennington/Windham Counties, which are outside the BTV CWA. Exclude from the BTV-only tornado cohort; retain in a Vermont-wide or WFO ALY comparison set.
- This is a strong match to the 2003-07-21 catalog date, but retain the report-to-track crosswalk as an explicit audit item until original source records are reconciled.

### July 18, 2008 — North Cambridge, Vermont (include; two touchdowns)
- Official NWS BTV review confirms two brief tornado touchdowns: an initial EF0 near North Cambridge Road and a second EF1 near a Route 108 farmstead.
- The NWS review gives a shared eyewitness event window of 3:27–3:35 PM EDT (19:27–19:35 UTC). NCEI Storm Events records 128100 and 128102 refine the two touchdown times to 19:27Z and 19:28–19:29Z, respectively.
- Event 128100 (EF0) has a single-point location at 44.6993 N, 72.8428 W, with 0.20-mi path and 75-yd width. Event 128102 (EF1) has endpoints 44.6980 N, 72.8319 W to 44.6963 N, 72.8261 W, with 0.31-mi path and 100-yd width.
- The survey narrative describes a broader 6–7 mi damage corridor that includes straight-line wind damage; do not assign that full corridor to the tornado tracks. The NCEI event coordinates isolate the tornado-specific geometry.

### May 9, 2009 — Washington, Vermont (include)
- Official NWS BTV review confirms an EF1 tornado near Washington in Orange County, developing around 21 UTC and tracking southeast through the village.
- Approximate path length 0.5 mi; strongest width several hundred yards; estimated winds 90–100 mph.
- The time is an approximate event-development time, not a precise start/end interval. Retrieve the linked PNS and digitize track endpoints before treating it as a precise point-time match.

### July 16, 2009 — Williamstown area, Vermont (include)
- Official NWS BTV review confirms an EF0 tornado several miles south of Williamstown, with estimated maximum winds 55–75 mph.
- The review's radar discussion shows the tornadic circulation strengthening around 23:00–23:05 UTC; this is a provisional radar window, not yet a survey-confirmed touchdown interval.
- The same event produced a separate record hail-producing supercell near Westford. Keep hazard-specific track and report matching separate.
- Retrieve the linked PNS and digitize the tornado track before finalizing time/location.

### Current cohort caution
The July 21, 2003 case is a likely out-of-CWA exclusion, while the July 18, 2008 and May/July 2009 cases are confirmed BTV-CWA tornado cases. The remaining 2004, 2010, 2021, 2022, 2023, 2024 and 2025 historical dates still require the same source-level review. The cohort remains provisional.


### June 1, 2004 — Constable, Franklin County, New York (include; point geometry)
- NCEI Storm Events event 5408506 lists an F0 tornado at Constable, Fountain Street, with a 0.1-mi path and 10-yd width. The event point is 44.93333 N, 74.28333 W.
- NCEI begin/end times are local standard time: 17:05–17:08 LST converts to 22:05–22:08 UTC. This aligns closely with the NWS BTV LSR at 22:00 UTC, which reports a tornado near the Burke/Constable town line.
- This is a sourced single-point location, not a surveyed endpoint pair. The original NWS survey/PNS remains outstanding; retain moderate location/time confidence.



### June 9, 2004 — St. Lawrence County, New York (include; two F0 tracks)
- Official NWS BTV event review confirms two F0 tornadoes in St. Lawrence County.
- **Chippewa Bay (NCEI event 5408602):** endpoints 44.45000 N, 75.75000 W to 44.43000 N, 75.71667 W; 20:15–20:25 UTC after converting NCEI local-standard times; NCEI geometry 2.0 mi x 350 yd. NWS BTV describes approximately 3 mi x 1/4 mi, so preserve the dimension discrepancy.
- **Southeast of Gouverneur (NCEI event 5408603):** point 44.32000 N, 75.43333 W; 20:40–20:45 UTC after local-standard-time conversion. NWS BTV describes approximately 900 ft x 300 ft; NCEI lists 0.2 mi x 100 yd. Treat the coordinate as a single point, not track endpoints.
- The NCEI event times overlap the radar TVS windows in the NWS review. Preserve the two tracks as separate records and do not map the Richville LSR one-to-one to either track.

### July 8, 2004 — Mooers, New York (include; point geometry from NCEI)
- The June 2025 NWS BTV Beekmantown tornado review retrospectively confirms a prior Clinton County tornado near Mooers on July 8, 2004.
- NCEI Storm Events event 5413920 provides an F0 point at 44.95000 N, 73.56667 W, 14:15–14:20 local standard time (19:15–19:20 UTC), with a 0.1-mi path and 50-yd width.
- The NCEI point is retained as a sourced single-point location, not a track endpoint pair. Original NWS survey/PNS remains outstanding.

### June 5, 2010 — Craftsbury, Vermont (include)
- A contemporaneous BTV local storm report records a survey-confirmed EF0–EF1 tornado near Craftsbury, Orleans County, with an approximate 18:30 UTC report/survey time and a discontinuous damage path.
- The IEM candidate row gives a location near 2 WSW Craftsbury (44.62 N, 72.41 W). Treat this as a report location, not a verified track endpoint. Exact endpoints and path length still need the original PNS/survey.

### August 3, 2010 — Caledonia County, Vermont (provisional include; UTC rollover)
- A secondary county tornado-history index identifies an EF0 tornado in Caledonia County with a local touchdown time of 9:35 PM EDT August 3.
- That converts to 01:35 UTC August 4. The ERA5 manifest has been extended through August 4 UTC to avoid dropping the event hour.
- Exact town, coordinates, and original official NWS/Storm Data survey remain to be verified. Keep provisional until that source check is complete.


## Cohort status after this audit pass

- Raw catalog candidates: 17 historical event days through 2025, plus 2 in 2026.
- Removed from BTV-only acquisition: July 21, 2003 (southern VT / ALY) and August 21, 2019 (Windham County VT / ALY). The two separate July 26, 2011 Kirkland/Oneida County NY tracks surveyed by NWS BGM remain excluded; the Lemington, VT-to-Colebrook, NH cross-border tornado is included as a BTV event.
- The current 18-event-day / 22-track working manifest includes July 8, 2004 Mooers and August 11, 2024 Pikes Corner based on official NWS BTV confirmation. The cohort is still provisional because other historical source reviews remain open.
- Current ERA5 manifest: 18 event days / 22 track rows, including July 26, 2011 Lemington/Colebrook and May 29, 2026 St. Lawrence County. July 8, 2004 Mooers and August 11, 2024 Pikes Corner are confirmed by official NWS BTV material; June 1, 2004 Burke/Constable is supported by the official BTV LSR. August 3, 2010 remains supported by NOAA-derived county records pending retrieval of the original survey and includes August 4 UTC for its late-evening local occurrence.
- Do not call the cohort final: source verification remains incomplete for June 1, 2004, August 3, 2010, and the remaining later historical cases.


## Additional historical cases reviewed — 2021 through 2025

### March 26, 2021 — Middlebury, Vermont EF1
- Official NWS BTV analysis documents a brief EF1 tornado near Painter Road, on the ground approximately 1:40–1:41 PM EDT (17:40–17:41 UTC).
- Estimated maximum wind 110 mph; path approximately 0.6 mi; maximum width 75 yd.
- Survey narrative: start 1.4 mi northeast of Middlebury at the end of Juniper Lane; end 2.0 mi northeast of Middlebury north of Painter Road. The article text does not provide numeric start/end coordinates, so these remain blank in the track table.
- The event analysis describes a low-CAPE/high-shear setting, with SBCAPE likely below 1000 J/kg, 60–80 kt surface-6-km shear and roughly 200 m²/s² 0–1-km SRH from SPC mesoanalysis. These are published event diagnostics, not ERA5 calculations.

### July 18, 2022 — Addison and Waltham/Vergennes, Vermont (two tracks)
- Official NWS survey/PNS confirms two separate tornado touchdowns from one long-track rotating shower. Treat as two tracks but one independent event day.
- Addison EF1: 90 mph, 1.0 mi path, 50 yd width, 22:50–22:52 UTC; start 44.0828/-73.3069, end 44.0939/-73.2966.
- Waltham/Vergennes EF0: 70 mph, 0.7 mi path, 25 yd width, 22:55–22:57 UTC; start 44.1319/-73.2723, end 44.1388/-73.2624. NWS notes the second track's locations were estimated from video and radar.
- The official review characterizes the parent storm as a low-topped rotating shower in a very moist environment with limited instability.

### July 13, 2023 — Benson to Hortonia, Vermont EF0
- NWS BTV Advanced Skywarn training material identifies an EF0 tornado with estimated 85 mph winds, tracking from Benson to Hortonia across Warrior Lakes.
- Exact start/end times, coordinates, path length and maximum width are not stated in the extracted training material. Keep these fields blank pending the original PNS/survey.

### August 11, 2024 — Pikes Corner, New York (confirmed EF-U)
- IEM archive candidates include a broadcast-media EF0 row and a separate funnel-cloud/possible-tornado row in Pikes Corner, St. Lawrence County.
- Official NWS BTV PNS confirms a brief tornado based on photos and videos relayed by local broadcast media. A ground survey was not possible because the area was not conducive to survey and there was no structural damage. NWS assigned EF-U (unknown), with preliminary peak wind 65 mph, path 0.25 mi, width 10 yd, and a one-minute duration. Start 44.275409/-75.514383 at 18:18 UTC; end 44.278382/-75.511889 at 18:19 UTC. Retain EF-U; do not relabel EF0.

### June 10, 2025 — Beekmantown, New York EF0
- Official NWS BTV review and PNS confirm an EF0 tornado around 3:38–3:40 PM EDT (19:38–19:40 UTC).
- Estimated peak wind 65–75 mph; path approximately 0.5 mi; maximum width 100 yd.
- Preliminary PNS start point 44.763/-73.497 on the west side of Durand Road; end point 44.767/-73.488 north of Route 22. NWS explicitly cautions that these preliminary points may be refined.

## Important correction — July 8, 2004
The earlier quarantine of July 8, 2004 was incorrect. The official NWS BTV June 2025 Beekmantown review explicitly identifies the previous confirmed tornado in Clinton County as the F0 that struck Mooers on July 8, 2004. Restore this date to the BTV tornado cohort and ERA5 manifest. The 2004 event's exact time, coordinates and survey details still need retrieval from the original PNS/Storm Data record.

## Current open cohort questions
- June 1, 2004 Franklin County NY: provisional pending primary NWS/NOAA confirmation.
- August 3, 2010 Caledonia County VT: provisional pending primary NWS/NOAA confirmation.

- July 8, 2004 Mooers NY: confirmed event, but exact track metadata still missing.
- July 13, 2023 Benson–Hortonia: confirmed event, but exact track metadata still missing.
- Remaining early historical dates and the 2026 June 18 PDF need additional source-level review.


## June 1, 2004 — Burke/Constable, Franklin County NY
The official NWS BTV LSR lists a tornado spotted on the Burke/Constable town line at 6:00 PM EDT (22:00 UTC). NOAA-derived county tornado summaries report an F0 path of 0.1 mi and 10 yd width. No surveyed start/end coordinates are available in the sources retrieved so far. The case is now included as a confirmed tornado event day.

## August 3, 2010 — Caledonia County VT
NOAA-derived county tornado-history summaries identify one EF0 tornado on August 3, 2010, with touchdown at 9:35 PM EDT, path length 0.14 mi and width 50 yd. This converts to 01:35 UTC August 4, and the manifest correctly spans both UTC dates. The original NWS survey/Storm Data text and exact town/coordinates remain to be retrieved; retain moderate confidence in the track metadata.


## Cohort review correction — August 11, 2024

The earlier quarantine decision was too conservative. The official NWS BTV PNS, distributed August 13, 2024, explicitly confirms a brief tornado at Pikes Corner based on photos and videos. A ground survey was not feasible because there was no structural damage and the location was not conducive to survey. NWS assigned EF-U (unknown), not EF0. The PNS reports preliminary 65 mph peak wind, 0.25-mi path, 10-yd width, and a one-minute duration, with start/end coordinates 44.275409/-75.514383 and 44.278382/-75.511889. The event is now included in the working cohort with EF-U retained as published.

## Cohort review correction — June 1, 2004

The official BTV storm report lists a tornado spotted on the Burke/Constable town line at 6:00 PM EDT (22:00 UTC). NOAA-derived county records list an F0 path of 0.1 mi by 10 yd. This is included as one tornado event day; no start/end track coordinates were available in the retrieved source material.


## July 26, 2011 — Lemington, Vermont to Colebrook, New Hampshire EF0 (include)

- The NWS BTV event-day summary identifies a weak, short-lived EF0 tornado near Lemington in Essex County, Vermont, along the New Hampshire border with Colebrook.
- The NWS GYX Storm Data narrative states that the tornado touched down on the Vermont side of the Connecticut River and then crossed into Colebrook, NH. This confirms a BTV-CWA touchdown even though the path continued into the GYX CWA.
- Event time: 5:14 PM EDT (21:14 UTC), consistent with the NOAA/NCEI EFC SED timestamp.
- EFC SED provides a 0.48-mi BTV-side segment from 44.8933/-71.5167 to 44.8967/-71.5081. The full cross-border SPC/Storm Events track is listed as 0.9 mi x 100 yd. Preserve both source-specific lengths until their geometries are reconciled.
- This is one BTV event day and one track record. It is not the separate pair of July 26, 2011 Kirkland/Oneida County NY tornadoes surveyed by NWS Binghamton.
- Source crosswalk: https://archive.tornadotitans.com/2011/07/26/ (reproduces the NWS BTV and GYX event narratives and the storm-day summary).
