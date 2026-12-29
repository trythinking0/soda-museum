import { build } from "esbuild";
import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, resolve } from "node:path";

const require = createRequire(import.meta.url);
const result = await build({
  entryPoints: ["src/viewer.js"],
  bundle: true,
  format: "iife",
  platform: "browser",
  minify: true,
  target: "es2021",
  write: false,
  legalComments: "inline",
});
const js = result.outputFiles[0].text.replace(/<\/script/gi, "<\\/script");
function embed(file, id) {
  return (
    '<script id="' +
    id +
    '" type="application/octet-stream">' +
    readFileSync("assets/" + file, "base64") +
    "</script>"
  );
}
const license = readFileSync(
  resolve(dirname(require.resolve("three")), "../LICENSE"),
  "utf8",
);
const template = readFileSync("src/ui.html", "utf8");
if (!template.includes("</body>"))
  throw new Error("Missing HTML insertion point");
const markup = template.replace(
  "</body>",
  () =>
    embed("model.bin", "payload") +
    embed("print.png", "print") +
    embed("cola.png", "cola") +
    embed("pepsi.png", "pepsi") +
    "<script>/*" +
    license +
    "*/\n" +
    js +
    "</script></body>",
);
mkdirSync("dist", { recursive: true });
writeFileSync("dist/index.html", markup);
