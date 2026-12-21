# NOAA/NCEI Event Footprint Catalog — BTV Tornado Crosswalk Review

Updated: 2026-12-20  
Status: **2010–2026 EFC crosswalk integrated into the 18-event-day / 22-track working cohort; source-scope audit and diagnostic QA updated December 21**

## Source and coverage

The NOAA/NCEI Event Footprint Catalog (EFC) annual tornado GeoJSON files were accessed from the public `noaa-ncei-ipg/datasets/event-catalog/tornado/` bucket for 2010–2026.

- Annual files available: 17.
- WFO BTV-associated features: 17.
- Source mix: 8 SED features and 9 DAT features.
- DAT features with `qc=Y`: 9.
- The crosswalk has 17 features but not 17 distinct tornadoes: some DAT and SED records describe the same track, and some DAT timestamps differ from the matching SED/NWS event time.
- Latest cohort crosswalk: 11 feature rows match a current BTV track by local event date; two additional DAT features are unmatched by date because their timestamps fall on the following UTC/local date despite geometry matching the July 2023 and June 2025 SED/PNS tracks. These are treated as source-date discrepancies, not new tornadoes.
- EFC feature geometry is commonly a polygon. Some features also carry separate `*_line` attributes. Preserve the distinction; do not call a polygon centroid a track midpoint.

The automated date-only crosswalk is a first pass. Manual matching by date, location, EF rating, path geometry, and source metadata is required before modifying the verified register.

Documentation:
- https://www.ncei.noaa.gov/products/event-footprint-catalog
- https://www.ncei.noaa.gov/sites/default/files/2026-08/EFC%20Data%20Information%20Sheet_v6.pdf
- Annual file example: https://storage.googleapis.com/noaa-ncei-ipg/datasets/event-catalog/tornado/2023_tornado_footprint.geojson

## Recommended upgrades to existing tracks

| Event day | EFC evidence | Recommended handling |
|---|---|---|
| 2010-06-05 | SED EF1; 18:30Z; endpoints 44.6200,-72.4200 to 44.6100,-72.3800; 2.09 mi | Replace the single report-location point with SED endpoint samples. Promote timing from report-time-only to approximate occurrence time, but retain moderate confidence because the EFC time matches the LSR report time. Resolve the rating to EF1: the final NCEI Storm Events record (event 224127) explicitly lists Craftsbury Common EF1 and its episode narrative identifies a brief EF1 tornado; this agrees with the EFC SED rating. |
| 2010-08-03 | SED EF0; 01:35Z Aug 4; endpoints 44.3359,-72.2191 to 44.3369,-72.2168; 0.14 mi | Add endpoint geometry to the existing time-anchored case. Source reconciliation is now complete against NCEI Storm Events event 242662, a BTV-assigned NWS Storm Survey record for Peacham (EF0, 0.14 mi, 50 yd, 20:35–20:36 local standard time = 01:35–01:36Z Aug 4). Its episode narrative describes the isolated supercell crossing Peacham near Foster Pond and a convergent debris field indicative of a tornado; the event narrative describes hundreds of softwood trees downed, uprooted, or snapped. EFC SED endpoints and 01:35Z time match. Keep the local event date August 3 and UTC timestamp on August 4. |
| 2012-05-29 | SED EF0; 19:25Z; endpoints 44.6965,-72.2609 to 44.6928,-72.2592; 0.27 mi | Replace the identical rounded PNS endpoints with the more precise SED coordinates. Keep the NWS PNS timing and note the small path-length difference. |
| 2021-03-26 | DAT, QC=Y; 17:50–17:55Z; endpoints match the NWS PNS | Independent geometry confirmation; no material register change needed. |
| 2022-07-18 | DAT, QC=Y; one polygon feature for the first track and a separate `*_line` feature for the second | Confirms the two-track event-day structure and supports the current track endpoints. Keep the two tracks separate but the event day as one synoptic case. |
| 2023-07-13 | SED EF0 at 22:04Z with endpoints 43.7316,-73.3608 to 43.7824,-73.1341; a DAT QC=Y feature has nearly identical geometry but a stormdate of 2023-07-14 20:12Z | Use the SED event time and DAT survey geometry together, with an explicit timestamp-discrepancy note. Promote from event-day-only to approximate occurrence time; use moderate confidence until the DAT/SED time conflict is reconciled. |
| 2024-08-11 | SED endpoints 44.2754,-75.5144 to 44.2771,-75.5133; differs slightly from NWS PNS endpoints | Retain the NWS PNS coordinates as primary. Record the EFC SED difference as a source discrepancy; do not silently replace the PNS path. |
| 2025-06-10 | SED endpoints match the NWS PNS. A DAT QC=Y line feature has nearly identical geometry but a stormdate of 2025-06-11 22:27Z | Retain PNS/SED timing and coordinates. Use the DAT line as geometry corroboration only; its timestamp is not consistent with the event-day record. |
| 2026-04-16 | DAT QC=Y endpoints 44.0928,-72.5268 to 44.0918,-72.5161; SED event time 2026-04-17 01:15Z matches the NWS local-evening event window, while DAT time is 2026-04-16 19:14Z | Add DAT endpoints. Keep the NWS/SED 01:15–01:18Z timing and document the DAT timestamp discrepancy. |
| 2026-06-18 — Lincoln | DAT QC=Y line endpoints 44.1014,-73.0156 to 44.1046,-73.0113; 0.3105 mi; 17:32Z | Confirms the existing Lincoln track coordinates and time. |
| 2026-06-18 — Woodstock | DAT QC=Y line endpoints 43.5928,-72.6089 to 43.6036,-72.5884; 1.3442 mi; 18:38Z | Add these endpoints to the existing Woodstock track, which currently lacks coordinates. |

