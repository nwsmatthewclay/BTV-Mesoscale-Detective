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


## Spatial sampling status — December 20, 2026

The current register contains 16 event days and 20 individual tornado-track records. The structural audit passes with 20 unique track IDs and no integrity errors. Two tracks remain event-day-only because no defensible occurrence-time anchor is available (July 8, 2004 and July 13, 2023).

The conservative spatial sample manifest now contains 24 sample points across 10 tracks and 9 event days:

- Eight track records have published endpoint pairs. Seven have distinct start/end coordinates and generate start, midpoint and end samples; one pair is coincident after rounding and is retained as one point rather than a zero-length track.
- Two additional tracks have a single explicitly sourced report location. These remain `reported_point` samples and are never labeled as surveyed endpoints or track midpoints.
- Ten of the 20 tracks still have no spatial sample point. No town/county centroids or inferred coordinates are substituted.

Newly incorporated source details:

- **May 9, 2009 — Washington, VT:** the NWS PNS gives an approximate occurrence around 5 PM EDT; the official LSR table supplies one report location at 44.11 N, 72.43 W. This is retained as a report point only, not a surveyed track endpoint. PNS: https://www.weather.gov/media/btv/events/09May2009/PNS.pdf
- **July 16, 2009 — Williamstown, VT:** the NWS PNS provides an estimated time of 7:05 PM EDT and track endpoints 44.07 N, 72.53 W to 44.06 N, 72.48 W. PNS: https://www.weather.gov/media/btv/events/16Jul2009/PNS.pdf
- **March 26, 2021 — Middlebury, VT:** the NWS PNS provides track endpoints 44.0267 N, 73.1447 W to 44.0332 N, 73.1380 W. Its 1:50–1:55 PM EDT window differs from the event-analysis article's approximate 1:40 PM EDT touchdown description, so the register retains a widened 17:40–17:55 UTC approximate window and moderate timing confidence. PNS: https://www.weather.gov/media/btv/TORPNS_032621.pdf
- **June 5, 2010 — Craftsbury, VT:** an IEM LSR archive candidate supplies a report location at 44.62 N, 72.41 W. This is retained as a report point only; the record remains report-time-only for temporal sampling.

The ERA5 track-hour plan contains 211 rows and the deduplicated event-day plan contains 174 rows. Each of the 16 event days has a total composite sampling weight of exactly 1.0. This confirms the metadata weighting logic, not the meteorological validity of any sampled environment.

## Remaining audit priorities

1. Query the NOAA/NCEI Event Footprint Catalog (EFC) for 2010-current tracks. Its tornado GeoJSON outputs are built primarily from NWS Damage Assessment Toolkit surveys and supplemented by Storm Events Database records; inspect source metadata and preserve the distinction between surveyed geometry and reconstructed SED footprints. EFC documentation: https://www.ncei.noaa.gov/products/event-footprint-catalog and https://www.ncei.noaa.gov/sites/default/files/2026-08/EFC%20Data%20Information%20Sheet_v6.pdf.
2. Complete source-level verification for all remaining historical event dates and tracks, especially the two event-day-only cases.
3. Reconcile the catalog's event-day date with actual local occurrence date and UTC timestamp.
4. Check the original event-day source for dates that appear inconsistent with the NWS BTV event archive.
5. Separate BTV-CWA events from broader Vermont/NY regional events.
6. Georeference the remaining 10 tracks only where official survey/PNS/Storm Data/EFC sources support a location; do not force complete spatial coverage.
7. Only after these checks, freeze the cohort manifest for the final tornado composites.

## Scientific handling

Use BTV-CWA membership as the inclusion criterion for the primary operational climatology. Keep out-of-CWA cases in a clearly labeled regional comparison set; do not silently discard them from the broader severe-weather history. Event-day weighting and track-level analyses remain distinct.
