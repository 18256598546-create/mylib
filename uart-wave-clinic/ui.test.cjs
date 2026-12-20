const {test}=require('node:test');
const a=require('node:assert/strict'),vm=require('node:vm'), fs=require('node:fs');
class E{
  constructor(){this.items=[];this.value='';this.textContent='';this.attrs={}}
  append(e){this.items.push(e)}
  replaceChildren(){this.items=[]}
  setAttribute(k,v){this.attrs[k]=v}
  insertCell(){const v=new E;this.append(v);return v}
  click(){this.onclick?.()}
}
const ids=Object.fromEntries('wave focus baud csv err rows out run sample file'.split(' ').map(v=>[v,new E]));
const html=fs.readFileSync('index.html','utf8'),script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
vm.runInNewContext(script,{document:{getElementById:i=>ids[i],createElement:()=>new E,createElementNS:()=>new E}});
test('bundled UI starts with 3 rows and 10 graph sample markers',()=>{
 a.equal(ids.out.textContent,'3 帧 · 2 正常 · 1 异常');
 a.equal(ids.rows.items[1].items[1].textContent,'0x41');
 a.equal(ids.wave.items.filter(x=>x.attrs.r===4.7).length,10);
});
test('clicking first or third row switches frame',()=>{
 ids.rows.items[2].items[0].items[0].click();a.match(ids.focus.textContent,/第 3 帧/);
 ids.rows.items[0].items[0].items[0].click();a.match(ids.focus.textContent,/第 1 帧/);
});
test('bad pasted CSV clears the previous result',()=>{
 ids.csv.value='bad';ids.run.click();a.match(ids.err.textContent,/time_s,level/);a.equal(ids.rows.items.length,0);
});
test('app is self-contained with no external scripts or stylesheets',()=>{
 a.doesNotMatch(html,/<script\s+src\s*=|<link\b|\bfetch\s*\(/i);
});
