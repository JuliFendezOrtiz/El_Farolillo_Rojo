import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
const root = new URL("../../", import.meta.url).pathname;

test("home reads the local catalogue and uses local article routes", () => {
  const app = readFileSync(join(root, "Functional folders/frontend/app.js"), "utf8");
  assert.ok(app.includes('sitePath("Functional folders/content/posts.json")'), "Home must resolve the local catalogue through sitePath");
  assert.ok(app.includes('fetch(sitePath("Functional folders/content/posts.json")'), "Home must fetch its local catalogue through the base-path helper");
  assert.match(app, /sitePath\("noticias\//);
  assert.doesNotMatch(app, /wp-json\/wp\/v2/);
});

test("home article cards display only the article title while keeping the article link", () => {
  const app = readFileSync(join(root, "Functional folders/frontend/app.js"), "utf8");
  const card = app.split("function articleCard(post) {")[1]?.split("\n}")[0];
  const featured = app.split("function renderFeatured(post) {")[1]?.split("\n}")[0];
  const latest = app.split("function renderLatestStories() {")[1]?.split("\n}")[0];
  assert.ok(card && featured && latest, "All home article renderers must exist");
  for (const renderer of [card, featured]) {
    assert.match(renderer, /titleOf\(post\)/, "Each article renderer must show its title");
    assert.match(renderer, /articleUrl\(post\)/, "Each article title must link to its article");
    assert.doesNotMatch(renderer, /excerptOf\(post\)|categoryOf\(post\)|dateLabel\(post\.date\)|Leer más|LEER ARTÍCULO/, "Home article renderers must not show additional article text");
  }
});

test("shared article template defines the fixed editorial blocks in order", () => {
  const template = readFileSync(join(root, "Functional folders/templates/article.html"), "utf8");
  // Scope this contract to the visible article header/body. The document <head>
  // intentionally uses TITLE and EXCERPT earlier for SEO metadata.
  const editorialHeader = template.match(/<header class="article-detail-header">([\s\S]*?)<\/header>/)?.[1];
  assert.ok(editorialHeader, "The article detail header must exist");
  const ordered = ["{{CATEGORY}}", "{{TITLE}}", "{{EXCERPT}}", "{{DATE}}", "{{AUTHOR}}"];
  let position = -1;
  for (const token of ordered) {
    const next = editorialHeader.indexOf(token);
    assert.ok(next > position, `Editorial token ${token} must appear in the visible article header order`);
    position = next;
  }

  const articleBody = template.match(/<div class="article-body">([\s\S]*?)<\/div>/)?.[1];
  assert.ok(articleBody, "The article body container must exist");
  assert.ok(template.indexOf("{{FEATURED_IMAGE}}") < template.indexOf('class="article-body"'), "Featured image must precede article body");
  assert.match(articleBody, /{{CONTENT}}/);
  assert.match(template, /\.\.\/\.\.\/styles\.css/);
  assert.match(template, /\.\.\/\.\.\/article\.css/);
  assert.match(template, /class="menu-toggle"/);
  assert.match(template, /id="main-nav"/);
  assert.match(template, /class="newsletter-band"/);
  assert.match(template, /class="site-footer"/);
});

test("article stylesheet keeps desktop and responsive editorial rules", () => {
  const css = readFileSync(join(root, "Functional folders/frontend/article.css"), "utf8");
  assert.match(css, /\.article-page\s*\{/);
  assert.match(css, /\.article-body\s*\{/);
  assert.match(css, /@media\s*\(max-width:\s*640px\)/);
});

test("importer merges existing catalogue entries and renders every post with the shared template", () => {
  const importer = readFileSync(join(root, "Functional folders/scripts/import_wordpress.py"), "utf8");
  assert.match(importer, /per_page=100/);
  assert.match(importer, /catalog_by_slug/);
  assert.match(importer, /for item in catalog/);
  assert.match(importer, /render_article\(TEMPLATE\.read_text/);
  assert.match(importer, /for key in \("srcset", "data-srcset"\)/, "ImageCollector must collect responsive image candidates");
  assert.match(importer, /for item in value\.split\(","\)/, "ImageCollector must process each srcset candidate");
  assert.match(importer, /data-srcset/, "The importer must handle stale lazy-loading srcset attributes");
});

test("validator, importer and editorial guidance are present", () => {
  assert.ok(existsSync(join(root, "Functional folders/scripts/import_wordpress.py")));
  assert.ok(existsSync(join(root, "Functional folders/scripts/validate_native_content.py")));
  const guidance = readFileSync(join(root, "Functional folders/content/README.md"), "utf8");
  assert.match(guidance, /plantilla editorial única/i);
  assert.match(guidance, /content\/posts/);
});

test("all published article pages use the same rendered shell and catalogue entries", () => {
  const catalogue = JSON.parse(readFileSync(join(root, "Functional folders/content/posts.json"), "utf8"));
  for (const post of catalogue) {
    const page = readFileSync(join(root, "Articles", post.slug, "index.html"), "utf8");
    assert.match(page, /class="site-header"/);
    assert.match(page, /class="site-footer"/);
    assert.match(page, /class="article-detail-header"/);
    assert.match(page, /class="article-body"/);
    assert.match(page, /class="menu-toggle"/);
    assert.match(page, /class="newsletter-band"/);
  }
});


test("home excludes the featured story and progressively reveals latest stories in batches of nine", () => {
  const app = readFileSync(join(root, "Functional folders/frontend/app.js"), "utf8");
  assert.match(app, /const NEWS_PAGE_SIZE\s*=\s*9/);
  assert.match(app, /allLatestStories=posts\.slice\(1\)/, "The hero article must be excluded from latest stories");
  assert.match(app, /visibleLatestStories=Math\.min\(NEWS_PAGE_SIZE,allLatestStories\.length\)/, "Only the first ten latest stories should be visible initially");
  assert.match(app, /visibleLatestStories=Math\.min\(visibleLatestStories\+NEWS_PAGE_SIZE,allLatestStories\.length\)/, "Each click must reveal at most ten further stories");
  assert.match(app, /button\.hidden=!hasMore/, "The load-more button must disappear when all stories are visible");
  assert.match(app, /button\.addEventListener\("click",loadMoreStories\)/);
  assert.doesNotMatch(app, /articles-grid"\)\.innerHTML=posts\.map\(articleCard\)/, "The full catalogue must not overwrite the paginated list");
});
