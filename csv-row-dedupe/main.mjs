import { existsSync, mkdirSync, readdirSync, readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

export function dedupe(input) {
  if (!input) return '';
  const rows = input.split(/\r?\n/);
  // Drop the split sentinel, then at most one actual final empty data row.
  if (rows.at(-1) === '' && input.endsWith('\n')) rows.pop();
  if (rows.length > 1 && rows.at(-1) === '') rows.pop();

  const seen = new Set();
  let end = 1;
  for (let i = 1; i < rows.length; i++) {
    const row = rows[i];
    if (!seen.has(row)) {
      seen.add(row);
      rows[end++] = row;
    }
  }
  rows.length = end;
  rows.push('');
  return rows.join('\n');
}

function convert(from, to) {
  const sameFile = resolve(from) === resolve(to) ||
    (existsSync(to) && realpathSync(from) === realpathSync(to));
  if (sameFile) throw new Error('Input and output must be different files.');
  const result = dedupe(readFileSync(from, 'utf8'));
  mkdirSync(dirname(to), { recursive: true });
  writeFileSync(to, result);
}

function batch(inDir, outDir) {
  for (const entry of readdirSync(inDir, { withFileTypes: true })) {
    if (entry.isFile() && entry.name.endsWith('.in')) {
      convert(join(inDir, entry.name), join(outDir, entry.name.slice(0, -3) + '.out'));
    }
  }
}

function main(args) {
  if (args[0] === '--stdin' && args.length === 1) {
    process.stdout.write(dedupe(readFileSync(0, 'utf8')));
  } else if (args[0] === '--batch' && (args.length === 1 || args.length === 3)) {
    batch(args[1] ?? '/input', args[2] ?? '/output');
  } else if (args.length === 2 && !args[0].startsWith('--')) {
    convert(args[0], args[1]);
  } else if (args.length === 1 && !args[0].startsWith('--') && /^[\w.-]+$/.test(args[0])) {
    convert(join('/input', args[0] + '.in'), join('/output', args[0] + '.out'));
  } else if (!args.length && existsSync('/input')) {
    batch('/input', '/output');
  } else if (!args.length) {
    process.stdout.write(dedupe(readFileSync(0, 'utf8')));
  } else {
    throw new Error('Usage: node main.mjs [input output | id | --stdin | --batch [inputDir outputDir]]');
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  try { main(process.argv.slice(2)); }
  catch (error) { console.error(error.message); process.exitCode = 1; }
}
