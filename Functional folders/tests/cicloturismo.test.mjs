import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";

const root = new URL("../../", import.meta.url).pathname;
const catalogue = JSON.parse(readFileSync(join(root, "Functional folders/data/cicloturismo-espana.json"), "utf8"));
const source = readFileSync(join(root, "Functional folders/data/cicloturismo-espana.md"), "utf8");
const renderer = readFileSync(join(root, "Pages/cicloturismo/cicloturismo.js"), "utf8");

test("cicloturismo source is a typed event catalogue", () => {
  assert.equal(catalogue.schema_version, 2);
  assert.ok(Array.isArray(catalogue.events));
  assert.ok(catalogue.events.length >= 70);
  assert.ok(catalogue.events.every(event =>
    event.id && event.name && event.date && event.locality &&
    event.community && event.type && Array.isArray(event.routes) &&
    ["Confirmada", "Pendiente"].includes(event.dateStatus)
  ));
});

test("event catalogue has stable unique IDs and names", () => {
  const ids = catalogue.events.map(event => event.id);
  const names = catalogue.events.map(event => event.name.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]/g, ""));
  assert.equal(new Set(ids).size, ids.length);
  assert.equal(new Set(names).size, names.length);
});

test("confirmed dates have month metadata and pending dates are not month-filtered", () => {
  for (const event of catalogue.events) {
    if (event.dateStatus === "Confirmada") {
      assert.ok(Number.isInteger(event.month) && event.month >= 1 && event.month <= 12, event.name);
    } else {
      assert.equal(event.month, null, event.name);
    }
  }
});

test("every source event contains an explicit route row and safe link fields", () => {
  for (const event of catalogue.events) {
    assert.ok(event.routes.length, event.name);
    for (const route of event.routes) {
      assert.ok(route.name, event.name);
      assert.ok(route.distance_km === null || Number.isFinite(route.distance_km), event.name);
      assert.ok(route.elevation_m === null || Number.isFinite(route.elevation_m), event.name);
    }
    for (const key of ["registration", "profile", "web"]) {
      assert.ok(typeof event[key] === "string", event.name + " " + key);
    }
  }
});

test("Markdown inventory is synchronized with every catalogue event", () => {
  const rows = source.split(/\r?\n/).filter(line => line.startsWith("|")).slice(2);
  assert.equal(rows.length, catalogue.events.length);
  for (const event of catalogue.events) assert.ok(source.includes("| " + event.name + " |"), event.name);
});

test("renderer consumes the typed collection and rejects duplicate events", () => {
  assert.match(renderer, /Array\.isArray\(payload\.events\)/);
  assert.match(renderer, /function normalizeEvent/);
  assert.match(renderer, /duplicate|duplicad/i);
  assert.match(renderer, /event\.routes\.map|e\.routes\.map/);
  assert.doesNotMatch(renderer, /parseMarkdown\(payload\.markdown\)/);
});

test("renderer uses field names that exist in the event catalogue", () => {
  assert.match(renderer, /raw\.routes/);
  assert.match(renderer, /r\.distance_km/);
  assert.match(renderer, /r\.elevation_m/);
  assert.match(renderer, /raw\.dateStatus/);
});
