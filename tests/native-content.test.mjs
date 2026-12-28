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

test("shared article template defines the fixed editorial blocks in order", () => {
  const template = readFileSync(join(root, "templates/article.html"), "utf8");
  const ordered = ["{{CATEGORY}}", "{{TITLE}}", "{{EXCERPT}}", "{{DATE}}", "{{AUTHOR}}", "{{FEATURED_IMAGE}}", "{{CONTENT}}"];
  let position = -1;
  for (const token of ordered) {
    const next = template.indexOf(token);
    assert.ok(next > position, `Editorial token ${token} must appear in the fixed template order`);
    position = next;
  }
  assert.match(template, /\.\.\/\.\.\/styles\.css/);
  assert.match(template, /\.\.\/\.\.\/article\.css/);
  assert.match(template, /class="menu-toggle"/);
  assert.match(template, /id="main-nav"/);
  assert.match(template, /class="newsletter-band"/);
  assert.match(template, /class="site-footer"/);
});

test("article stylesheet keeps desktop and responsive editorial rules", () => {
  const css = readFileSync(join(root, "article.css"), "utf8");
  assert.match(css, /\.article-page\s*\{/);
  assert.match(css, /\.article-body\s*\{/);
  assert.match(css, /@media\s*\(max-width:\s*640px\)/);
});

test("importer merges existing catalogue entries and renders every post with the shared template", () => {
  const importer = readFileSync(join(root, "scripts/import_wordpress.py"), "utf8");
  assert.match(importer, /per_page=100/);
  assert.match(importer, /catalog_by_slug/);
  assert.match(importer, /for item in catalog/);
  assert.match(importer, /render_article\(TEMPLATE\.read_text/);
  assert.match(importer, /srcset=/);
});

test("validator, importer and editorial guidance are present", () => {
  assert.ok(existsSync(join(root, "scripts/import_wordpress.py")));
  assert.ok(existsSync(join(root, "scripts/validate_native_content.py")));
  const guidance = readFileSync(join(root, "content/README.md"), "utf8");
  assert.match(guidance, /plantilla editorial única/i);
  assert.match(guidance, /content\/posts/);
});

test("all published article pages use the same rendered shell and catalogue entries", () => {
  const catalogue = JSON.parse(readFileSync(join(root, "content/posts.json"), "utf8"));
  for (const post of catalogue) {
    const page = readFileSync(join(root, "noticias", post.slug, "index.html"), "utf8");
    assert.match(page, /class="site-header"/);
    assert.match(page, /class="site-footer"/);
    assert.match(page, /class="article-detail-header"/);
    assert.match(page, /class="article-body"/);
    assert.match(page, /class="menu-toggle"/);
    assert.match(page, /class="newsletter-band"/);
  }
});
