import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";

const root = new URL("../../", import.meta.url).pathname;
const catalogue = JSON.parse(readFileSync(join(root, "Pages/tienda/productos.json"), "utf8"));
const page = readFileSync(join(root, "Pages/tienda/index.html"), "utf8");
const script = readFileSync(join(root, "Pages/tienda/tienda.js"), "utf8");
const css = readFileSync(join(root, "Pages/tienda/tienda.css"), "utf8");

test("store page includes required persistent code notice", () => {
  assert.ok(page.includes("Para poder aprovecharte de nuestros descuentos, tienes que añadir el código"));
  assert.ok(page.includes("ELFAROLILLOROJO"));
  assert.match(page, /store-code-notice/);
});

test("store catalogue includes the three supplied Siroko products and exact campaign prices", () => {
  assert.equal(catalogue.products.length, 3);
  const jersey = catalogue.products.find(p => p.id === "siroko-m2-gravel");
  const tights = catalogue.products.find(p => p.id === "siroko-core-speed");
  const jacket = catalogue.products.find(p => p.id === "siroko-j1-khangai");
  assert.ok(jersey && tights && jacket);
  assert.deepEqual([jersey.original_price, jersey.discounted_price, jersey.discount_percent], [59.95, 44.99, 25]);
  assert.deepEqual([tights.original_price, tights.discounted_price, tights.discount_percent], [49.95, 26.96, 46]);
  assert.deepEqual([jacket.original_price, jacket.discounted_price, jacket.discount_percent], [69.95, 50.36, 28]);
  assert.equal(jacket.image, "https://cdn.siroko.com/products/6945171b7edd1/1200x/crop_center.webp?v=1766135580");
  assert.ok(jacket.url.includes("type=elfarolillorojo"));
  assert.ok(jersey.url.includes("type=elfarolillorojo"));
  assert.ok(tights.url.includes("type=elfarolillorojo"));
});

test("store supports all requested filter categories and discount bands", () => {
  for (const category of ["Maillot","Culotte","Chaqueta","Cortavientos","Zapatillas","Gafas","Accesorios"]) {
    assert.ok(page.includes("<option>" + category + "</option>"), category);
  }
  for (const band of ["0-25","25-50","50-75"]) assert.ok(page.includes('value="' + band + '"'));
  assert.match(page, /id="price-min"/);
  assert.match(page, /id="price-max"/);
  assert.match(script, /function activeFilters/);
  assert.match(script, /price_with_code>=min/);
  assert.match(script, /price_with_code<=max/);
});

test("product card template includes original price, final price, discount, referral and code requirement", () => {
  for (const token of ["product-original","product-final","product-discount","product-buy","product-code-note"]) {
    assert.ok(script.includes(token), token);
  }
  assert.match(script, /target="_blank"/);
  assert.match(script, /rel="noopener noreferrer sponsored"/);
});

test("catalogue loader is resolved relative to its own script for GitHub Pages", () => {
  assert.match(script, /new URL\("productos\.json",document\.currentScript\.src\)/);
  assert.match(page, /tienda\.js\?v=/);
});

test("store layout is responsive and has empty-state handling", () => {
  assert.match(css, /@media\(max-width:640px\)/);
  assert.match(script, /No hay productos con estos filtros/);
  assert.match(script, /function clearFilters/);
});
