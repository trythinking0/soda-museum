import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { Script } from "node:vm";
import { Buffer } from "node:buffer";

const html = readFileSync("dist/index.html", "utf8");
function payload(id) {
  const match = html.match(
    new RegExp(
      '<script id="' +
        id +
        '" type="application/octet-stream">([^<]+)</script>',
    ),
  );
  assert.ok(match, "missing " + id);
  return Buffer.from(match[1], "base64");
}
test("offline build embeds the original assets and Three.js license", () => {
  assert.doesNotMatch(html, /<(?:script|link|img)\b[^>]*\b(?:src|href)=/i);
  assert.match(html, /three\.js authors/);
  assert.deepEqual(payload("payload"), readFileSync("assets/model.bin"));
  const png = payload("print");
  assert.deepEqual(png, readFileSync("assets/print.png"));
  assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [8192, 8192]);
});
test("both scripts parse and all camera controls are present", () => {
  const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
  assert.equal(scripts.length, 2);
  for (const [, body] of scripts) new Script(body);
  for (const key of ["front", "top", "base", "back"])
    assert.ok(html.includes('data-angle="' + key + '"'));
  for (const id of [
    "view",
    "spin",
    "theme",
    "density",
    "reset",
    "speed",
    "settings",
  ])
    assert.ok(html.includes('id="' + id + '"'));
});
test("model arrays fit their buffers, reference valid vertices and retain droplet counts", () => {
  const data = gunzipSync(payload("payload"));
  const start = 4 + data.readUInt32LE(0);
  const parts = JSON.parse(data.toString("utf8", 4, start));
  assert.deepEqual(parts.map((p) => p.kind).sort(), [
    "drop",
    "ink",
    "metal",
    "mist",
    "score",
    "text",
  ]);
  for (const p of parts) {
    for (const [key, [off, len]] of Object.entries(p).filter(
      ([k]) => k !== "kind",
    )) {
      assert.ok(
        off >= 0 &&
          len > 0 &&
          off % 4 === 0 &&
          start + off + 4 * len <= data.length,
        key,
      );
      const Type = key === "index" ? Uint32Array : Float32Array;
      const values = new Type(data.buffer, data.byteOffset + start + off, len);
      assert.ok(values.every(Number.isFinite));
      if (key === "index")
        assert.ok(values.every((i) => i < p.position[1] / 3));
    }
    assert.equal(p.normal[1], p.position[1]);
    assert.equal(p.index[1] % 3, 0);
    if (p.kind === "drop" || p.kind === "mist")
      assert.equal(p.matrices[1] / 16, p.kind === "drop" ? 650 : 3500);
  }
});

test("both Blender variants include the 4K wrap and a selector", () => {
  for (const brand of ["cola", "pepsi"]) {
    const png = payload(brand);
    assert.deepEqual(png, readFileSync("assets/" + brand + ".png"));
    assert.deepEqual(
      [png.readUInt32BE(16), png.readUInt32BE(20)],
      [4096, 4096],
    );
    assert.ok(html.includes('data-brand="' + brand + '"'));
  }
});
