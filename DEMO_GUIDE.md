# Appian 23.4 -> 25.1 Upgrade Demo Guide

**Target duration:** 20–25 minutes  
**Audience:** Appian platform leads, enterprise architects, ADO/DevOps stakeholders  
**Core message:** Devin accelerates Appian upgrades across both **custom Java plugins** (compiled & unit-tested) and **low-code SAIL/XML exports** (UUID-safe PRs + readable SAIL diffs), while keeping Appian credentials inside your existing ADO pipeline.

---

## Pre-Demo Verification (30 seconds)

Run these commands to confirm the baseline "before upgrade" state:

```bash
# 1. Shows 11 baseline 25.1 deprecation findings (7 HIGH, 4 MEDIUM)
python3 scripts/audit_appian_upgrade.py

# 2. Shows Java plugin passes on 23.4 but FAILS under --strict-25.1 (-Werror)
bash plugins/claims-payout-plugin/build.sh
bash plugins/claims-payout-plugin/build.sh --strict-25.1   # expected: FAIL

# 3. Shows regression checks fail before remediation (1/4 passing)
node tests/regression/claims_upgrade_regression.spec.js    # expected: FAIL
```

---

## Live 3-Act Demo Script

### Act 1 — Upgrade Impact Audit & Plan (5 min)
**Show:** `docs/appian-25.1-release-notes.md` and `appian-app/` structure.  
**Prompt to Devin:**
> Read `docs/appian-25.1-release-notes.md` and run `python3 scripts/audit_appian_upgrade.py`. Summarize the upgrade blast radius across SAIL objects, Connected Systems, and custom Java plugins, grouped by risk, and propose a two-track remediation plan.

**Talking point:** Replaces weeks of manual spreadsheet discovery across dozens of Appian apps. Note that `CLM_FormatPolicyNumber` is already compliant and correctly untouched.

---

### Act 2 — Playbook-Driven Remediation (10 min)
**Show:** `playbooks/appian-upgrade-playbook.md`.  
**Prompt to Devin:**
> Follow `playbooks/appian-upgrade-playbook.md` to upgrade this repository from Appian 23.4 to 25.1. Fix both the custom Java Smart Service plugin (`plugins/claims-payout-plugin`) and the exported Appian XML objects (`appian-app/`). Verify all strict checks pass and prepare a PR description with readable SAIL diffs and a Dev Inspect checklist.

**Talking points while Devin works:**
- **Java plugin track:** Compiles in Devin's VM under JDK 17 with `-Xlint:deprecation -Werror` and runs unit tests — zero hand-waving.
- **SAIL/XML track:** Replaces `load()`/`with()` with `a!localVariables()` (preserving `refreshAlways: true` semantics), upgrades legacy `a!gridField` and `a!formLayout`, updates `CLM_CorePolicyAPI` to OAuth2 + TLS 1.3, and preserves every object `<uuid>`.

---

### Act 3 — Packaging, Regression Gate & ADO Deployment REST API (5 min)
**Show:**
1. `python3 scripts/validate_and_package.py --strict` → verifies 100% UUID parity and builds `dist/claims-case-management-25.1.zip`.
2. `node tests/regression/claims_upgrade_regression.spec.js` → 4/4 green.
3. `pipelines/azure-pipelines-appian-deploy.yml` → highlight how ADO calls Appian's **Deployment REST API** (`Inspect` → `Deploy`) using ADO Variable Group secrets so **Devin never touches an Appian credential**.

---

## Handling Common Architect Questions

- **"Appian doesn't run from Git—how does hand-edited XML work?"**  
  Be upfront: Appian exports/imports ZIPs of UUID-keyed XML, and **Appian Inspect in Dev** is the authoritative check. Devin automates the heavy lifting (audit, refactor, UUID verification, readable SAIL diffs, regression checklist) and hands a clean package to Inspect/Import.
- **"Can Devin connect directly to Appian later?"**  
  Yes — Phase 2 adds a read-only/Dev **Appian MCP** + Appian Skills for tighter feedback loops (proven at a large European insurer that delivered an Appian rebuild quoted at €250K / 7 months in 1 month).
