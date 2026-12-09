#!/usr/bin/env python3
"""Audit an exported Appian application package and custom Java plugins for Appian 25.1 deprecations."""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Finding:
    rule_id: str
    severity: str
    object_name: str
    uuid: str
    file: str
    detail: str


SAIL_RULES = [
    ("SAIL-001", "HIGH", re.compile(r"\b(load|with)\s*\("), "Deprecated load()/with() wrapper; migrate to a!localVariables()"),
    ("SAIL-002", "HIGH", re.compile(r"a!gridTextColumn\s*\(|totalCount\s*:"), "Legacy a!gridField/a!gridTextColumn; migrate to modern a!gridColumn + fv!row"),
    ("SAIL-003", "HIGH", re.compile(r"firstColumnContents\s*:|secondColumnContents\s*:"), "Deprecated a!formLayout column params; migrate to a!columnsLayout"),
    ("SAIL-004", "MEDIUM", re.compile(r"a!queryEntity\s*\("), "Legacy a!queryEntity; migrate to a!queryRecordType for synced records"),
    ("SAIL-005", "MEDIUM", re.compile(r"a!buttonWidgetSubmit\s*\("), "Deprecated a!buttonWidgetSubmit; migrate to a!buttonWidget(submit: true)"),
]

JAVA_RULES = [
    ("JAVA-001", "HIGH", re.compile(r"\.downloadLegacy\s*\("), "Removed in 25.1; replace with ContentService.getDocumentContent()"),
    ("JAVA-002", "HIGH", re.compile(r"\.getProcessVariableLegacy\s*\("), "Removed in 25.1; replace with ProcessExecutionService.getProcessVariable()"),
    ("JAVA-003", "HIGH", re.compile(r"javax\.xml\.bind\.DatatypeConverter"), "Removed in JDK 17; replace with java.util.Base64"),
]


def scan_appian_xml(app_dir: Path) -> list[Finding]:
    findings: list[Finding] = []
    for xml_path in sorted((app_dir / "application_files").rglob("*.xml")):
        rel = str(xml_path.relative_to(ROOT))
        tree = ET.parse(xml_path)
        root = tree.getroot()
        name_el = root.find(".//name")
        uuid_el = root.find(".//uuid")
        obj_name = name_el.text.strip() if name_el is not None and name_el.text else xml_path.stem
        obj_uuid = uuid_el.text.strip() if uuid_el is not None and uuid_el.text else "N/A"

        def_el = root.find(".//definition")
        if def_el is not None and def_el.text:
            sail = def_el.text
            for rule_id, severity, pattern, detail in SAIL_RULES:
                if pattern.search(sail):
                    findings.append(Finding(rule_id, severity, obj_name, obj_uuid, rel, detail))

        auth_el = root.find(".//authType")
        tls_el = root.find(".//tlsVersion")
        if (auth_el is not None and auth_el.text == "BASIC_AUTH") or (
            tls_el is not None and tls_el.text in {"TLSv1.0", "TLSv1.1"}
        ):
            findings.append(
                Finding(
                    "SEC-001",
                    "HIGH",
                    obj_name,
                    obj_uuid,
                    rel,
                    f"Legacy auth/TLS ({auth_el.text if auth_el is not None else '?'} / {tls_el.text if tls_el is not None else '?'}); migrate to OAUTH2_CLIENT_CREDENTIALS + TLSv1.3",
                )
            )
    return findings


def scan_java_plugins(plugins_dir: Path) -> list[Finding]:
    findings: list[Finding] = []
    for java_path in sorted(plugins_dir.rglob("src/main/java/**/*.java")):
        rel = str(java_path.relative_to(ROOT))
        text = java_path.read_text(encoding="utf-8")
        for rule_id, severity, pattern, detail in JAVA_RULES:
            if pattern.search(text):
                findings.append(Finding(rule_id, severity, java_path.stem, "plugin-java", rel, detail))

    for plugin_xml in sorted(plugins_dir.rglob("appian-plugin.xml")):
        rel = str(plugin_xml.relative_to(ROOT))
        text = plugin_xml.read_text(encoding="utf-8")
        if 'min="25.1' not in text:
            findings.append(
                Finding(
                    "JAVA-004",
                    "MEDIUM",
                    plugin_xml.parent.parent.parent.parent.name,
                    "plugin-descriptor",
                    rel,
                    'appian-plugin.xml minimum Appian version is below 25.1',
                )
            )
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Appian 23.4 -> 25.1 upgrade impact.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--fail-on-high", action="store_true", help="Exit non-zero if any HIGH finding exists")
    args = parser.parse_args()

    findings = scan_appian_xml(ROOT / "appian-app") + scan_java_plugins(ROOT / "plugins")

    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        high = sum(1 for f in findings if f.severity == "HIGH")
        med = sum(1 for f in findings if f.severity == "MEDIUM")
        print(f"# Appian 25.1 Upgrade Impact Report ({len(findings)} findings: {high} HIGH, {med} MEDIUM)\n")
        if not findings:
            print("All scanned Appian XML objects and Java plugins are 25.1 compliant.")
        else:
            print("| Rule | Severity | Object | File | Remediation |")
            print("|---|---|---|---|---|")
            for f in findings:
                print(f"| `{f.rule_id}` | **{f.severity}** | `{f.object_name}` | `{f.file}` | {f.detail} |")

    if args.fail_on_high and any(f.severity == "HIGH" for f in findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
