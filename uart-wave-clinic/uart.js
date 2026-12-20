'use strict';
function parse(csv) {
  const lines=csv.replace(/^\uFEFF/,'').trimEnd().split(/\r?\n/);
  if(lines.shift()?.replace(/\s/g,'').toLowerCase()!=='time_s,level') throw Error('表头应为 time_s,level（秒与数字电平）');
  const points=[];let previous=-Infinity;
  for(const [i,line] of lines.entries()){
    const [t,v,...more]=line.split(',').map(s=>s.trim());
    const n=Number(t);
    if(!t||!Number.isFinite(n)||n<0||n<=previous||more.length||(v!=='0'&&v!=='1')) throw Error('第 '+(i+2)+' 行无效：时间须递增、电平只接受 0 或 1');
    points.push([n,Number(v)]);previous=n;
  }
  if(points.length<2) throw Error('至少需要两个有效采样点');
  return points;
}
function decode(p,baud){
  if(!Number.isFinite(baud)||baud<=0||!Number.isFinite(1/baud))throw Error('请输入有效波特率');
  const T=1/baud,last=p.at(-1)[0],frames=[];let ready=-Infinity, idx=0;
  const at=t=>{while(idx+1<p.length&&p[idx+1][0]<=t)idx++;return p[idx][1];};
  for(let i=1;i<p.length;i++){
    const [t,v]=p[i];
    if(v!==0||p[i-1][1]!==1||t<ready)continue;
    if(t+.5*T>last){frames.push({t,status:'truncated'});break}
    if(at(t+.5*T)!==0)continue;
    if(t+9.5*T>last){frames.push({t,status:'truncated'});break}
    const bits=Array.from({length:8},(_,j)=>at(t+(1.5+j)*T));
    const stop=at(t+9.5*T);
    frames.push({t,bits,byte:bits.reduce((n,b,j)=>n|(b<<j),0),stop,status:stop?'ok':'framing'});
    ready=t+9.5*T;
  }
  return frames;
}
function demo(baud=9600){
  const steps=[1,1];
  for(const [byte,stop] of [[0x55,1],[0x41,1],[0,0]]) steps.push(0,...Array.from({length:8},(_,i)=>(byte>>i)&1),stop);
  steps.push(1,1);
  const p=steps.flatMap((v,i)=>[[i/baud,v]]);
  return p;
}
if(typeof module!=='undefined') module.exports={parse,decode,demo};
