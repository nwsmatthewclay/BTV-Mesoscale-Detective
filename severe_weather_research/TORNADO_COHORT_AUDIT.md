# Tornado Cohort Audit — BTV CWA Geographic Eligibility

Updated: 2026-12-13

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

**Decision:** Exclude from the BTV-only cohort. The survey location is in Oneida County, far outside the BTV CWA. Preserve the date and both tracks in a regional comparison archive if useful. The original catalog's one tornado-report count under-represents the two surveyed tracks.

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

The storm-report table contains a Richville tornado report at 4:45 PM EDT, 44.42 N, 75.39 W, with the remark “Tornado hit a house.” This LSR is a candidate link to the survey record, but available material does not establish a one-to-one match between the Richville report and either surveyed tornado track.

**Decision:** Keep the event day in the BTV cohort and represent two surveyed tracks. Do not infer that one LSR row equals one tornado track.

## Cohort accounting implications

- Original historical event-day list: 17 dates through 2025.
- Three dates are excluded from the BTV-only cohort: July 21, 2003 (southern Vermont / ALY), July 26, 2011 (Oneida County NY / BGM), and August 21, 2019 (Windham County VT / ALY).
- The two 2026 Vermont event days remain included: April 16 (Williamstown) and June 18 (two tracks, one synoptic event day).
- The current working ERA5 manifest therefore contains **16 BTV-CWA event days**. It remains provisional pending source-level checks of the included historical cases.
- Track count is not equal to event-day count. Track multiplicity must be preserved separately.

## Remaining audit priorities

1. Verify every remaining historical event date against an official NWS survey or PNS and a geographic location.
2. Reconcile the catalog's event-day date with actual local occurrence date and UTC timestamp.
3. Check the original event-day source for dates that appear inconsistent with the NWS BTV event archive.
4. Separate BTV-CWA events from broader Vermont/NY regional events.
5. Only after these checks, freeze the cohort manifest for the final tornado composites.

## Scientific handling

Use BTV-CWA membership as the inclusion criterion for the primary operational climatology. Keep out-of-CWA cases in a clearly labeled regional comparison set; do not silently discard them from the broader severe-weather history. Event-day weighting and track-level analyses remain distinct.
