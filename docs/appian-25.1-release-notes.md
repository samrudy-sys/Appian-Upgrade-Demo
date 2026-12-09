# Appian 23.4 -> 25.1 Upgrade & Deprecation Guide

Target platform version: **Appian 25.1** (upgrading from **Appian 23.4**, JDK 11 -> JDK 17 runtime).

## 1. SAIL Expression & Interface Deprecations

| ID | Legacy Pattern (23.4) | Required 25.1 Replacement | Severity |
|---|---|---|---|
| `SAIL-001` | `load(...)` / `with(...)` variable wrappers | `a!localVariables(...)` (use `a!refreshVariable(value: ..., refreshAlways: true)` where `with()` re-evaluated on every interaction) | HIGH |
| `SAIL-002` | Legacy `a!gridField` using `totalCount`, `identifiers`, `a!gridTextColumn` | Modern `a!gridField` using `data`, `a!gridColumn(label, sortField, value: fv!row[...])` | HIGH |
| `SAIL-003` | `a!formLayout` v1 `firstColumnContents` / `secondColumnContents` | `a!formLayout(label, contents: { a!columnsLayout(columns: { a!columnLayout(...), a!columnLayout(...) }) }, buttons: ...)` | HIGH |
| `SAIL-004` | `a!queryEntity(...)` for synced claims tables | Migrate to `a!queryRecordType(recordType: ..., fields: ..., filters: ..., pagingInfo: ...)` | MEDIUM |
| `SAIL-005` | Legacy `a!buttonLayout` with `a!buttonWidgetSubmit` | `a!buttonLayout` with `a!buttonWidget(submit: true, style: "PRIMARY")` | MEDIUM |

## 2. Custom Java Plugin API & JDK 17 Breaking Changes

| ID | Legacy Pattern (23.4 / JDK 11) | Required 25.1 / JDK 17 Replacement | Severity |
|---|---|---|---|
| `JAVA-001` | `ContentService.downloadLegacy(Long docId)` | `ContentService.getDocumentContent(Long docId)` | HIGH |
| `JAVA-002` | `ProcessExecutionService.getProcessVariableLegacy(Long pid, String name)` | `ProcessExecutionService.getProcessVariable(Long pid, String name)` | HIGH |
| `JAVA-003` | `javax.xml.bind.DatatypeConverter` (removed in JDK 17) | `java.util.Base64` (`Base64.getEncoder().encodeToString(...)`) | HIGH |
| `JAVA-004` | `appian-plugin.xml` `<min-appian-version>23.4</min-appian-version>` | Bump to `25.1` and increment `<version>` | MEDIUM |

## 3. Connected Systems & Security

| ID | Legacy Pattern (23.4) | Required 25.1 Replacement | Severity |
|---|---|---|---|
| `SEC-001` | Connected System using `BASIC_AUTH` or `tlsVersion="TLSv1.1"` | Migrate to `OAUTH2_CLIENT_CREDENTIALS` and `tlsVersion="TLSv1.3"` | HIGH |

## 4. Packaging & Import Invariants

- **UUID preservation:** Every object's `<uuid>` in `application_files/` MUST remain identical to `META-INF/appian.xml`. Appian matches objects strictly by UUID on import.
- **Validation gate:** Exported/repackaged ZIPs MUST pass Appian **Inspect** via the Deployment REST API (`/deployment-management/v2/inspections`) before deployment to Dev/UAT.
