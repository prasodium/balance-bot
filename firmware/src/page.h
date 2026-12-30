// The page your phone shows.
#pragma once
static const char PAGE[] PROGMEM = R"HTML(<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no"><title>Balance bot</title><style>
body{font:16px system-ui,sans-serif;margin:0;padding:16px;background:#f5f4f0;color:#1d2733;max-width:480px;margin:auto}h1{font-size:20px;margin:0 0 12px}
button{font:inherit;padding:12px 14px;border:0;border-radius:10px;background:#dfe5e6;color:#1d2733;margin:4px 4px 4px 0}button.go{background:#1f7a8c;color:#fff}button.stop{background:#b3261e;color:#fff}
#pad{height:240px;border-radius:16px;background:#e3e9ea;position:relative;touch-action:none;margin:12px 0}#dot{width:64px;height:64px;border-radius:50%;background:#1f7a8c;position:absolute;left:calc(50% - 32px);top:88px}
#s{font-variant-numeric:tabular-nums;line-height:1.6}label{display:flex;gap:8px;align-items:center;margin:6px 0}label span{width:70px}input{flex:1}output{width:52px;text-align:right}summary{padding:10px 0}pre{background:#e8ebe9;padding:10px;border-radius:8px;overflow:auto}
</style></head><body><h1>Balance bot</h1><div id="s">Connecting...</div>
<button class="go" onclick="g('arm?on=1')">Start</button><button class="stop" onclick="g('arm?on=0')">Stop</button><div>Balance: <button onclick="mode(0)">PID</button><button onclick="mode(1)">CNN</button> On casters: <button onclick="mode(2)">Car</button></div><div id="n" role="status"></div>
<div id="pad"><div id="dot"></div></div>
<details><summary>Gains</summary><div id="k"></div><p>These last until you switch off. To keep them, copy this into gains.h:</p><pre id="h"></pre></details>
<details><summary>Set up</summary><p>Stopped, hold the robot where it just balances, then:</p><button onclick="g('cal')">Set balance point</button><p>Stopped and held in the air. Each wheel should roll forward, and its distance should go up:</p><button onclick="g('test?side=0')">Left wheel</button><button onclick="g('test?side=1')">Right wheel</button><p><a href="log.csv" download>Download the last 12 seconds</a> for replay.py</p></details>
<script>
const $=i=>document.getElementById(i),g=u=>fetch(u,{method:'POST'}).catch(()=>{});let d=0,t=0,on=0,made=0;const N=['kp','ki','kd','k_pos','k_speed'],M=[20,1,1.5,8,20];
const pad=$('pad'),dot=$('dot');function mv(e){const r=pad.getBoundingClientRect(),x=Math.max(-1,Math.min(1,(e.clientX-r.left)/r.width*2-1)),y=Math.max(-1,Math.min(1,(e.clientY-r.top)/r.height*2-1));t=-x;d=-y*.12;dot.style.left=(x+1)/2*(r.width-64)+'px';dot.style.top=(y+1)/2*(r.height-64)+'px'}
function up(){on=d=t=0;dot.style.left='calc(50% - 32px)';dot.style.top='88px'}
pad.onpointerdown=e=>{on=1;pad.setPointerCapture(e.pointerId);mv(e)};pad.onpointermove=e=>on&&mv(e);pad.onpointerup=pad.onpointercancel=up;
async function mode(m){const r=await g('mode?m='+m);$('n').textContent=!r?'No connection':r.ok?(m==2?'Car: fit both casters first. It does not balance.':'Balancing: take the casters off first.'):'Press Stop first, then change this.'}
function show(){$('h').textContent=N.map(n=>'#define GAIN_'+n.toUpperCase()+' '+(+$(n).value).toFixed(3)+'f').join('\n')}
async function tick(){try{const s=await(await fetch('state?d='+d.toFixed(3)+'&t='+t.toFixed(2),{method:'POST'})).json();
$('s').innerHTML='<b>'+s.say+'</b> ('+s.mode+')<br>Tilt '+s.tilt.toFixed(1)+'&deg; &nbsp; Speed '+s.speed.toFixed(2)+' m/s<br>Left '+s.left.toFixed(1)+' cm &nbsp; Right '+s.right.toFixed(1)+' cm<br>Battery '+s.volts.toFixed(2)+' V &nbsp; Ahead '+(s.cm<0?'-':s.cm+' cm');
if(!made){made=1;N.forEach((n,i)=>{const l=document.createElement('label');l.innerHTML='<span>'+n+'</span><input type="range" id="'+n+'" min="0" max="'+M[i]+'" step="'+M[i]/400+'" value="'+s.k[i]+'"><output>'+s.k[i].toFixed(2)+'</output>';l.oninput=()=>{l.lastChild.value=(+$(n).value).toFixed(2);show()};l.onchange=()=>g('gains?'+N.map(q=>q+'='+$(q).value).join('&'));$('k').append(l)});show()}
}catch(e){$('s').textContent='No connection'}setTimeout(tick,100)}tick();
</script></body></html>)HTML";
