#!/usr/bin/env node
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

function loadJSZip() {
  try {
    return require("jszip");
  } catch {
    return null;
  }
}

function packWithPython(sourceDir, outputPath) {
  const py = [
    "import os, sys, zipfile",
    "src, dst = sys.argv[1], sys.argv[2]",
    "with zipfile.ZipFile(dst, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:",
    "    for root, dirs, files in os.walk(src):",
    "        dirs[:] = sorted(d for d in dirs if not d.startswith('.'))",
    "        for name in sorted(files):",
    "            if name.startswith('.'):",
    "                continue",
    "            full = os.path.join(root, name)",
    "            rel = os.path.relpath(full, src).replace(os.sep, '/')",
    "            zf.write(full, rel)",
  ].join("\n");
  execFileSync("python3", ["-B", "-c", py, sourceDir, outputPath], { stdio: "inherit" });
}

async function packTheme() {
  const themeDir = path.resolve(__dirname, "../themes/morrowe-magazine");
  const outputPath = path.resolve(
    process.env.MORROWE_THEME_OUTPUT ||
      path.resolve(__dirname, "../dist/MORROWE_VIBRESS_MAGAZINE_v1.1.0.zip"),
  );

  if (!fs.existsSync(themeDir)) {
    throw new Error(`Missing Morrowe Magazine theme directory: ${themeDir}`);
  }

  fs.mkdirSync(path.dirname(outputPath), { recursive: true });

  const JSZip = loadJSZip();
  if (JSZip) {
    const zip = new JSZip();

    function addDir(dir, prefix = "") {
      const entries = fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name));
      for (const entry of entries) {
        if (entry.name.startsWith(".")) continue;
        const fullPath = path.join(dir, entry.name);
        const relPath = prefix ? `${prefix}/${entry.name}` : entry.name;
        if (entry.isDirectory()) {
          addDir(fullPath, relPath);
        } else if (entry.isFile()) {
          zip.file(relPath, fs.readFileSync(fullPath));
        }
      }
    }

    addDir(themeDir);

    const buffer = await zip.generateAsync({
      type: "nodebuffer",
      compression: "DEFLATE",
      compressionOptions: { level: 9 },
    });

    fs.writeFileSync(outputPath, buffer);
  } else {
    packWithPython(themeDir, outputPath);
  }

  const size = fs.statSync(outputPath).size;
  console.log(`Successfully packed Morrowe Magazine theme to ${outputPath} (${size} bytes)`);
}

packTheme().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
