# Playbook: Appian Application & Plugin Upgrade

## Overview
Upgrade an exported Appian application package (SAIL interfaces, expression rules, connected systems) and its companion custom Java Smart Service plugins to a target Appian release, preserving all Appian object UUIDs and validating compatibility before PR submission.

## What's Needed From User
- Git repository containing the exported Appian XML package (`appian-app/`) and any custom Java plugins (`plugins/`)
- Target Appian release deprecation guide (e.g., `docs/appian-25.1-release-notes.md`)
- Branch naming or PR template conventions (optional)

## Procedure
1. Read the target Appian release deprecation guide (`docs/appian-*-release-notes.md`).
2. Run `python3 scripts/audit_appian_upgrade.py` to generate a baseline impact report across all SAIL XML objects, Connected Systems, and Java plugins.
3. Upgrade custom Java Smart Service plugins in `plugins/`:
   - Replace deprecated Appian Suite API calls with their target-version equivalents.
   - Bump `<application-version min="..."/>` and `<version>` in `appian-plugin.xml`.
   - Verify with `bash plugins/claims-payout-plugin/build.sh --strict-25.1` so compilation passes with `-Xlint:deprecation -Werror` and all unit tests pass.
4. Upgrade Appian XML objects in `appian-app/application_files/`:
   - Refactor deprecated SAIL expressions (`load()`/`with()` -> `a!localVariables()`, legacy `a!gridField` -> modern `a!gridColumn` + `fv!row`, legacy `a!formLayout` -> `a!columnsLayout`, `a!buttonWidgetSubmit` -> `a!buttonWidget(submit: true)`, `a!queryEntity` -> `a!queryRecordType`).
   - Update Connected Systems to target security standards (`OAUTH2_CLIENT_CREDENTIALS`, `TLSv1.3`).
   - Update `<appianVersion>` in `appian-app/META-INF/appian.xml`.
   - Do NOT alter any existing `<uuid>` values.
5. Validate XML well-formedness, UUID parity, zero remaining HIGH findings, and ZIP packaging:
   - Run `python3 scripts/audit_appian_upgrade.py --fail-on-high`
   - Run `python3 scripts/validate_and_package.py --strict`
   - Run `node tests/regression/claims_upgrade_regression.spec.js`
6. Open a PR containing:
   - A summary table of upgraded objects (by readable name and UUID)
   - Readable before/after SAIL snippets for Appian developers to review or paste in Designer
   - A Dev import & Appian Inspect regression checklist

## Specifications
- Zero HIGH-severity deprecation findings in `scripts/audit_appian_upgrade.py`
- 100% UUID parity between `META-INF/appian.xml` and `application_files/`
- Java plugin builds cleanly under `--strict-25.1` (`-Xlint:deprecation -Werror`) with all unit tests passing
- Valid importable ZIP generated at `dist/claims-case-management-25.1.zip`
- All regression checks in `tests/regression/claims_upgrade_regression.spec.js` pass

## Advice and Pointers
- Treat control objects that are already compliant (e.g., `CLM_FormatPolicyNumber`) as read-only; keep diffs minimal and focused.
- When migrating `with()` to `a!localVariables()`, use `a!refreshVariable(value: ..., refreshAlways: true)` for variables that must re-evaluate on every user interaction (such as grid queries bound to paging state).

## Forbidden Actions
- Never modify or regenerate any `<uuid>` in `appian-app/` — Appian matches objects strictly by UUID on import.
- Never hardcode or request Appian API keys or passwords; deployment credentials stay in the CI/CD pipeline (e.g., Azure DevOps Variable Groups).
