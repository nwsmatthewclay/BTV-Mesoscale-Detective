#!/usr/bin/env python3
"""Inspect the public NOAA/NCEI Event Footprint Catalog object listing."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import requests

BUCKET = "noaa-ncei-ipg"
PREFIX = "datasets/event-catalog/"
OUT = Path("ncei_efc_listing")
OUT.mkdir(parents=True, exist_ok=True)


def list_json_api():
    url = f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o"
    token = None
    objects = []
    while True:
        params = {"prefix": PREFIX, "maxResults": 1000}
        if token:
            params["pageToken"] = token
        response = requests.get(url, params=params, timeout=60)
        response.raise_for_status()
        payload = response.json()
        objects.extend(payload.get("items", []))
        token = payload.get("nextPageToken")
        if not token:
            break
    return objects


def list_xml_api():
    url = f"https://storage.googleapis.com/{BUCKET}"
    response = requests.get(url, params={"prefix": PREFIX}, timeout=60)
    response.raise_for_status()
    return response.text


def main():
    report = {"bucket": BUCKET, "prefix": PREFIX, "attempts": [], "objects": []}
    try:
        objects = list_json_api()
        report["attempts"].append({"api": "gcs_json", "status": "success", "object_count": len(objects)})
        report["objects"] = [
            {
                "name": item.get("name"),
                "size": item.get("size"),
                "updated": item.get("updated"),
                "content_type": item.get("contentType"),
                "media_link": item.get("mediaLink"),
            }
            for item in objects
        ]
    except Exception as exc:
        report["attempts"].append({"api": "gcs_json", "status": "failed", "error": f"{type(exc).__name__}: {exc}"})
        try:
            xml_text = list_xml_api()
            (OUT / "bucket_listing.xml").write_text(xml_text, encoding="utf-8")
            report["attempts"].append({"api": "gcs_xml", "status": "success", "xml_saved": True})
        except Exception as xml_exc:
            report["attempts"].append({"api": "gcs_xml", "status": "failed", "error": f"{type(xml_exc).__name__}: {xml_exc}"})

    report["geojson_objects"] = [
        item for item in report["objects"]
        if str(item.get("name", "")).lower().endswith((".geojson", ".json"))
    ]

    # Inspect one recent annual tornado file and the dataset documentation so
    # the subsequent BTV crosswalk uses verified property names and provenance.
    docs = {}
    for filename in ("DOWNLOAD.md", "EFC_Dataset_README.md", "README.md"):
        item = next((x for x in report["objects"] if x.get("name") == f"{PREFIX}{filename}"), None)
        if item:
            response = requests.get(item["media_link"], timeout=60)
            response.raise_for_status()
            (OUT / filename).write_text(response.text, encoding="utf-8")
            docs[filename] = {"status": "downloaded", "bytes": len(response.content)}
    sample_item = next((x for x in report["objects"] if x.get("name") == f"{PREFIX}tornado/2023_tornado_footprint.geojson"), None)
    sample_schema = {"status": "not_found"}
    if sample_item:
        response = requests.get(sample_item["media_link"], timeout=120)
        response.raise_for_status()
        sample_data = response.json()
        features = sample_data.get("features", [])
        btv_features = []
        for feature in features:
            props = feature.get("properties") or {}
            if str(props.get("wfo", "")).upper() == "BTV" or str(props.get("wfo_line", "")).upper() == "BTV":
                btv_features.append({
                    "geometry_type": (feature.get("geometry") or {}).get("type"),
                    "properties": {
                        key: props.get(key) for key in (
                            "objectid", "event_id", "stormdate", "starttime", "endtime",
                            "startlat", "startlon", "endlat", "endlon", "length", "efscale",
                            "qc", "source", "wfo", "event_id_line", "starttime_line",
                            "endtime_line", "startlat_line", "startlon_line", "endlat_line",
                            "endlon_line", "length_line", "efscale_line", "qc_line",
                            "source_line", "comments", "comments_line"
                        )
                    }
                })
        sample_schema = {
            "status": "downloaded",
            "feature_count": len(features),
            "geojson_type": sample_data.get("type"),
            "crs": sample_data.get("crs"),
            "geometry_types": sorted({f.get("geometry", {}).get("type", "missing") for f in features}),
            "property_keys": sorted({key for feature in features for key in (feature.get("properties") or {}).keys()}),
            "btv_wfo_feature_count": len(btv_features),
            "btv_wfo_features": btv_features,
            "sample_features": features[:3],
        }
        (OUT / "sample_2023_tornado_features.json").write_text(json.dumps(sample_schema, indent=2), encoding="utf-8")
    report["documentation"] = docs
    report["sample_2023_schema"] = sample_schema
    report["status"] = "pass" if report["objects"] else "review"
    (OUT / "ncei_efc_object_listing.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "attempts": report["attempts"],
        "objects_found": len(report["objects"]),
        "geojson_or_json_objects": len(report["geojson_objects"]),
        "documentation": docs,
        "sample_2023_schema": {k: v for k, v in sample_schema.items() if k not in ("sample_features", "btv_wfo_features")},
        "sample_names": [item.get("name") for item in report["geojson_objects"][:30]],
    }, indent=2))
    # Listing access is exploratory; a permission failure is recorded for review,
    # not treated as a failure of the tornado research pipeline.
    return 0


if __name__ == "__main__":
    sys.exit(main())
