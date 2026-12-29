import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

test("Comunidad conserva embeds sociales y fallback accesible", async () => {
  const js = await readFile(new URL("../../Pages/comunidad/comunidad.js", import.meta.url), "utf8");
  const html = await readFile(new URL("../../Pages/comunidad/index.html", import.meta.url), "utf8");
  const css = await readFile(new URL("../../Pages/comunidad/comunidad.css", import.meta.url), "utf8");

  assert.match(js, /syndication\.twitter\.com\/srv\/timeline-profile/);
  assert.match(js, /mountSocialEmbed/);
  assert.match(js, /timeoutMs = 9000/);
  assert.match(js, /X no ha permitido cargar las publicaciones integradas/);
  assert.match(js, /Instagram no ha permitido cargar la vista previa/);
  assert.match(html, /Ver las últimas publicaciones en X/);
  assert.match(html, /Ver las últimas publicaciones en Instagram/);
  assert.match(css, /\.feed-loading\.feed-error/);
  assert.match(css, /\.feed-fallback\[hidden\]/);
});
