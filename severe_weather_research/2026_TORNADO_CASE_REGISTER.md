# BTV Tornado Research — 2026 Case Register

Updated: 2026-12-13  
Status: working research register; not a final climatological analysis.

## Scope and counting rules

The modern tornado cohort previously contained 17 candidate event days through 2025. Add April 16 and June 18, 2026 as two additional event days, for a working cohort of 19 days. Event days and individual tornado tracks are different units: June 18 contains two distinct surveyed tornado tracks. Do not collapse them into one track or count each track as a separate independent synoptic event day.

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
