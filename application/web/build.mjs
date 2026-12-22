import { build, stop } from "esbuild-wasm";
import { readFile, writeFile } from "node:fs/promises";

try {
  await build({
    entryPoints: ["src/main.tsx"],
    bundle: true,
    minify: true,
    format: "esm",
    target: "es2022",
    jsx: "automatic",
    outfile: "dist/assets/main.js",
  });
  const template = await readFile("index.html", "utf-8");
  await writeFile("dist/index.html", template
    .replace('<script type="module" src="/src/main.tsx"></script>',
      '<script type="module" src="/assets/main.js"></script>')
    .replace("</head>", '<link rel="stylesheet" href="/assets/main.css" />\n  </head>'));
} finally {
  stop();
}
