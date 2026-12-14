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

function packWithPython(packageDir, starterDir, canonicalStarterZip, outputPath) {
  const py = [
    "import io, os, sys, zipfile",
    "pkg_dir, starter_dir, starter_zip_path, dst = sys.argv[1:5]",
    "if starter_zip_path:",
    "    with open(starter_zip_path, 'rb') as fh:",
    "        starter_bytes = fh.read()",
    "else:",
    "    buf = io.BytesIO()",
    "    with zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as sz:",
    "        for root, dirs, files in os.walk(starter_dir):",
    "            dirs[:] = sorted(d for d in dirs if not d.startswith('.'))",
    "            for name in sorted(files):",
    "                if name.startswith('.'):",
    "                    continue",
    "                full = os.path.join(root, name)",
    "                rel = os.path.relpath(full, starter_dir).replace(os.sep, '/')",
    "                sz.write(full, rel)",
    "    starter_bytes = buf.getvalue()",
    "skip = {'VIBRESS_THEME_DESIGNER_PACKAGE.zip', 'vibress-theme-starter.zip'}",
    "with zipfile.ZipFile(dst, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:",
    "    for root, dirs, files in os.walk(pkg_dir):",
    "        dirs[:] = sorted(d for d in dirs if not d.startswith('.'))",
    "        for name in sorted(files):",
    "            if name in skip or name.startswith('.'):",
    "                continue",
    "            full = os.path.join(root, name)",
    "            rel = os.path.relpath(full, pkg_dir).replace(os.sep, '/')",
    "            zf.write(full, rel)",
    "    zf.writestr('vibress-theme-starter.zip', starter_bytes)",
  ].join("\n");
  execFileSync("python3", ["-B", "-c", py, packageDir, starterDir, canonicalStarterZip, outputPath], {
    stdio: "inherit",
  });
}

async function packDesignerPackage() {
  const packageDir = path.resolve(__dirname, "../VIBRESS_THEME_DESIGNER_PACKAGE");
  const starterDir = path.join(packageDir, "starter-theme");
  const outputPath = path.resolve(
    process.env.VIBRESS_THEME_DESIGNER_PACKAGE_OUTPUT ||
      path.resolve(__dirname, "../dist/VIBRESS_THEME_DESIGNER_PACKAGE.zip"),
  );

  if (!fs.existsSync(packageDir)) {
    throw new Error(`Missing Theme Designer Package directory: ${packageDir}`);
  }

  const envStarterZip = process.env.VIBRESS_STARTER_THEME_ZIP
    ? path.resolve(process.env.VIBRESS_STARTER_THEME_ZIP)
    : "";
  if (envStarterZip && !fs.existsSync(envStarterZip)) {
    throw new Error(`VIBRESS_STARTER_THEME_ZIP does not exist: ${envStarterZip}`);
  }
  if (!envStarterZip && !fs.existsSync(starterDir)) {
    throw new Error(`Missing starter theme directory: ${starterDir}`);
  }

  fs.mkdirSync(path.dirname(outputPath), { recursive: true });

  const JSZip = loadJSZip();
  if (JSZip) {
    let starterBytes;
    if (envStarterZip) {
      starterBytes = fs.readFileSync(envStarterZip);
    } else {
      const starterZip = new JSZip();
      function addStarterDir(dir, prefix = "") {
        const entries = fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name));
        for (const entry of entries) {
          if (entry.name.startsWith(".")) continue;
          const fullPath = path.join(dir, entry.name);
          const relPath = prefix ? `${prefix}/${entry.name}` : entry.name;
          if (entry.isDirectory()) {
            addStarterDir(fullPath, relPath);
          } else if (entry.isFile()) {
            starterZip.file(relPath, fs.readFileSync(fullPath));
          }
        }
      }
      addStarterDir(starterDir);
      starterBytes = await starterZip.generateAsync({
        type: "nodebuffer",
        compression: "DEFLATE",
        compressionOptions: { level: 9 },
      });
    }

    const zip = new JSZip();
    function addDir(dir, prefix = "") {
      const entries = fs.readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name));
      for (const entry of entries) {
        if (
          entry.name === "VIBRESS_THEME_DESIGNER_PACKAGE.zip" ||
          entry.name === "vibress-theme-starter.zip" ||
          entry.name.startsWith(".")
        ) {
          continue;
        }
        const fullPath = path.join(dir, entry.name);
        const relPath = prefix ? `${prefix}/${entry.name}` : entry.name;
        if (entry.isDirectory()) {
          addDir(fullPath, relPath);
        } else if (entry.isFile()) {
          zip.file(relPath, fs.readFileSync(fullPath));
        }
      }
    }

    addDir(packageDir);
    zip.file("vibress-theme-starter.zip", starterBytes);

    const buffer = await zip.generateAsync({
      type: "nodebuffer",
      compression: "DEFLATE",
      compressionOptions: { level: 9 },
    });

    fs.writeFileSync(outputPath, buffer);
  } else {
    packWithPython(packageDir, starterDir, envStarterZip, outputPath);
  }

  const size = fs.statSync(outputPath).size;
  console.log(`Successfully packed Theme Designer Package to ${outputPath} (${size} bytes)`);
}

packDesignerPackage().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
