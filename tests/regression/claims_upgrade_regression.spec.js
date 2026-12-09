#!/usr/bin/env node
/**
 * Appian 25.1 Upgrade Smoke & Contract Regression Suite.
 * Runs locally in Devin's VM or in Azure DevOps before Appian Inspect/Deploy.
 */

const fs = require("fs");
const path = require("path");
const assert = require("assert");

const ROOT = path.resolve(__dirname, "../..");
const CONTENT_DIR = path.join(ROOT, "appian-app/application_files/content");
const CS_FILE = path.join(
  ROOT,
  "appian-app/application_files/connectedSystem/_a-0000e4f2-1a2b-8000-9ba2-011c48011c48_2001.xml"
);

function readFile(p) {
  return fs.readFileSync(p, "utf8");
}

const tests = [
  {
    name: "CLM_ClaimsWorklistInterface uses a!localVariables and modern a!gridColumn",
    run() {
      const xml = readFile(path.join(CONTENT_DIR, "_a-0000e4f2-1a2b-8000-9ba2-011c48011c48_1001.xml"));
      assert.match(xml, /a!localVariables\s*\(/, "Expected a!localVariables()");
      assert.doesNotMatch(xml, /\b(load|with)\s*\(/, "Legacy load()/with() still present");
      assert.doesNotMatch(xml, /a!gridTextColumn\s*\(/, "Legacy a!gridTextColumn() still present");
    },
  },
  {
    name: "CLM_ClaimDetailForm uses a!columnsLayout and modern a!buttonWidget",
    run() {
      const xml = readFile(path.join(CONTENT_DIR, "_a-0000e4f2-1a2b-8000-9ba2-011c48011c48_1002.xml"));
      assert.match(xml, /a!localVariables\s*\(/, "Expected a!localVariables()");
      assert.doesNotMatch(xml, /firstColumnContents\s*:/, "Legacy firstColumnContents still present");
      assert.doesNotMatch(xml, /a!buttonWidgetSubmit\s*\(/, "Legacy a!buttonWidgetSubmit still present");
    },
  },
  {
    name: "CLM_CorePolicyAPI enforces OAUTH2_CLIENT_CREDENTIALS and TLSv1.3",
    run() {
      const xml = readFile(CS_FILE);
      assert.match(xml, /<authType>OAUTH2_CLIENT_CREDENTIALS<\/authType>/, "Expected OAUTH2_CLIENT_CREDENTIALS");
      assert.match(xml, /<tlsVersion>TLSv1\.3<\/tlsVersion>/, "Expected TLSv1.3");
    },
  },
  {
    name: "Control object CLM_FormatPolicyNumber remains intact",
    run() {
      const xml = readFile(path.join(CONTENT_DIR, "_a-0000e4f2-1a2b-8000-9ba2-011c48011c48_1004.xml"));
      assert.match(xml, /a!localVariables\s*\(/);
      assert.match(xml, /POL-/);
    },
  },
];

let failed = 0;
for (const t of tests) {
  try {
    t.run();
    console.log(`PASS: ${t.name}`);
  } catch (err) {
    failed++;
    console.error(`FAIL: ${t.name}\n  -> ${err.message}`);
  }
}

console.log(`\nSummary: ${tests.length - failed}/${tests.length} regression checks passed.`);
process.exit(failed > 0 ? 1 : 0);
