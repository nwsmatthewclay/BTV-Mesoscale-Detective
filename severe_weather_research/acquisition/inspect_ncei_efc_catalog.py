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
    report["status"] = "pass" if report["objects"] else "review"
    (OUT / "ncei_efc_object_listing.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "attempts": report["attempts"],
        "objects_found": len(report["objects"]),
        "geojson_or_json_objects": len(report["geojson_objects"]),
        "sample_names": [item.get("name") for item in report["geojson_objects"][:30]],
    }, indent=2))
    # Listing access is exploratory; a permission failure is recorded for review,
    # not treated as a failure of the tornado research pipeline.
    return 0


if __name__ == "__main__":
    sys.exit(main())
