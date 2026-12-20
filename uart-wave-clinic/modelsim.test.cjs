const {test}=require('node:test'),assert=require('node:assert/strict'),{readFileSync}=require('node:fs');
const {parse,decode}=require('./uart.js');
const csv=readFileSync(require('node:path').join(__dirname,'uart_50mhz_9600.csv'),'utf8');
test('actual ModelSim 50 MHz capture recovers both known bytes and isolates bad stop',()=>{
  const frames=decode(parse(csv),9600);
  assert.deepEqual(frames.map(f=>[f.byte,f.stop,f.status]),[[0x55,1,'ok'],[0x41,1,'ok'],[0x00,0,'framing']]);
  assert.ok(Math.abs((frames[1].t-frames[0].t)-.00114578)<1e-10);
});
test('wrong baud does not yield the trusted sequence from the capture',()=>{
  assert.notDeepEqual(decode(parse(csv),19200).map(f=>[f.byte,f.status]),[[0x55,'ok'],[0x41,'ok'],[0x00,'framing']]);
});
