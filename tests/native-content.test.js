const assert = require("node:assert/strict");
const test = require("node:test");
const fs = require("node:fs");
const path = require("node:path");

test("Madrid import schedule covers the requested local hours", () => {
  const workflow = fs.readFileSync(path.join(__dirname, "../.github/workflows/sync-wordpress.yml"), "utf8");
  for (const hour of ["09", "12", "14", "18"]) assert.match(workflow, new RegExp("\\b" + hour + "\\b"));
  assert.match(workflow, /TZ=Europe\/Madrid/);
});

test("importer fetches exactly the latest three WordPress posts", () => {
  const importer = fs.readFileSync(path.join(__dirname, "../scripts/import_wordpress.py"), "utf8");
  assert.match(importer, /posts\?per_page=3&orderby=date&order=desc/);
  assert.match(importer, /MAX_IMAGE_BYTES/);
  assert.match(importer, /ALLOWED_HOSTS/);
  assert.match(importer, /tmp\.replace\(target\)/);
});

test("frontend contains no direct WordPress posts API request", () => {
  const app = fs.readFileSync(path.join(__dirname, "../app.js"), "utf8");
  assert.doesNotMatch(app, /wp-json\/wp\/v2\/posts/);
});
