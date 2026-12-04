// news-image-20261204 entry (Node 22, standard library only).
//
// The image this entry is judged on lives in the repository as entry.png
// (a 1024x1024 front page drawn by draw.py from the verified news brief).
// This program's only job is to place an exact copy of it at
// $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), then warn on
// stderr if the picture breaks any of the bounty gate's limits, so a bad
// image is caught locally instead of being refused by the gate.
//
// Run it the way the grader does:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const SOURCE_NAME = "entry.png";
const MAX_BYTES = 1024 * 1024; // 1 MiB
const MAX_SIDE = 1024; // pixels

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, SOURCE_NAME);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const destPath = join(outDir, SOURCE_NAME);

const bytes = readFileSync(sourcePath);
mkdirSync(outDir, { recursive: true });
writeFileSync(destPath, bytes);

// --- Read-back verification: the copied file must match byte for byte --
// A partial or truncated write would hand the grader a corrupt image, so
// read the destination back and compare it against the source buffer
// before doing anything else. A mismatch is fatal: report both files
// and stop instead of letting a bad copy through.
const copied = readFileSync(destPath);
if (!copied.equals(bytes)) {
  console.error(
    `main.ts: copy mismatch — ${destPath} differs from ${sourcePath}; ` +
      `refusing to continue.`,
  );
  process.exit(1);
}


// --- Gate self-check: same limits the bounty gate enforces -------------
// Read the picture's type and pixel size straight from its first bytes:
// a PNG carries width/height in its IHDR chunk, a JPEG in its first
// frame (SOF) segment. Anything else is not a picture the gate accepts.

type Size = { width: number; height: number };

function readU16(buf: Buffer, at: number): number {
  return (buf[at]! << 8) | buf[at + 1]!;
}

function readU32(buf: Buffer, at: number): number {
  return (
    ((buf[at]! << 24) |
      (buf[at + 1]! << 16) |
      (buf[at + 2]! << 8) |
      buf[at + 3]!) >>>
    0
  );
}

function pictureSize(buf: Buffer): Size | null {
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng =
    buf.length >= 24 &&
    pngMagic.every((v, i) => buf[i] === v) &&
    buf.toString("latin1", 12, 16) === "IHDR";
  if (isPng) return { width: readU32(buf, 16), height: readU32(buf, 20) };

  if (buf.length < 3 || buf[0] !== 0xff || buf[1] !== 0xd8 || buf[2] !== 0xff) {
    return null; // neither a PNG nor a JPEG
  }
  // Walk the JPEG segments until the first frame header (SOF0..SOF15,
  // skipping DHT, JPG and DAC markers, which carry no frame size).
  let pos = 2;
  while (pos + 9 <= buf.length && buf[pos] === 0xff) {
    const marker = buf[pos + 1]!;
    const segmentLen = readU16(buf, pos + 2);
    const isFrame =
      marker >= 0xc0 &&
      marker <= 0xcf &&
      marker !== 0xc4 &&
      marker !== 0xc8 &&
      marker !== 0xcc;
    if (isFrame) {
      return { width: readU16(buf, pos + 7), height: readU16(buf, pos + 5) };
    }
    pos += 2 + segmentLen;
  }
  return null;
}

const problems: string[] = [];
const sizeOnDisk = statSync(sourcePath).size;
const dims = pictureSize(bytes);

if (sizeOnDisk > MAX_BYTES) {
  problems.push(
    `${SOURCE_NAME} is ${sizeOnDisk.toLocaleString("en-US")} bytes, ` +
      `over the ${MAX_BYTES.toLocaleString("en-US")}-byte cap`,
  );
}
if (dims === null) {
  problems.push(
    `${SOURCE_NAME} is not a PNG or JPEG (checked by its first bytes)`,
  );
} else if (dims.width > MAX_SIDE || dims.height > MAX_SIDE) {
  problems.push(
    `${SOURCE_NAME} is ${dims.width}x${dims.height} pixels, ` +
      `over the ${MAX_SIDE}x${MAX_SIDE} cap`,
  );
}

if (problems.length > 0) {
  console.error(
    `main.ts: copied ${SOURCE_NAME} (${sizeOnDisk.toLocaleString("en-US")} bytes` +
      `${dims ? `, ${dims.width}x${dims.height} pixels` : ""}), ` +
      `but the gate refuses it:`,
  );
  for (const problem of problems) console.error(`  - ${problem}`);
} else {
  const dimsText = dims ? `, ${dims.width}x${dims.height} pixels` : "";
  console.error(
    `main.ts: copied ${SOURCE_NAME} ` +
      `(${sizeOnDisk.toLocaleString("en-US")} bytes${dimsText}) ` +
      `to ${destPath} — within the gate limits.`,
  );
}
