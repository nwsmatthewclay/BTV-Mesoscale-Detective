# BTV Tornado Research — 2026 Case Register

Updated: 2026-12-13  
Status: working research register; not a final climatological analysis.

## Scope and counting rules

The modern tornado cohort previously contained 17 candidate event days through 2025. Add the April 16 and June 18, 2026 Vermont events as two additional event days, for a working cohort of 19 days. Event days and individual tornado tracks are different units: June 18 contains two distinct surveyed tornado tracks. Do not collapse them into one track or count each track as a separate independent synoptic event day.

A case enters the verified-track subset only when supported by an NWS damage survey or official NWS public information statement. IEM LSR rows remain candidate reports until cross-checked; LSR report/valid time may be delayed from actual occurrence time.

## Case A — April 16, 2026: Williamstown, Vermont EF1

**Verification source:** NWS Burlington event analysis, “Williamstown, Vermont EF-1 Tornado April 16, 2026”  
URL: https://www.weather.gov/btv/Williamstown_Tornado_April_16_2026

- Rating: EF1
- Estimated peak wind: 90 mph
- Path length: 0.54 mi
- Maximum path width: 200 yd
- Local occurrence: evening of April 16, 2026 EDT; NWS analysis places the tornado around 9:15–9:18 PM EDT.
- UTC handling: the local evening occurrence falls on **April 17 UTC**. ERA5 acquisition must therefore include April 16 UTC pre-event hours and April 17 UTC through the event/post-event period.
- Storm context: supercell thunderstorms crossed northern New York into southern/central Vermont. The broader event included hail up to 1.75 inches and damaging-wind impacts; these are event context, not tornado-track attributes.
- NWS environmental discussion describes CAPE exceeding 1000 J/kg over southern/central Vermont by mid/late afternoon, 0–6-km shear of 60+ kt, a shortwave/500-hPa jet-streak influence, and an inverted-V/low-level dry-layer signal in a NAM 3-km Rutland sounding. These are source-described forecast/environmental diagnostics, not ERA5-derived measurements.
- QA note: the NWS article's pre-storm discussion contains an apparent year typo referring to April 16, 2025. Preserve this as a source QA flag rather than silently altering the source.

**Research actions**
1. Extract ERA5 for April 16–17 UTC with a window covering the pre-event environment; do not use the old same-day-only 00–03 UTC logic.
2. Geolocate the surveyed track midpoint and preserve the NWS track geometry if available.
3. Compare ERA5 fields with the NWS article's radar and sounding analysis, clearly labeling differences in resolution and source.
4. Keep the separate microburst/wind-damage area out of the tornado-track geometry.

## Case B — June 18, 2026: Vermont tornadoes

**Primary event page:** NWS Burlington Recent Weather Event Summaries  
URL: https://www.weather.gov/btv/recentwx  
Listed report: “The Vermont Tornadoes of 18 June 2026”  
NWS PDF supplied for this research: https://www.weather.gov/media/btv/events/18June2026_Vermont_Tornadoes.pdf

The official event page confirms that NWS BTV published a dedicated event summary. The linked PDF has not yet been successfully retrieved for direct inspection in this research session; consequently, the following track details are provisional pending direct PDF verification.

### Track B1 — South Lincoln, Vermont
- Rating: EF1
- Estimated peak wind: 105 mph
- Reported path length: 0.31 mi
- Reported maximum width: 200 yd
- NWS PNS coordinates/time from the available record: start near 44.1014 N, 73.0156 W at 1:31 PM EDT; end near 44.1046 N, 73.0113 W at 1:33 PM EDT.
- Approximate UTC occurrence window: 17:31–17:33 UTC June 18.

### Track B2 — Woodstock / Bridgewater area, Vermont
- Rating: EF1
- Reported estimated peak wind: about 100 mph.
- Secondary summaries disagree on path length, width, and duration. Values reported include a 1.34-mi path and, elsewhere, a substantially longer 6.8-mi track. These figures must **not** be selected or averaged until the official NWS PDF is inspected.
- Approximate local occurrence: afternoon of June 18 EDT. Exact UTC timing and track coordinates remain to be transcribed from the official survey.

**Research actions**
1. Retrieve and inspect the official NWS PDF; use it to settle Woodstock track length, width, start/end coordinates, timing, and peak wind.
2. Transcribe both track geometries as separate records.
3. Use separate track-time windows for local environmental extraction while retaining June 18 as one synoptic event day for event-day-weighted composites.
4. Review the morning NWS decision-support briefing as a forecast-context source, not as post-event verification.

## ERA5 acquisition requirements for both 2026 cases

- Request pressure-level and single-level fields over the established BTV research domain.
- Include sufficient pre-event hours and the full UTC date transition for April 16 local evening.
- For June 18, cover the pre-convective period through both afternoon tornado windows.
- Retain hourly timestamps in UTC and explicitly record the local-time conversion (EDT = UTC−4).
- Do not infer tornado-scale rotation, updraft strength, or damage intensity from ERA5 grid fields.
- Keep track-level extraction and event-day composite weighting as separate products.

## Evidence hierarchy

1. NWS damage survey / official NWS event analysis.
2. Official NWS PNS or LSR with specific coordinates and time.
3. NOAA Storm Data / NCEI record when available.
4. IEM LSR archive as an acquisition/cross-check source, not sole confirmation.
5. Secondary news reports only as leads where official source detail is inaccessible.

## Current blockers

- Direct inspection of the June 18 NWS PDF is required to resolve Woodstock survey discrepancies.
- Exact track geometry for April 16 should be transcribed from the NWS source rather than approximated from narrative place descriptions.
- The ERA5 downloader's event-date rollover logic must be corrected and tested before 2026 acquisition.
- The legacy 17-day event catalog is an event-day index, not a complete track-level tornado database. Do not treat its all-hazard time/location bounds as tornado-specific.

## Next deliverables

1. A normalized track-level CSV for all verified tornado tracks in the 19-day working cohort.
2. A source-audit table documenting each track's evidence, confidence, CWA inclusion, and unresolved fields.
3. A corrected ERA5 acquisition manifest and workflow.
4. Case-study maps and narrative analyses after data QA.