## New event candidates revealed by EFC

### July 26, 2011 — Lemington, Vermont to Colebrook, New Hampshire EF0

- EFC source: SED; WFO: BTV; EF0; event time 21:14Z. EFC endpoints: 44.8933,-71.5167 to 44.8967,-71.5081; EFC path length 0.48 mi.
- The NWS BTV event-day write-up identifies a weak, short-lived EF0 tornado near Lemington in Essex County, Vermont, along the New Hampshire border with Colebrook. The NWS GYX Storm Data narrative says the tornado touched down on the Vermont side of the Connecticut River and then crossed into Colebrook, NH.
- The 5:14 PM EDT event time (21:14Z) agrees with the EFC SED timestamp. The broader SPC/Storm Events track is listed as 0.9 mi long and 100 yd wide; retain the 0.48-mi EFC SED geometry as the BTV-side segment and the 0.9-mi value as the full cross-border track. Do not overwrite one with the other without reconciling the source geometries.
- This is a confirmed BTV-CWA event day because the tornado touched down on the Vermont side. It is distinct from the two July 26, 2011 Kirkland/Oneida County tornado tracks documented by NWS Binghamton; those BGM tracks remain excluded.
- **Handling:** included in the current ERA5 manifest and historical track register as one BTV event day / one BTV-side track, with moderate track-metadata confidence. The December 21 scope audit now explicitly excludes only the two separate Kirkland/Oneida County BGM tracks while retaining Lemington as a BTV-CWA event. Preserve the source-specific segment/full-track lengths and cross-border note.

### May 29, 2026 — St. Lawrence County, NY

- EFC source: DAT; `qc=Y`; EF0; event time 22:08Z.
- Line endpoints: 44.4960,-75.7181 to 44.4946,-75.7176; path length 0.0997 mi.
- DAT comments describe a brief tornado over a corn field with an apple tree and well-cover damage.
- **Current handling (December 21, 2026):** retain as one BTV event day / track with high-confidence NWS DAT QC=Y survey geometry. The DAT feature supplies EF0, a 0.0997-mi line, endpoints, and 22:08Z; the NCEI Storm Events narrative describes video indicating a tornado in a corn field with an apple tree toppled and a well cover lifted into a barn window. An independent survey digest of the NWS DAT reports 22:07–22:08Z, EF0, 75-mph peak wind, 0.1-mi path, and 40-yd width. The track register now uses a 22:07–22:08Z occurrence window and retains the DAT endpoints. No separate BTV event-summary narrative was located; final NCEI Storm Data publication is still pending, so keep the event-day inclusion supported by the QC=Y NWS DAT survey and NCEI narrative while treating final Storm Data values as provisional. Secondary summary: https://nationalstorms.com/tornadoes/new-york/2026-05-29-st-lawrence-county/.

Both cases are now represented in the current 18-event-day / 22-track ERA5 working cohort. Lemington's BTV-side inclusion is separated from the excluded Kirkland tracks; the May 29, 2026 DAT case remains provisional pending local event-summary reconciliation.

## Important metadata caveats

1. **SED and DAT are not interchangeable.** SED is an official Storm Events record; DAT geometry is based on NWS damage assessment. A DAT feature marked `qc=Y` is the preferred geometry source when it is available.
2. **DAT timestamps are not always consistent with matching SED/NWS event times.** The July 2023, June 2025, and April 2026 examples above must be treated as source discrepancies. Geometry can be corroborated without adopting the inconsistent timestamp.
3. **Line attributes and polygon geometry are separate.** For line features, use the `*_line` endpoints and source/QC fields; do not read the polygon's sentinel `-99` endpoint fields as missing track geometry.
4. **WFO attribution and CWA inclusion are separate checks.** The 2011-07-26 event is included because NWS BTV identifies the Lemington, VT tornado and NWS GYX states it touched down on the Vermont side before crossing into New Hampshire; retain the cross-border segment distinction.
5. **EFC coverage begins in 2010.** It cannot resolve the older 2004–2009 tracks.

## Next actions

1. Reconcile the 2011-07-26 EFC 0.48-mi BTV-side segment with the 0.9-mi full cross-border SPC/Storm Events track; preserve both source-specific values and the explicit BTV-vs-BGM track distinction.
2. Complete any remaining local-office follow-up for the 2026-05-29 case if a standalone BTV event summary or final Storm Data entry becomes available; the current inclusion is supported by the QC=Y NWS DAT survey and NCEI narrative, with final Storm Data still pending.
3. Reconcile the 2023, 2025, and 2026-04-16 DAT/SED timestamp discrepancies without replacing the NWS/SED event time with an inconsistent DAT timestamp.
4. Revisit the five single-point-only tracks for additional official survey geometry, but do not infer endpoints from point records.
5. Preserve the EFC crosswalk artifact and before/after review so every source-driven register change remains reproducible.
