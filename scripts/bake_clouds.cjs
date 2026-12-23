// Generate original storm density maps for the moving atmosphere. Optional offline build: node scripts/bake_clouds.cjs, with sharp installed.
// The maps are polar projections of a spiral vortex. No input photograph is needed.
const sharp=require('sharp'),path=require('path');
const {sqrt,sin,cos,min,max,log,exp,abs,floor,hypot,pow}=Math;
const clamp=t=>min(1,max(0,t)), mix=(a,b,t)=>a+(b-a)*t;
const smooth=t=>t*t*(3-2*t), ramp=(lo,hi,x)=>smooth(clamp((x-lo)/(hi-lo)));
let seed=773978;
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
const map=new Float32Array(256*256).map(()=>rand()*2-1);
function noise(x,y){
 const i=floor(x), j=floor(y), a=i&255, b=(i+1)&255, c=(j&255)<<8, d=((j+1)&255)<<8;
 const u=smooth(x-i),v=smooth(y-j);
 return mix(mix(map[c+a],map[c+b],u),mix(map[d+a],map[d+b],u),v)
}
function fBm(x,y,layers=7,gain=.53){
 let sum=0,w=1;
 for(let i=0;i<layers;i++){
  sum+=w*noise(x,y);
  const u=x*1.613+y*1.27+41;
  y=-x*1.27+y*1.613+36;x=u;
  w*=gain
 }
 return sum
}
function height(x,y,outer){
 const r=hypot(x,y),z=outer?29:73;
 const w=2.65*log(.12+r)+.22*fBm(x*1.4+z,y*1.4,4);
 const q=cos(w),k=sin(w);
 // Backwards advection. Cloud tops and lower spiral arms have distinct pitch and scale.
 let a=(q*x+k*y)*6+z,b=(-k*x+q*y)*6+z;
 const d=fBm(a*1.1+40,b*1.1,5),e=fBm(b+23,a+48,6);
 a+=d*.40;b+=e*.40;
 let seams=fBm(a*1.5,b*1.5,7,.60);
 const r0=outer?.106:.163;
 const eye=r0+.009*fBm(a*1.5,b*1.5,5);
 const s=r-eye;
 const base=ramp(-.021,.061,s)*exp(-2.75*max(0,s));
 const wall=exp(-pow((s-.065)/.063,2));
 const billow=fBm(49*x+1.8*seams,49*y+d,5,.64);
 const flakes=fBm(133*x+d,133*y+e,3);
 const rings=sin(57*s+3*seams+d);
 const radial=Math.atan2(y,x)-w;
 const arms=.15*cos(radial*4+.38*e)+.12*sin(radial*7+.53*d);
 const h= .10+.41*base+.26*wall+arms+.185*seams+.084*billow+.044*flakes+.048*rings+.09*d;
 return max(0,h)*ramp(-.042,.015,s)
}

async function storm(name,N,outer){
 let raw=Buffer.alloc(N*N*3),h=new Float32Array(N*N);
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
  let x=(i+.5-N*.5)*2/N,y=(j+.5-N*.5)*2/N;
  if(x*x+y*y<1.05)h[j*N+i]=height(x,y,outer);
 }
 // Ambient occlusion on the billows, with grazing light incident from above the local horizon.
 const fetch=(i,j)=>h[max(0,min(N-1,j))*N+max(0,min(N-1,i))];
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
  let x=(i+.5-N*.5)*2/N,y=(j+.5-N*.5)*2/N,r=hypot(x,y);
  if(r>1.015)continue;
  const v=fetch(i,j),normalX=(fetch(i+1,j)-fetch(i-1,j)),normalY=fetch(i,j+1)-fetch(i,j-1);
  let shadow=0;
  for(let n of [1,2,4,8,16]){
   const ceiling=(fetch(i-n,j)+fetch(i+n,j)+fetch(i,j+n)+fetch(i,j-n))*.25;
   shadow+=max(0,ceiling-v)*.15
  }
  let cloud=clamp(.055+v*.98-.97*shadow+.21*normalY-.12*normalX+.095*normalY/Math.hypot(.10,normalX,normalY));
  const t=pow(cloud,.8);
  for(let c=0;c<3;c++) raw[3*(j*N+i)+c]=Math.round(mix([12,46,82][c],[252,253,251][c],t));
 }
 await sharp(raw,{raw:{width:N,height:N,channels:3}}).webp({quality:86,effort:6}).toFile(path.join(__dirname,'art',name+'.webp')).then(console.log)
}
(async()=>{await storm('eyewall',492,false);await storm('rainbands',624,true)})()
