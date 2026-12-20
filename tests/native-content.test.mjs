import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
const root = new URL("../", import.meta.url).pathname;
test("home reads the local catalogue and uses local article routes", () => {
  const app = readFileSync(join(root, "app.js"), "utf8");
  assert.match(app, /fetch\(sitePath\("content\/posts\.json"/);
  assert.match(app, /sitePath\("noticias\//);
  assert.doesNotMatch(app, /wp-json\/wp\/v2/);
});
test("article template contains local styles and native content placeholders", () => {
  const template = readFileSync(join(root, "templates/article.html"), "utf8");
  assert.match(template, /\.\.\/\.\.\/article\.css/);
  assert.match(template, /{{CONTENT}}/);
  assert.match(template, /{{FEATURED_IMAGE}}/);
  assert.match(template, /\.\.\/\.\.\/assets\/logo-oficial.png/);
});
test("validator and importer are present", () => {
  assert.ok(existsSync(join(root, "scripts/import_wordpress.py")));
  assert.ok(existsSync(join(root, "scripts/validate_native_content.py")));
});
