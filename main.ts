// Entry point for the news-image-20261127 submission (Node 22, stdlib only).
//
// draw.py has already rendered the front page into entry.png next to this
// file. This program hands that exact file to the grader as
// /output/entry.png, after checking the PNG is whole and inside the
// competition's limits (at most 1 MiB, at most 1024 by 1024 pixels).
//
// Try it outside the grading container with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function pngSize(bytes) {
  // Width and height live in the IHDR chunk, bytes 16..24 of the file.
  if (bytes.length < 24) return null;
  if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) return null;
  if (bytes.toString("latin1", 12, 16) !== "IHDR") return null;
  return {
    width: bytes.readUInt32BE(16),
    height: bytes.readUInt32BE(20),
  };
}

function checkPicture(bytes) {
  if (bytes.length > MAX_BYTES) {
    return `entry.png is ${bytes.length} bytes, over the ${MAX_BYTES} byte cap`;
  }
  const size = pngSize(bytes);
  if (size === null) return "entry.png is not a PNG with an IHDR chunk";
  if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
    return `entry.png is ${size.width}x${size.height}, over the ${MAX_SIDE}x${MAX_SIDE} cap`;
  }
  if (size.width < 1 || size.height < 1) {
    return `entry.png is ${size.width}x${size.height}, which is not a picture`;
  }
  // The IEND trailer must be present: a truncated PNG is not a whole image.
  const tail = Buffer.from([
    0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
  ]);
  if (!bytes.subarray(bytes.length - tail.length).equals(tail)) {
    return "entry.png is missing its IEND trailer: it looks truncated";
  }
  return null;
}

const root = dirname(fileURLToPath(import.meta.url));
const source = join(root, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

const bytes = readFileSync(source);
const problem = checkPicture(bytes);
if (problem !== null) {
  throw new Error(`entry.png failed its sanity check: ${problem}`);
}

mkdirSync(outDir, { recursive: true });
writeFileSync(target, bytes);

const written = readFileSync(target);
if (!written.equals(bytes)) {
  throw new Error("the copy in /output does not match entry.png byte for byte");
}
// Deterministic by construction: the same entry.png bytes go out on every
// run, so the grader's two runs produce identical output.
console.log(`wrote ${target} (${written.length} bytes)`);
