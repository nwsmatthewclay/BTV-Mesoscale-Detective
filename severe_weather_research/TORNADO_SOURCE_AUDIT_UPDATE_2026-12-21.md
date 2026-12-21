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
