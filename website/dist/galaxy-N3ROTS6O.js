import{a as V,b as qt,c as Wt}from"./chunks/chunk-PA37XBAA.js";import{T as Gt,V as Yt,a as ut}from"./chunks/chunk-HUZ4EK53.js";import{b as Ot}from"./chunks/chunk-54MPTCD7.js";Yt();var H=[{id:"tidal",name:"Tidal",col:[.3,.8,1],agents:["Tidal","River","Creek","Stream","Meadow","Brook","Mist"]},{id:"beacon",name:"Beacon",col:[1,.78,.3],agents:["Beacon","Highbeam","Lantern","Lightning","Radar","Prism","Pulsar"]},{id:"mountain",name:"Mountain",col:[.72,.52,1],agents:["Mountain","Canyon","Ridge","Harbor","Delta","Mesa","Vista"]},{id:"gale",name:"Gale",col:[.28,.62,1],agents:["Gale","Zephyr","Squall","Tempest","Vortex","Chinook","Cyclone","Maistral","Sirocco","Bora","Tramontane","Ostro","Poniente","Levante"]}],re=[1,.72,.2],ae=[1,.24,.22],Rt=3.3,tt={sub:(a,s)=>[a[0]-s[0],a[1]-s[1],a[2]-s[2]],cross:(a,s)=>[a[1]*s[2]-a[2]*s[1],a[2]*s[0]-a[0]*s[2],a[0]*s[1]-a[1]*s[0]],norm:a=>{let s=Math.hypot(a[0],a[1],a[2])||1;return[a[0]/s,a[1]/s,a[2]/s]}};function ie(a,s,g,l){let u=1/Math.tan(a/2),x=new Float32Array(16);return x[0]=u/s,x[5]=u,x[10]=(l+g)/(g-l),x[11]=-1,x[14]=2*l*g/(g-l),x}function se(a,s,g){let l=tt.norm(tt.sub(s,a)),u=tt.norm(tt.cross(l,g)),x=tt.cross(u,l),m=new Float32Array(16);return m[0]=u[0],m[4]=u[1],m[8]=u[2],m[1]=x[0],m[5]=x[1],m[9]=x[2],m[2]=-l[0],m[6]=-l[1],m[10]=-l[2],m[12]=-(u[0]*a[0]+u[1]*a[1]+u[2]*a[2]),m[13]=-(x[0]*a[0]+x[1]*a[1]+x[2]*a[2]),m[14]=l[0]*a[0]+l[1]*a[1]+l[2]*a[2],m[15]=1,{m,f:l,s:u,u:x}}function ce(a,s){let g=new Float32Array(16);for(let l=0;l<4;l++)for(let u=0;u<4;u++)g[l*4+u]=a[u]*s[l*4]+a[4+u]*s[l*4+1]+a[8+u]*s[l*4+2]+a[12+u]*s[l*4+3];return g}var wt=1337,A=()=>(wt=wt*1664525+1013904223>>>0,wt/4294967296),Mt=()=>(A()+A()+A()+A()-2)*.8660254,mt=`#version 300 es
precision highp float;
out vec2 vUv;
void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); vUv = p; gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }`,le=`#version 300 es
precision highp float;
in vec2 vUv; out vec4 o;
uniform vec3 uF, uR, uU; uniform float uAsp, uT, uAlert; uniform vec3 uCol[4];
float h31(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
float vn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p){ float v = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ v += a * vn(p); p = p * 2.07 + 11.3; a *= 0.5; } return v; }
void main(){
  vec2 q = (vUv * 2.0 - 1.0) * vec2(uAsp, 1.0) * 0.62;
  vec3 d = normalize(uF + q.x * uR + q.y * uU);
  float t = uT * 0.012;
  vec3 w = vec3(fbm(d * 2.2 + t), fbm(d * 2.2 + 7.7 - t), fbm(d * 2.2 + 3.1 + t));
  float n = fbm(d * 1.8 + 2.4 * (w - 0.5));
  float n2 = fbm(d * 3.6 - 1.7 * (w - 0.5) + 9.0);
  vec3 c = vec3(0.012, 0.016, 0.040);
  c += uCol[0] * smoothstep(0.42, 0.95, n) * 0.20;
  c += uCol[2] * smoothstep(0.48, 1.00, n2) * 0.18;
  c += uCol[1] * smoothstep(0.55, 1.00, fbm(d * 2.9 + 20.0 + w)) * 0.10;
  c += vec3(0.30, 0.04, 0.05) * uAlert * smoothstep(0.5, 1.0, n * n2 * 2.0) * 0.30; // a stormy red tint while something is critical
  // starfield: three octaves of cell-hashed points
  for (int k = 0; k < 3; k++){
    float s = 55.0 + float(k) * 70.0;
    vec3 p = d * s, cell = floor(p), fr = fract(p) - 0.5;
    float hh = h31(cell + float(k) * 17.0);
    float on = step(0.985 - float(k) * 0.004, hh);
    float dist = length(fr + (vec3(h31(cell + 1.3), h31(cell + 2.7), h31(cell + 4.1)) - 0.5) * 0.6);
    float tw = 0.75 + 0.25 * sin(uT * (1.0 + hh * 4.0) + hh * 90.0);
    vec3 sc = mix(vec3(0.7, 0.85, 1.0), vec3(1.0, 0.85, 0.65), h31(cell + 9.0));
    c += sc * on * tw * smoothstep(0.16, 0.0, dist) * (0.8 - float(k) * 0.2);
  }
  o = vec4(c, 1.0);
}`,fe=`#version 300 es
precision highp float;
in vec4 aA; in vec2 aB;
uniform mat4 uVP; uniform float uT, uPx; uniform vec3 uCol[4];
out vec3 vC;
void main(){
  float r = aA.x, rn = aA.w;
  float th = aA.y + uT * 0.05 + 0.07 * sin(uT * (0.25 + 0.7 / (0.2 + r)) + rn * 6.2831);
  vec3 p = vec3(cos(th) * r, aA.z + 0.012 * sin(uT * 0.6 + rn * 40.0), sin(th) * r);
  gl_Position = uVP * vec4(p, 1.0);
  float core = smoothstep(0.38, 0.0, r);
  vec3 c = mix(uCol[int(aB.x)], vec3(1.0, 0.84, 0.58), core);
  c = mix(c, vec3(0.78, 0.92, 1.0), step(0.94, rn) * 0.75);
  vC = c * (0.45 + 0.9 * rn);
  gl_PointSize = clamp(aB.y * uPx / max(gl_Position.w, 0.15), 1.0, 12.0);
}`,ue=`#version 300 es
precision mediump float;
in vec3 vC; out vec4 o; uniform float uGain;
void main(){ float d = length(gl_PointCoord - 0.5) * 2.0; float a = exp(-d * d * 4.5) * step(d, 1.0); o = vec4(vC * a * uGain, a); }`,me=`#version 300 es
precision highp float;
in vec3 aP; in vec3 aC; in vec2 aS; // aS = size, kind
uniform mat4 uVP; uniform float uPx, uMax;
out vec3 vC; out float vK; out float vSz;
void main(){
  gl_Position = uVP * vec4(aP, 1.0);
  vC = aC; vK = aS.y; vSz = aS.x;
  gl_PointSize = clamp(aS.x * uPx / max(gl_Position.w, 0.15), 2.0, uMax);
}`,pe=`#version 300 es
precision mediump float;
in vec3 vC; in float vK; in float vSz; out vec4 o; uniform float uT;
void main(){
  vec2 p = (gl_PointCoord - 0.5) * 2.0; float r = length(p);
  if (r > 1.0) discard;
  float core = exp(-r * r * 26.0), halo = exp(-r * 5.0) * 0.32;
  float spikes = (exp(-abs(p.x) * 30.0) * exp(-abs(p.y) * 2.6) + exp(-abs(p.y) * 30.0) * exp(-abs(p.x) * 2.6)) * 0.55;
  vec3 col;
  if (vK < 0.5) { col = vC * (core * 2.4 + halo + spikes) + vec3(core * 0.8); }
  else if (vK < 1.5) { // alert flare: expanding double ring + pulsing core
    float ph = fract(uT * 0.55), ph2 = fract(uT * 0.55 + 0.5);
    float ring = exp(-pow((r - ph * 0.92) * 11.0, 2.0)) * (1.0 - ph) + exp(-pow((r - ph2 * 0.92) * 11.0, 2.0)) * (1.0 - ph2);
    float pulse = 0.75 + 0.25 * sin(uT * 6.0);
    col = vC * (core * 2.8 * pulse + halo * 1.6 + spikes * 1.4 + ring * 1.1) + vec3(core * 0.7);
  } else { col = vC * (core * 1.3 + halo * 1.2); }
  o = vec4(col, 1.0);
}`,de=`#version 300 es
precision mediump float;
in vec2 vUv; out vec4 o; uniform sampler2D uTex; uniform vec2 uTexel;
void main(){
  vec3 c = texture(uTex, vUv + uTexel * vec2(-1.0, -1.0)).rgb + texture(uTex, vUv + uTexel * vec2(1.0, -1.0)).rgb
         + texture(uTex, vUv + uTexel * vec2(-1.0, 1.0)).rgb + texture(uTex, vUv + uTexel * vec2(1.0, 1.0)).rgb;
  c *= 0.25; float l = max(c.r, max(c.g, c.b));
  o = vec4(c * smoothstep(0.30, 0.95, l), 1.0);
}`,ve=`#version 300 es
precision mediump float;
in vec2 vUv; out vec4 o; uniform sampler2D uTex; uniform vec2 uDir;
void main(){
  vec3 c = texture(uTex, vUv).rgb * 0.2270;
  c += (texture(uTex, vUv + uDir * 1.3846).rgb + texture(uTex, vUv - uDir * 1.3846).rgb) * 0.3162;
  c += (texture(uTex, vUv + uDir * 3.2308).rgb + texture(uTex, vUv - uDir * 3.2308).rgb) * 0.0703;
  o = vec4(c, 1.0);
}`,he=`#version 300 es
precision highp float;
in vec2 vUv; out vec4 o; uniform sampler2D uScene, uBloom, uNeb; uniform float uT, uBloomAmt, uAbe;
float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main(){
  vec2 c = vUv - 0.5; float rr = dot(c, c);
  vec2 off = c * rr * uAbe;
  vec3 s = vec3(texture(uScene, vUv - off).r, texture(uScene, vUv).g, texture(uScene, vUv + off).b);
  vec3 b = texture(uBloom, vUv).rgb;
  vec3 n = texture(uNeb, vUv).rgb;
  vec3 col = s + b * uBloomAmt + n;
  col = 1.0 - exp(-col * 1.35);
  col *= 1.0 - smoothstep(0.18, 0.62, rr) * 0.7;
  col += (h(vUv * 900.0 + uT) - 0.5) * 0.018;
  o = vec4(col, 1.0);
}`;function xe(a){let s=new Float32Array(a*4),g=new Float32Array(a*2);for(let l=0;l<a;l++){let u=A()<.14,x=Math.floor(A()*4),m,w,D;u?(m=Math.pow(A(),1.7)*.34,w=A()*6.2832,D=Mt()*.075*(1-m)):(m=.08+Math.pow(A(),.82)*.92,w=x*Math.PI/2+m*Rt+Mt()*(.05+.28*(1-m)*(1-m)+.07*m),D=Mt()*.028*(1.15-m)),s[l*4]=m,s[l*4+1]=w,s[l*4+2]=D,s[l*4+3]=A(),g[l*2]=x,g[l*2+1]=5+A()*A()*22}return{A:s,B:g}}function ye(){let a=[];return H.forEach((s,g)=>{let l=s.agents.length;s.agents.forEach((u,x)=>{let m=.2+.7*(x+.5)/l,w=g*Math.PI/2+m*Rt+(x%2?.07:-.07);a.push({name:u,host:s.name,hostIdx:g,r:m,th:w,y:(x*37%7-3)*.006,col:s.col,alert:0,alertText:""})})}),a}var pt=(a,s)=>{let g=a.th+s*.05;return[Math.cos(g)*a.r,a.y,Math.sin(g)*a.r]};function ge(){let a=document.getElementById("galaxy-canvas"),s=document.getElementById("galaxy-stage");if(!a||!s)return;let g=document.getElementById("galaxy-list"),l=document.getElementById("galaxy-card"),u=document.getElementById("galaxy-feed-state"),x=document.getElementById("galaxy-reset"),m=document.getElementById("galaxy-labels"),w=document.getElementById("galaxy-fallback"),D=ye(),n=null,$=new Map,T=null,M=null,dt=new Map;g&&H.forEach(e=>{let o=document.createElement("div");o.className="galaxy-group";let i=document.createElement("h2");i.textContent=e.name,o.appendChild(i),D.filter(c=>c.host===e.name).forEach(c=>{let p=document.createElement("button");p.type="button",p.className="galaxy-pick",p.dataset.host=e.id,p.textContent=c.name;let d=document.createElement("span");d.className="galaxy-tag",p.appendChild(d),p.addEventListener("click",()=>O(c)),o.appendChild(p),dt.set(c.name,p)}),g.appendChild(o)}),D.forEach(e=>$.set(e.name.toLowerCase(),e));function Pt(e){return`${e.name} \xB7 ${e.host} host${e.alertText?` \xB7 ${e.alertText}`:" \xB7 no open alerts"}`}function O(e){T=e,l&&(l.textContent=e?Pt(e):"Nothing selected."),dt.forEach((o,i)=>o.setAttribute("aria-pressed",String(!!e&&e.name===i))),e&&n&&(n.fly=1),R=!0}x?.addEventListener("click",()=>{O(null),n&&(n.fly=0,n.flyHome=!0,n.vy=0,n.vp=0)}),document.addEventListener("keydown",e=>{e.key==="Escape"&&(O(null),n&&(n.flyHome=!0))}),window.addEventListener("keydown",e=>{if(!n)return;let o=document.activeElement;if(o&&(o.tagName==="INPUT"||o.tagName==="TEXTAREA"||o.isContentEditable))return;let i=.06,c=1.45,p=.7,d=4.8,y=()=>{n.fly=0,n.flyHome=!1,W()};e.key==="ArrowLeft"?(e.preventDefault(),n.yaw-=i,y()):e.key==="ArrowRight"?(e.preventDefault(),n.yaw+=i,y()):e.key==="ArrowUp"?(e.preventDefault(),n.pitch=Math.min(c,Math.max(-c,n.pitch-i)),y()):e.key==="ArrowDown"?(e.preventDefault(),n.pitch=Math.min(c,Math.max(-c,n.pitch+i)),y()):e.key==="+"||e.key==="="?(e.preventDefault(),n.dist=Math.max(p,n.dist-.2),y()):e.key==="-"||e.key==="_"?(e.preventDefault(),n.dist=Math.min(d,n.dist+.2),y()):(e.key==="r"||e.key==="R")&&(e.preventDefault(),n.fly=0,n.flyHome=!0,n.vy=0,n.vp=0,W())});let vt=0;function ht(e=""){if(!u)return;if(!vt){u.dataset.state=e?"error":"loading",u.textContent=e?`Alert feed unavailable \xB7 ${e}`:"Alert feed \xB7 connecting";return}let o=Math.max(0,Math.floor((Date.now()-vt)/1e3)),i=o>90?"stale":e?"error":"ok";u.dataset.state=i;let c=o<60?`${o}s ago`:`${Math.floor(o/60)}m ago`;u.textContent=`Alert feed \xB7 ${i==="ok"?"updated":i==="stale"?"stale":"refresh failed"} ${c}${e?` \xB7 ${e}`:""}`}async function Ft(){try{let e=new AbortController,o=setTimeout(()=>e.abort(),8e3),i;try{i=await fetch("/api/fleet/alerts",{cache:"no-store",signal:e.signal})}finally{clearTimeout(o)}if(!i.ok)throw new Error(`HTTP ${i.status}`);let c=await i.json();vt=Date.now(),D.forEach(d=>{d.alert=0,d.alertText=""});let p=0;for(let d of Ot(c.alerts)){let y=$.get(String(d.agent||"").toLowerCase());if(!y)continue;let b=d.sev==="crit"?2:d.sev==="warn"?1:0;b>y.alert&&(y.alert=b,y.alertText=`${d.sev}: ${String(d.text||"").replace(/^AM /,"").slice(0,90)}`),b===2&&(p=1)}xt=p,dt.forEach((d,y)=>{let b=$.get(y.toLowerCase());d.firstChild&&(d.querySelector(".galaxy-tag").textContent=b.alert?b.alert===2?" crit":" warn":""),d.dataset.alert=String(b.alert)}),T&&l&&(l.textContent=Pt(T)),ht(),R=!0}catch(e){ht(String(e?.message||"network error").slice(0,50))}}let xt=0,R=!0;Ft(),setInterval(()=>{document.hidden||Ft()},3e4),setInterval(()=>ht(),1e4);let t=null;try{t=a.getContext("webgl2",{antialias:!1,alpha:!1,powerPreference:"high-performance",preserveDrawingBuffer:!1})}catch{t=null}if(!t){w&&(w.hidden=!1),s.dataset.mode="list";return}s.dataset.mode="webgl";let et=Math.min(innerWidth,innerHeight)<700||Gt?.(),z=et?16e3:64e3,_;try{_={neb:V(t,mt,le,"nebula"),part:V(t,fe,ue,"stars"),spr:V(t,me,pe,"sprites"),bright:V(t,mt,de,"bright"),blur:V(t,mt,ve,"blur"),comp:V(t,mt,he,"composite")}}catch(e){console.warn("galaxy shaders",e),w&&(w.hidden=!1),s.dataset.mode="list";return}let Kt={},v=(e,o)=>(Kt[e]||={})[o]??=t.getUniformLocation(_[e],o),jt=Math.min(t.getParameter(t.ALIASED_POINT_SIZE_RANGE)[1]||64,220),{A:Ct,B:Zt}=xe(z),yt=(e,o=t.STATIC_DRAW)=>{let i=t.createBuffer();return t.bindBuffer(t.ARRAY_BUFFER,i),t.bufferData(t.ARRAY_BUFFER,e,o),i},Ut=t.createVertexArray();t.bindVertexArray(Ut);let Jt=yt(Ct),Qt=yt(Zt),G=(e,o)=>t.getAttribLocation(_[e],o);t.bindBuffer(t.ARRAY_BUFFER,Jt),t.enableVertexAttribArray(G("part","aA")),t.vertexAttribPointer(G("part","aA"),4,t.FLOAT,!1,0,0),t.bindBuffer(t.ARRAY_BUFFER,Qt),t.enableVertexAttribArray(G("part","aB")),t.vertexAttribPointer(G("part","aB"),2,t.FLOAT,!1,0,0);let St=128,nt=8,U=new Float32Array(St*nt),Bt=t.createVertexArray();t.bindVertexArray(Bt);let te=yt(U,t.DYNAMIC_DRAW);[["aP",3,0],["aC",3,3],["aS",2,6]].forEach(([e,o,i])=>{let c=G("spr",e);t.enableVertexAttribArray(c),t.vertexAttribPointer(c,o,t.FLOAT,!1,nt*4,i*4)});let _t=t.createVertexArray(),ot=(e,o)=>{let i=t.createTexture();t.bindTexture(t.TEXTURE_2D,i),t.texImage2D(t.TEXTURE_2D,0,t.RGBA8,e,o,0,t.RGBA,t.UNSIGNED_BYTE,null),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_MIN_FILTER,t.LINEAR),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_MAG_FILTER,t.LINEAR),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_S,t.CLAMP_TO_EDGE),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_T,t.CLAMP_TO_EDGE);let c=t.createFramebuffer();return t.bindFramebuffer(t.FRAMEBUFFER,c),t.framebufferTexture2D(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,i,0),{tex:i,fb:c,w:e,h:o}},h=null,k=0,I=0,L=1,ee=()=>{h&&(Object.values(h).forEach(e=>{t.deleteTexture(e.tex),t.deleteFramebuffer(e.fb)}),h=null)};function Y(){let e=qt(et?1.25:1.75)*L,o=Math.max(2,Math.round(s.clientWidth*e)),i=Math.max(2,Math.round(s.clientHeight*e));if(o===k&&i===I&&h)return;k=o,I=i,a.width=o,a.height=i,ee();let c=p=>Math.max(2,Math.round(p));h={scene:ot(o,i),a:ot(c(o/4),c(i/4)),b:ot(c(o/4),c(i/4)),c:ot(c(o/4),c(i/4))},R=!0}n={yaw:.6,pitch:1.15,dist:6,tx:0,ty:0,tz:0,vy:0,vp:0,fly:0,flyHome:!1,intro:ut?1:0,last:0};let X={yaw:.6,pitch:.62,dist:2.15};ut&&(n.pitch=X.pitch,n.dist=X.dist);let P=new Map,q=0,N=!1,Dt=performance.now(),W=()=>{Dt=performance.now(),R=!0};a.addEventListener("pointerdown",e=>{if(a.setPointerCapture?.(e.pointerId),P.set(e.pointerId,[e.clientX,e.clientY]),N=!0,n.vy=n.vp=0,P.size===2){let[o,i]=[...P.values()];q=Math.hypot(o[0]-i[0],o[1]-i[1])}K=[e.clientX,e.clientY],W()});let K=null;a.addEventListener("pointermove",e=>{let o=a.getBoundingClientRect();if(F.x=e.clientX-o.left,F.y=e.clientY-o.top,F.in=!0,P.has(e.pointerId)){let i=P.get(e.pointerId),c=e.clientX-i[0],p=e.clientY-i[1];if(P.set(e.pointerId,[e.clientX,e.clientY]),P.size===2){let[d,y]=[...P.values()],b=Math.hypot(d[0]-y[0],d[1]-y[1]);q&&(n.dist=Math.min(4.8,Math.max(.7,n.dist*q/b))),q=b}else N&&(n.yaw-=c*.0052,n.pitch=Math.min(1.45,Math.max(-1.45,n.pitch+p*.0052)),n.vy=-c*.0052,n.vp=p*.0052,n.fly=0)}W()});let It=e=>{if(P.delete(e.pointerId),P.size<2&&(q=0),P.size===0){if(N=!1,K&&Math.hypot(e.clientX-K[0],e.clientY-K[1])<5){let o=Lt();O(o),o||(n.flyHome=!0)}K=null}};a.addEventListener("pointerup",It),a.addEventListener("pointercancel",It),a.addEventListener("pointerleave",()=>{F.in=!1,M=null,a.style.cursor=""}),a.addEventListener("wheel",e=>{let o=Math.min(4.8,Math.max(.7,n.dist*Math.exp(e.deltaY*.0012)));o!==n.dist&&(n.dist=o,e.preventDefault(),W())},{passive:!1});let F={x:0,y:0,in:!1},gt=(e,o)=>{let i=document.createElement("span");return i.className=`galaxy-label ${e}`,i.textContent=o,m?.appendChild(i),i},rt=H.map(e=>gt("is-host",e.name));rt.forEach((e,o)=>{e.dataset.host=H[o].id});let j=gt("is-tip","");j.hidden=!0;let Z=gt("is-sel","");Z.hidden=!0;let at=null,bt=[],ne=Array.from({length:3},()=>({p:[0,0,0],v:[0,0,0],life:0,wait:A()*6})),At=(e,o,i=0,c=-16)=>{let p=(o[0]*.5+.5)*s.clientWidth,d=(1-(o[1]*.5+.5))*s.clientHeight;e.style.transform=`translate(${p.toFixed(1)}px, ${d.toFixed(1)}px) translate(-50%, 0) translate(${i}px, ${c}px)`};function it(e){let o=at,i=e[0],c=e[1],p=e[2],d=o[0]*i+o[4]*c+o[8]*p+o[12],y=o[1]*i+o[5]*c+o[9]*p+o[13],b=o[3]*i+o[7]*c+o[11]*p+o[15];return b<=.05?null:[d/b,y/b,b]}function Lt(){let e=null,o=26;for(let i of bt){let c=(i.p[0]*.5+.5)*s.clientWidth,p=(1-(i.p[1]*.5+.5))*s.clientHeight,d=Math.hypot(c-F.x,p-F.y);d<o&&(o=d,e=i.a)}return e}let S=0,kt=0,J=0,st=0,Nt=performance.now(),ct=0,lt=0,Vt=new Float32Array(H.flatMap(e=>e.col));function oe(e){let o=Math.min(.1,(e-Nt)/1e3);Nt=e;let i=!ut&&!Wt();if(i&&(S+=o),document.hidden)return;if(i&&(o>.034?(J++,st=0):o<.02&&(st++,J=Math.max(0,J-1)),J>40&&L>.5?(L=Math.max(.5,L*.8),J=0,Y(),z>2e4&&(z=Math.round(z*.7))):st>600&&L<1&&(L=Math.min(1,L*1.15),st=0,Y())),n.intro<1){n.intro=Math.min(1,n.intro+o/3.4);let r=1-Math.pow(1-n.intro,3);n.dist=6+(X.dist-6)*r,n.pitch=1.15+(X.pitch-1.15)*r,n.yaw+=o*.12*(1-r),R=!0}if(!N){n.yaw+=n.vy,n.pitch=Math.min(1.45,Math.max(-1.45,n.pitch+n.vp));let r=Math.pow(.94,o*60);n.vy*=r,n.vp*=r,Math.abs(n.vy)+Math.abs(n.vp)>1e-4&&(R=!0)}let c=performance.now()-Dt>4e3;if(i&&c&&!T&&!N&&n.intro>=1&&(n.yaw+=o*.045),i&&c&&!N&&!T&&n.intro>=1&&F.in?(ct+=((F.x/Math.max(1,k)-.5)*.22-ct)*(1-Math.pow(.05,o)),lt+=((.5-F.y/Math.max(1,I))*.16-lt)*(1-Math.pow(.05,o))):(ct*=Math.pow(.05,o),lt*=Math.pow(.05,o)),T){let r=pt(T,S),f=1-Math.pow(.001,o);n.tx+=(r[0]-n.tx)*f,n.ty+=(r[1]-n.ty)*f,n.tz+=(r[2]-n.tz)*f,n.fly&&(n.dist+=(1.15-n.dist)*f,Math.abs(n.dist-1.15)<.02&&(n.fly=0)),R=!0}else{let r=1-Math.pow(.02,o);n.tx*=1-r,n.ty*=1-r,n.tz*=1-r,n.flyHome&&(n.dist+=(X.dist-n.dist)*r,Math.abs(n.dist-X.dist)<.02&&(n.flyHome=!1))}if(i&&(R=!0),!R)return;R=!1,Y();let p=k/I,d=[n.tx+ct+n.dist*Math.cos(n.pitch)*Math.sin(n.yaw),n.ty+lt+n.dist*Math.sin(n.pitch),n.tz+n.dist*Math.cos(n.pitch)*Math.cos(n.yaw)],y=se(d,[n.tx,n.ty,n.tz],[0,1,0]);at=ce(ie(.9,p,.05,40),y.m);let b=0,Tt=(r,f,E,C)=>{let B=b++*nt;U[B]=r[0],U[B+1]=r[1],U[B+2]=r[2],U[B+3]=f[0],U[B+4]=f[1],U[B+5]=f[2],U[B+6]=E,U[B+7]=C};Tt([0,0,0],[1,.82,.55],340,2),bt=[];for(let r of D){let f=pt(r,S),E=T===r,C=M===r,B=r.alert===2?ae:r.alert===1?re:r.col;Tt(f,B,(r.alert?120:84)*(E?1.6:C?1.3:1),r.alert?1:0);let $t=it(f);$t&&bt.push({a:r,p:$t})}for(let r of ne){if(r.life<=0){if(!i||(r.wait-=o,r.wait>0))continue;let f=A()*6.28,E=1.6+A();r.p=[Math.cos(f)*E,(A()-.5)*.9,Math.sin(f)*E];let C=f+Math.PI+(A()-.5)*.9;r.v=[Math.cos(C)*.9,(A()-.5)*.12,Math.sin(C)*.9],r.life=3.2}i&&(r.life-=o,r.p[0]+=r.v[0]*o,r.p[1]+=r.v[1]*o,r.p[2]+=r.v[2]*o,r.life<=0&&(r.wait=2+A()*7));for(let f=0;f<14&&b<St;f++){let E=f*.05;Tt([r.p[0]-r.v[0]*E,r.p[1]-r.v[1]*E,r.p[2]-r.v[2]*E],[.7-f*.03,.85-f*.04,1-f*.05],f===0?24:15-f,2)}}if(t.bindBuffer(t.ARRAY_BUFFER,te),t.bufferSubData(t.ARRAY_BUFFER,0,U,0,b*nt),F.in&&!N){let r=Lt();r!==M&&(M=r,a.style.cursor=r?"pointer":"")}else F.in||(M=null);let Xt=I/900*1*(et?1.1:1);t.bindFramebuffer(t.FRAMEBUFFER,h.b.fb),t.viewport(0,0,h.b.w,h.b.h),t.disable(t.BLEND),t.useProgram(_.neb),t.bindVertexArray(_t),t.uniform3fv(v("neb","uF"),y.f),t.uniform3fv(v("neb","uR"),y.s),t.uniform3fv(v("neb","uU"),y.u),t.uniform1f(v("neb","uAsp"),p),t.uniform1f(v("neb","uT"),S),t.uniform1f(v("neb","uAlert"),xt),t.uniform3fv(v("neb","uCol[0]"),Vt),t.drawArrays(t.TRIANGLES,0,3),t.bindFramebuffer(t.FRAMEBUFFER,h.scene.fb),t.viewport(0,0,k,I),t.disable(t.BLEND),t.enable(t.BLEND),t.blendFunc(t.ONE,t.ONE),t.useProgram(_.part),t.bindVertexArray(Ut),t.uniformMatrix4fv(v("part","uVP"),!1,at),t.uniform1f(v("part","uT"),S),t.uniform1f(v("part","uPx"),Xt*1.35),t.uniform3fv(v("part","uCol[0]"),Vt),t.uniform1f(v("part","uGain"),et?.4:.22),t.drawArrays(t.POINTS,0,Math.min(z,Ct.length/4)),t.useProgram(_.spr),t.bindVertexArray(Bt),t.uniformMatrix4fv(v("spr","uVP"),!1,at),t.uniform1f(v("spr","uT"),S),t.uniform1f(v("spr","uPx"),Xt),t.uniform1f(v("spr","uMax"),jt),t.drawArrays(t.POINTS,0,b),t.disable(t.BLEND),t.bindVertexArray(_t);let Q=(r,f)=>{t.activeTexture(t.TEXTURE0+r),t.bindTexture(t.TEXTURE_2D,f.tex)};t.bindFramebuffer(t.FRAMEBUFFER,h.a.fb),t.viewport(0,0,h.a.w,h.a.h),t.useProgram(_.bright),Q(0,h.scene),t.uniform1i(v("bright","uTex"),0),t.uniform2f(v("bright","uTexel"),1/k,1/I),t.drawArrays(t.TRIANGLES,0,3),t.useProgram(_.blur),t.uniform1i(v("blur","uTex"),0);let ft=(r,f,E,C)=>{t.bindFramebuffer(t.FRAMEBUFFER,f.fb),t.viewport(0,0,f.w,f.h),Q(0,r),t.uniform2f(v("blur","uDir"),E/r.w,C/r.h),t.drawArrays(t.TRIANGLES,0,3)};ft(h.a,h.c,1,0),ft(h.c,h.a,0,1),ft(h.a,h.c,2.2,0),ft(h.c,h.a,0,2.2),t.bindFramebuffer(t.FRAMEBUFFER,null),t.viewport(0,0,k,I),t.useProgram(_.comp),Q(0,h.scene),Q(1,h.a),Q(2,h.b),t.uniform1i(v("comp","uScene"),0),t.uniform1i(v("comp","uBloom"),1),t.uniform1i(v("comp","uNeb"),2),t.uniform1f(v("comp","uT"),S%100),t.uniform1f(v("comp","uBloomAmt"),1.6+xt*.3),t.uniform1f(v("comp","uAbe"),.012),t.drawArrays(t.TRIANGLES,0,3),t.activeTexture(t.TEXTURE0),H.forEach((r,f)=>{let E=f*Math.PI/2+1*Rt+S*.05,C=it([Math.cos(E)*1,.02,Math.sin(E)*1]);C?(rt[f].hidden=!1,At(rt[f],C,0,-8)):rt[f].hidden=!0});let Ht=M&&M!==T;if(j.hidden=!Ht,Ht){j.textContent=M.name+(M.alert?` \xB7 ${M.alert===2?"crit":"warn"}`:"");let r=it(pt(M,S));r?At(j,r,0,14):j.hidden=!0}if(Z.hidden=!T,T){Z.textContent=T.name;let r=it(pt(T,S));r?At(Z,r,0,22):Z.hidden=!0}++kt===2&&(document.documentElement.dataset.galaxy="ready",window.__galaxy={frames:()=>kt,particles:()=>z,quality:()=>L})}let zt=e=>{try{oe(e)}catch(o){console.warn("galaxy frame",o),s.dataset.mode="list",w&&(w.hidden=!1);return}requestAnimationFrame(zt)};new ResizeObserver(()=>{h&&Y(),R=!0}).observe(s),a.addEventListener("webglcontextlost",e=>{e.preventDefault(),s.dataset.mode="list"}),Y(),requestAnimationFrame(zt);let Et=new URLSearchParams(location.search).get("focus");Et&&$.get(Et.toLowerCase())&&O($.get(Et.toLowerCase()))}try{ge()}catch(a){console.warn("galaxy init",a)}
//# sourceMappingURL=galaxy-N3ROTS6O.js.map
