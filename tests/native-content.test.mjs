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
test("article template reuses the full responsive home shell", () => {
  const template = readFileSync(join(root, "templates/article.html"), "utf8");
  assert.match(template, /\.\.\/\.\.\/styles\.css/);
  assert.match(template, /\.\.\/\.\.\/article\.css/);
  assert.match(template, /class="menu-toggle"/);
  assert.match(template, /id="main-nav"/);
  assert.match(template, /class="newsletter-band"/);
  assert.match(template, /class="footer-main page-wrap"/);
  assert.match(template, /{{CONTENT}}/);
  assert.match(template, /{{FEATURED_IMAGE}}/);
  assert.match(template, /\.\.\/\.\.\/assets\/logo-oficial\.png/);
});
test("article stylesheet scopes layout to article-page and keeps mobile shell styles", () => {
  const css = readFileSync(join(root, "article.css"), "utf8");
  assert.match(css, /\.article-page\s*\{/);
  assert.match(css, /@media\s*\(max-width:\s*640px\)/);
});
test("validator and importer are present", () => {
  assert.ok(existsSync(join(root, "scripts/import_wordpress.py")));
  assert.ok(existsSync(join(root, "scripts/validate_native_content.py")));
});

test("article image URLs stay relative at page depth for src and srcset", () => {
  const importer = readFileSync(join(root, "scripts/import_wordpress.py"), "utf8");
  assert.match(importer, /srcset=.*\.\.\/\.\.\/assets/);
  assert.match(importer, /page\.replace\('=\"\/assets\/'/);
  assert.match(importer, /\"featured_image\": mapping\.get/);
});
