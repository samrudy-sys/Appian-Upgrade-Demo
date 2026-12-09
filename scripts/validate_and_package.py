#!/usr/bin/env python3
"""Validate Appian XML well-formedness + UUID integrity and package into an importable ZIP."""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from audit_appian_upgrade import scan_appian_xml

ROOT = Path(__file__).resolve().parent.parent
APP_DIR = ROOT / "appian-app"
DIST_ZIP = ROOT / "dist" / "claims-case-management-25.1.zip"


def collect_manifest_uuids(manifest_path: Path) -> set[str]:
    tree = ET.parse(manifest_path)
    root = tree.getroot()
    return {
        el.text.strip()
        for el in root.findall(".//associatedObjects//uuids/uuid")
        if el.text and el.text.strip()
    }


def collect_object_uuids(app_files_dir: Path) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for xml_path in sorted(app_files_dir.rglob("*.xml")):
        tree = ET.parse(xml_path)
        root = tree.getroot()
        uuid_el = root.find(".//uuid")
        if uuid_el is None or not uuid_el.text or not uuid_el.text.strip():
            raise ValueError(f"Missing <uuid> in {xml_path}")
        found[uuid_el.text.strip()] = xml_path
    return found


def build_zip(app_dir: Path, output_zip: Path) -> None:
    output_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(app_dir.rglob("*")):
            if path.is_file():
                zf.write(path, arcname=str(path.relative_to(app_dir)))


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and package Appian export ZIP.")
    parser.add_argument("--strict", action="store_true", help="Fail if any HIGH 25.1 deprecation remains")
    args = parser.parse_args()

    manifest_uuids = collect_manifest_uuids(APP_DIR / "META-INF" / "appian.xml")
    object_uuids = collect_object_uuids(APP_DIR / "application_files")

    missing = manifest_uuids - set(object_uuids.keys())
    extra = set(object_uuids.keys()) - manifest_uuids
    if missing or extra:
        print(f"FAIL: UUID mismatch between META-INF/appian.xml and application_files/! missing={missing} extra={extra}", file=sys.stderr)
        return 1

    print(f"PASS: XML well-formed and all {len(manifest_uuids)} object UUIDs match META-INF/appian.xml")

    findings = scan_appian_xml(APP_DIR)
    high = [f for f in findings if f.severity == "HIGH"]
    if args.strict and high:
        print(f"FAIL: {len(high)} HIGH severity Appian 25.1 deprecations remain in appian-app/", file=sys.stderr)
        for f in high:
            print(f"  - [{f.rule_id}] {f.object_name} ({f.file}): {f.detail}", file=sys.stderr)
        return 1

    build_zip(APP_DIR, DIST_ZIP)
    print(f"PASS: Built Appian deployment package -> {DIST_ZIP.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
