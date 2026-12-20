import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync, rmSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { dedupe } from './main.mjs';

const cases = [
 ['keeps header and first-seen order','a,b\n2,bb\n1,aa\n2,bb\n3,c','a,b\n2,bb\n1,aa\n3,c\n'],
 ['no trimming or field normalization','h\n x\nx\nx \nx\n','h\n x\nx\nx \n'],
 ['normalizes CRLF and handles no terminal newline','a,b\r\n1,2\r\n1,2\n2,3','a,b\n1,2\n2,3\n'],
 ['ignores only one trailing physical empty row','h\na\n\n\n','h\na\n\n'],
 ['ignores a single extra trailing empty row','h\na\n\n','h\na\n'],
 ['keeps one empty row inside the data','h\n\n\na\n','h\n\na\n'],
 ['header is not part of data deduplication','h\nh\nx\nh\n','h\nh\nx\n'],
 ['empty input','',''],
 ['header only','h','h\n'],
 ['BOM and unicode kept; no unicode normalization','\ufeff名称\n电压\n電壓\n电压\né\ne\u0301','\ufeff名称\n电压\n電壓\né\ne\u0301\n'],
 ['quoted fields treated as literal text','h1,h2\n"a,b",2\n"a,b",2\n"a,b","2"','h1,h2\n"a,b",2\n"a,b","2"\n']
];
for (const [name,input,expected] of cases) test(name,()=>assert.equal(dedupe(input),expected));

test('deterministic large mixed workload', () => {
  const n=200000, unique=20003;
  const data=Array.from({length:n},(_,i)=>`${i%unique},value-${i%unique}`);
  assert.equal(dedupe('id,value\n'+data.join('\n')+'\n'), 'id,value\n'+data.slice(0,unique).join('\n')+'\n');
});
const main=fileURLToPath(new URL('./main.mjs',import.meta.url));
test('stdin mode',()=>{
  assert.equal(execFileSync(process.execPath,[main,'--stdin'],{input:'h\nx\nx',encoding:'utf8'}),'h\nx\n');
});
test('explicit file-to-file mode',()=>{
  const root=mkdtempSync(join(tmpdir(),'dedupe-files-'));
  try {
    const src=join(root,'demo.in'),dst=join(root,'out','demo.out');
    writeFileSync(src,'h\nx\nx');
    execFileSync(process.execPath,[main,src,dst]);
    assert.equal(readFileSync(dst,'utf8'),'h\nx\n');
  } finally {rmSync(root,{recursive:true,force:true});}
});
test('processes multiple contest-style fixture files into corresponding outputs',()=>{
  const root=mkdtempSync(join(tmpdir(),'dedupe-batch-'));
  try {
    const src=join(root,'input'),dst=join(root,'output');mkdirSync(src);
    writeFileSync(join(src,'a.in'),'h\nz\nz'); writeFileSync(join(src,'b.in'),'x\nb\nc\nb\n\n');
    writeFileSync(join(src,'notes.txt'),'ignore');
    execFileSync(process.execPath,[main,'--batch',src,dst]);
    assert.equal(readFileSync(join(dst,'a.out'),'utf8'),'h\nz\n');
    assert.equal(readFileSync(join(dst,'b.out'),'utf8'),'x\nb\nc\n');
  } finally {rmSync(root,{recursive:true,force:true});}
});
