/* ============================================ Šolja: papir za sublimaciju jedne šolje (SPEC §6)
   Pregledač samo pokazuje i šalje mere u mm; list za štampu crta server (solja.py).
   Ogledalo radi Epsonov preset zapamćen iz drajvera, ne app. */
const SP={dz:null, papir:[210,100], solja:{precnik:82,visina:96}, maks:3, stampac:null, drajver:false,
          izabran:-1, ogl:false, zona:true, fontovi:[]};
const S_PX=4;                                   // px po mm unutrašnjeg papira (za 3D i prikaz)
const sPun=document.createElement('canvas'), sPg=sPun.getContext('2d');
const sList=$('#so-papir'), sLg=sList.getContext('2d'), sScena=$('#scena-solja');
let sK=1, sVuce=null, tSolja=null;
const S_M=44;   // px oko papira: ručice (rotacija ispod okvira) ne smeju da se seku
const S_ROT_PX=26;
const S_SLIKE={};

function sSlika(sid){
  if(!S_SLIKE[sid]){ const im=new Image(); im.onload=()=>sCrtaj(); im.src='/api/solja/slika/'+sid+'?w=900'; S_SLIKE[sid]=im; }
  return S_SLIKE[sid];
}
async function ucitajSolju(){
  try{
    const r=await (await fetch('/api/solja')).json();
    SP.dz=r.dizajn; SP.papir=r.papir; SP.solja=r.solja; SP.maks=r.maks_kom;
    SP.stampac=r.stampac; SP.drajver=r.drajver; SP.fontovi=r.fontovi;
    ['#so-t-font','#so-et-font'].forEach(x=>{ $(x).innerHTML=r.fontovi.map(f=>'<option>'+ucini(f)+'</option>').join(''); });
    $('#so-t-font').value='Georgia';
  }catch(e){ SP.dz={elementi:[],pozadina:'#FFFFFF',kom:1,linije:true}; }
  SP.izabran=-1; sPanel(); sTabak(); sCrtaj(); sSolja3d();
}
function sCuvaj(){
  clearTimeout(tSolja);
  tSolja=setTimeout(()=> fetch('/api/solja',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({dizajn:SP.dz})}), 300);
}
function sIzmena(){ sPanel(); sCrtaj(); sCuvaj(); }

/* ---------- crtanje ---------- */
function sCrtajPun(){
  const [W,H]=SP.papir;
  sPun.width=W*S_PX; sPun.height=H*S_PX;
  sPg.fillStyle=SP.dz.pozadina; sPg.fillRect(0,0,sPun.width,sPun.height);
  for(const e of SP.dz.elementi){
    sPg.save(); sPg.translate(e.x*S_PX,e.y*S_PX); sPg.rotate(e.r*Math.PI/180);
    if(e.t==='slika'){ const im=sSlika(e.sid); if(im.complete&&im.naturalWidth) sPg.drawImage(im,-e.w*S_PX/2,-e.h*S_PX/2,e.w*S_PX,e.h*S_PX); }
    else { sPg.font=(e.vis*S_PX)+'px "'+e.font+'"'; sPg.fillStyle=e.boja; sPg.textAlign='center'; sPg.textBaseline='middle';
           sPg.fillText(e.tekst,0,0); e.w=sPg.measureText(e.tekst).width/S_PX; e.h=e.vis*1.2; }
    sPg.restore();
  }
}
const sCss=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
function sCrtaj(){
  if(MODUL!=='solja' || !SP.dz) return;
  sCrtajPun();
  const [W,H]=SP.papir, d=devicePixelRatio;
  sK=Math.min((sScena.clientWidth-40-2*S_M)/W,(sScena.clientHeight-40-2*S_M)/H);
  if(!(sK>0)) return;
  sList.width=Math.round((W*sK+2*S_M)*d); sList.height=Math.round((H*sK+2*S_M)*d);
  sList.style.width=(W*sK+2*S_M)+'px'; sList.style.height=(H*sK+2*S_M)+'px';
  sLg.setTransform(d,0,0,d,d*S_M,d*S_M);
  sLg.save(); sLg.shadowColor='rgba(0,0,0,.3)'; sLg.shadowBlur=12; sLg.shadowOffsetY=2;
  sLg.fillStyle='#fff'; sLg.fillRect(0,0,W*sK,H*sK); sLg.restore();
  sLg.save(); if(SP.ogl){ sLg.translate(W*sK,0); sLg.scale(-1,1); }
  sLg.drawImage(sPun,0,0,W*sK,H*sK); sLg.restore();
  if(!SP.ogl){
    sLg.setLineDash([3,4]); sLg.lineWidth=1; sLg.strokeStyle='rgba(200,120,170,.6)';
    sLg.beginPath(); sLg.moveTo(W/2*sK,0); sLg.lineTo(W/2*sK,H*sK); sLg.stroke();             // sredina = naspram drške
    if(SP.zona){ sLg.strokeStyle='rgba(120,120,120,.4)'; sLg.strokeRect(10*sK,10*sK,(W-20)*sK,(H-20)*sK); }
    sLg.setLineDash([]);
    sLg.fillStyle='rgba(120,110,100,.8)'; sLg.font='11px system-ui';
    sLg.fillText('drška',5,H/2*sK+4); sLg.textAlign='right'; sLg.fillText('drška',W*sK-5,H/2*sK+4); sLg.textAlign='left';
    const e=SP.dz.elementi[SP.izabran];
    if(e){
      const ak=sCss('--naglasak'), hw=e.w*sK/2+3, hh=e.h*sK/2+3;
      sLg.save(); sLg.translate(e.x*sK,e.y*sK); sLg.rotate(e.r*Math.PI/180);
      sLg.strokeStyle=ak; sLg.lineWidth=1.5; sLg.strokeRect(-hw,-hh,hw*2,hh*2);
      sLg.beginPath(); sLg.moveTo(0,hh); sLg.lineTo(0,hh+S_ROT_PX-9); sLg.stroke();
      for(const [sx,sy] of [[-1,-1],[1,-1],[-1,1],[1,1]]){ sLg.beginPath(); sLg.arc(sx*hw,sy*hh,5.5,0,7); sLg.fillStyle='#fff'; sLg.fill(); sLg.stroke(); }
      sLg.beginPath(); sLg.arc(0,hh+S_ROT_PX,9,0,7); sLg.fillStyle='#fff'; sLg.fill(); sLg.stroke();
      sLg.beginPath(); sLg.arc(0,hh+S_ROT_PX,4.5,-.4,Math.PI*1.35); sLg.stroke();
      sLg.restore();
      if(sVuce && sVuce.v==='rot'){ sLg.fillStyle=ak; sLg.font='bold 12px system-ui'; sLg.fillText(Math.round(e.r)+'°',e.x*sK+14,e.y*sK-14); }
    }
  }
  sTabak(); if(S3.osvezi) S3.osvezi();
}

/* ---------- miš: pomeranje, uglovi (veličina), kružić (rotacija) - kao u Canvi ---------- */
function sMm(ev){ const b=sList.getBoundingClientRect(); return [(ev.clientX-b.left-S_M)/sK,(ev.clientY-b.top-S_M)/sK]; }
function sLok(e,x,y){ const a=-e.r*Math.PI/180, dx=x-e.x, dy=y-e.y; return [dx*Math.cos(a)-dy*Math.sin(a), dx*Math.sin(a)+dy*Math.cos(a)]; }
function sRucica(e,x,y){
  const [lx,ly]=sLok(e,x,y), hw=e.w/2+3/sK, hh=e.h/2+3/sK, r=8/sK;
  if(Math.hypot(lx,ly-(hh+S_ROT_PX/sK))<r+2/sK) return 'rot';
  for(const [sx,sy] of [[-1,-1],[1,-1],[-1,1],[1,1]]) if(Math.hypot(lx-sx*hw,ly-sy*hh)<r) return 'ugao';
  return null;
}
sList.addEventListener('pointerdown',ev=>{
  if(SP.ogl||!SP.dz) return;
  const [x,y]=sMm(ev), el=SP.dz.elementi, izb=el[SP.izabran];
  if(izb){ const h=sRucica(izb,x,y);
    if(h==='rot'){ sVuce={v:'rot',e:izb}; sList.setPointerCapture(ev.pointerId); return; }
    if(h){ const [lx,ly]=sLok(izb,x,y); sVuce={v:'vel',e:izb,w0:izb.w,h0:izb.h,v0:izb.vis,d0:Math.hypot(lx,ly)}; sList.setPointerCapture(ev.pointerId); return; } }
  let n=-1;
  for(let i=el.length-1;i>=0;i--){ const e=el[i],[lx,ly]=sLok(e,x,y); if(Math.abs(lx)<=e.w/2+1&&Math.abs(ly)<=e.h/2+1){ n=i; break; } }
  SP.izabran=n;
  if(n>=0){ sVuce={v:'pom',e:el[n],x,y,ex:el[n].x,ey:el[n].y}; sList.setPointerCapture(ev.pointerId); $('#so-tabovi [data-st="el"]').click(); }
  sPanel(); sCrtaj();
});
sList.addEventListener('pointermove',ev=>{
  const [x,y]=sMm(ev);
  if(!sVuce){ const e=SP.dz&&SP.dz.elementi[SP.izabran], h=e&&sRucica(e,x,y);
    sList.style.cursor=h==='rot'?'grab':h?'nwse-resize':'default'; return; }
  const e=sVuce.e;
  if(sVuce.v==='pom'){ e.x=sVuce.ex+x-sVuce.x; e.y=sVuce.ey+y-sVuce.y; }
  else if(sVuce.v==='rot'){ let a=Math.atan2(x-e.x,-(y-e.y))*180/Math.PI+180; if(a>180) a-=360;
    for(const z of [-180,-90,0,90,180]) if(Math.abs(a-z)<4) a=z;   // lepi se za prave uglove
    e.r=a; }
  else { const [lx,ly]=sLok(e,x,y), k=Math.max(.1,Math.hypot(lx,ly)/sVuce.d0);
    if(e.t==='slika'){ e.w=sVuce.w0*k; e.h=sVuce.h0*k; } else e.vis=Math.max(2,Math.min(120,sVuce.v0*k)); }
  sPanel(); sCrtaj();
});
sList.addEventListener('pointerup',()=>{ if(sVuce){ sVuce=null; sCrtaj(); sCuvaj(); } });

/* ---------- dodavanje ---------- */
function sDodajSliku(sid){
  const im=sSlika(sid), [W,H]=SP.papir;
  const dodaj=()=>{ const o=(im.naturalWidth||1)/(im.naturalHeight||1), h=Math.min(60,H-20), w=Math.min(h*o,W-20);
    SP.dz.elementi.push({t:'slika',sid,x:W/2,y:H/2,w,h:w/o,r:0}); SP.izabran=SP.dz.elementi.length-1;
    $('#so-tabovi [data-st="el"]').click(); sIzmena(); };
  if(im.complete&&im.naturalWidth) dodaj(); else im.addEventListener('load',dodaj,{once:true});
}
$('#so-t-dodaj').onclick=()=>{
  const t=$('#so-t-tekst').value.trim(); if(!t) { $('#so-t-tekst').focus(); return; }
  SP.dz.elementi.push({t:'tekst',tekst:t,font:$('#so-t-font').value,boja:$('#so-t-boja').value,
    vis:+$('#so-t-vis').value,x:SP.papir[0]/2,y:SP.papir[1]/2,r:0,w:0,h:0});
  SP.izabran=SP.dz.elementi.length-1; $('#so-tabovi [data-st="el"]').click(); sIzmena();
};
$('#so-t-vis').oninput=()=> $('#so-t-vis-v').textContent=$('#so-t-vis').value+' mm';

/* ---------- panel elementa ---------- */
function sPanel(){
  const e=SP.dz&&SP.dz.elementi[SP.izabran];
  $('#so-nista').hidden=!!e; $('#so-el').hidden=!e; if(!e) return;
  const sl=e.t==='slika';
  $('#so-vel').value=sl?e.w:e.vis*4;
  $('#so-vel-v').textContent=sl?Math.round(e.w)+' × '+Math.round(e.h)+' mm':'slova '+Math.round(e.vis)+' mm';
  $('#so-rot').value=e.r; $('#so-rot-v').textContent=Math.round(e.r)+'°';
  $('#so-el-tekst').hidden=sl;
  if(!sl){ if(document.activeElement!==$('#so-et-tekst')) $('#so-et-tekst').value=e.tekst;
           $('#so-et-font').value=e.font; $('#so-et-boja').value=e.boja; }
}
const sEl=()=> SP.dz && SP.dz.elementi[SP.izabran];
$('#so-vel').oninput=()=>{ const e=sEl(); if(!e) return; const v=+$('#so-vel').value;
  if(e.t==='slika'){ const k=v/e.w; e.w=v; e.h*=k; } else e.vis=v/4; sIzmena(); };
$('#so-rot').oninput=()=>{ const e=sEl(); if(e){ e.r=+$('#so-rot').value; sIzmena(); } };
$('#so-et-tekst').oninput=()=>{ const e=sEl(); if(e&&e.t==='tekst'){ e.tekst=$('#so-et-tekst').value; sIzmena(); } };
$('#so-et-font').onchange=()=>{ const e=sEl(); if(e&&e.t==='tekst'){ e.font=$('#so-et-font').value; sIzmena(); } };
$('#so-et-boja').oninput=()=>{ const e=sEl(); if(e&&e.t==='tekst'){ e.boja=$('#so-et-boja').value; sIzmena(); } };
$('#so-centar').onclick=()=>{ const e=sEl(); if(e){ e.x=SP.papir[0]/2; e.y=SP.papir[1]/2; sIzmena(); } };
$('#so-napred').onclick=()=>{ const el=SP.dz.elementi; if(SP.izabran<0) return; el.push(el.splice(SP.izabran,1)[0]); SP.izabran=el.length-1; sIzmena(); };
$('#so-nazad').onclick=()=>{ const el=SP.dz.elementi; if(SP.izabran<0) return; el.unshift(el.splice(SP.izabran,1)[0]); SP.izabran=0; sIzmena(); };
function sObrisi(){ if(!sEl()) return; SP.dz.elementi.splice(SP.izabran,1); SP.izabran=-1; sIzmena(); }
$('#so-obrisi').onclick=sObrisi;
document.addEventListener('keydown',e=>{
  if(MODUL!=='solja' || /INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName) || document.querySelector('dialog[open]')) return;
  if(e.key==='Delete'||e.key==='Backspace'){ e.preventDefault(); sObrisi(); }
});
$('#so-ogl').onclick=()=>{ SP.ogl=!SP.ogl; $('#so-ogl').classList.toggle('aktivno',SP.ogl); sCrtaj(); };

/* ---------- pozadina ---------- */
['#FFFFFF','#FFF4D6','#FCE1E4','#DDEFFB','#E3F2DC','#F3E3C3','#2E2A24','#8A2E2E','#2E4A6B','#3F6B3A'].forEach(c=>{
  const b=document.createElement('button'); b.className='bojica'; b.style.background=c; b.setAttribute('aria-label',c);
  b.onclick=()=>{ SP.dz.pozadina=c; $('#so-poz-birac').value=c; $('#so-poz-tekst').textContent=c; sIzmena(); };
  $('#so-bojice').append(b);
});
$('#so-poz-birac').oninput=()=>{ SP.dz.pozadina=$('#so-poz-birac').value.toUpperCase(); $('#so-poz-tekst').textContent=SP.dz.pozadina; sIzmena(); };
$('#so-zona').onchange=()=>{ SP.zona=$('#so-zona').checked; sCrtaj(); };

/* ---------- tabak: 1-3 iste šolje na A4, po šablonu ---------- */
function sTabak(){
  if(!SP.dz) return;
  const c=$('#so-mini'), k=2, d=devicePixelRatio, [W,H]=SP.papir;
  c.width=210*k*d; c.height=297*k*d;
  const g=c.getContext('2d'); g.setTransform(d,0,0,d,0,0);
  g.fillStyle='#fff'; g.fillRect(0,0,210*k,297*k);
  for(let i=0;i<SP.dz.kom;i++){ const vis=Math.min(H,297-i*H); g.drawImage(sPun,0,0,sPun.width,vis*S_PX,0,i*H*k,W*k,vis*k); }
  if(SP.dz.linije){ g.strokeStyle='#999'; g.lineWidth=1;
    for(let i=1;i<=SP.dz.kom;i++){ if(i*H<297){ g.beginPath(); g.moveTo(0,i*H*k); g.lineTo(210*k,i*H*k); g.stroke(); } } }
  $('#so-kom').max=SP.maks; $('#so-kom').value=SP.dz.kom; $('#so-kom-v').textContent=SP.dz.kom;
  $('#so-linije').checked=SP.dz.linije;
  $('#so-poz-birac').value=SP.dz.pozadina; $('#so-poz-tekst').textContent=SP.dz.pozadina;
}
$('#so-kom').oninput=()=>{ SP.dz.kom=+$('#so-kom').value; sTabak(); sCuvaj(); };
$('#so-do-kraja').onclick=()=>{ SP.dz.kom=SP.maks; sTabak(); sCuvaj(); };
$('#so-linije').onchange=()=>{ SP.dz.linije=$('#so-linije').checked; sTabak(); sCuvaj(); };
$$('#so-tabovi button').forEach(b=> b.onclick=()=>{
  $$('#so-tabovi button').forEach(x=>x.classList.toggle('aktivan',x===b));
  $$('[data-sp]').forEach(p=> p.hidden=p.dataset.sp!==b.dataset.st);
  if(b.dataset.st==='tabak') sTabak();
});

/* ---------- 3D šolja (three.js, lokalno /static/three.min.js); vrti se mišem ---------- */
const S3={};
function sSolja3d(){
  if(S3.gotovo || MODUL!=='solja') { if(S3.velicina) S3.velicina(); return; }
  if(!window.THREE){
    if(!S3.ucitava){ S3.ucitava=true; const sc=document.createElement('script'); sc.src='/static/three.min.js';
      sc.onload=()=>sSolja3d(); document.head.appendChild(sc); }
    return;
  }
  S3.gotovo=true;
  const mesto=$('#solja3d'), R=SP.solja.precnik/20, H=SP.solja.visina/10, OBIM=2*Math.PI*R;   // cm
  const rend=new THREE.WebGLRenderer({antialias:true,alpha:true}); rend.setPixelRatio(devicePixelRatio); mesto.prepend(rend.domElement);
  const sc=new THREE.Scene(), cam=new THREE.PerspectiveCamera(30,1,.1,100); cam.position.set(0,4,33); cam.lookAt(0,-.3,0);
  sc.add(new THREE.HemisphereLight(0xffffff,0x8a7a6a,1.0)); const sv=new THREE.DirectionalLight(0xffffff,.35); sv.position.set(6,10,14); sc.add(sv);
  const tex=document.createElement('canvas'); tex.width=Math.round(OBIM*40); tex.height=Math.round(H*40); const tg=tex.getContext('2d');
  const ct=new THREE.CanvasTexture(tex); ct.anisotropy=4;
  const grupa=new THREE.Group(); sc.add(grupa);
  const bela=c=>new THREE.MeshLambertMaterial({color:c});
  grupa.add(new THREE.Mesh(new THREE.CylinderGeometry(R,R*.97,H,96,1,true),new THREE.MeshLambertMaterial({map:ct})));
  grupa.add(new THREE.Mesh(new THREE.CylinderGeometry(R*.94,R*.91,H*.98,64,1,true),new THREE.MeshLambertMaterial({color:0xf3f0ea,side:THREE.BackSide})));
  const dno=new THREE.Mesh(new THREE.CircleGeometry(R*.92,48),bela(0xece8e0)); dno.rotation.x=-Math.PI/2; dno.position.y=-H/2+.35; grupa.add(dno);
  const spolja=new THREE.Mesh(new THREE.CircleGeometry(R*.97,48),bela(0xe6e1d8)); spolja.rotation.x=Math.PI/2; spolja.position.y=-H/2; grupa.add(spolja);
  const prsten=new THREE.Mesh(new THREE.RingGeometry(R*.91,R*.97,48),new THREE.MeshLambertMaterial({color:0xe6e1d8,side:THREE.DoubleSide})); prsten.rotation.x=Math.PI/2; prsten.position.y=-H/2+.35; grupa.add(prsten);
  const obod=new THREE.Mesh(new THREE.TorusGeometry(R*.97,.16,12,96),bela(0xffffff)); obod.rotation.x=Math.PI/2; obod.position.y=H/2; grupa.add(obod);
  const drska=new THREE.Mesh(new THREE.TorusGeometry(H*.24,.45,16,48,Math.PI),bela(0xffffff));
  drska.rotation.z=-Math.PI/2; const dg=new THREE.Group(); dg.add(drska); dg.rotation.y=-Math.PI/2; dg.position.set(0,.3,R-.25); grupa.add(dg);
  S3.osvezi=()=>{       // papir je centriran naspram drške; visina papira i šolje se poravnaju po sredini
    tg.fillStyle='#fff'; tg.fillRect(0,0,tex.width,tex.height);
    const [W,Hp]=SP.papir, sx=(OBIM/2-W/20)*40;
    tg.drawImage(sPun,0,0,sPun.width,sPun.height,sx,(H-Hp/10)/2*40,W/10*40,Hp/10*40);
    ct.needsUpdate=true;
  };
  let rotY=Math.PI, rotX=.12, cilj=null, vuk=null;
  mesto.addEventListener('pointerdown',e=>{ if(e.target.closest('button')) return; vuk={x:e.clientX,y:e.clientY,ry:rotY,rx:rotX}; mesto.setPointerCapture(e.pointerId); cilj=null; });
  mesto.addEventListener('pointermove',e=>{ if(!vuk) return; rotY=vuk.ry+(e.clientX-vuk.x)*.012; rotX=Math.max(-1.2,Math.min(1.2,vuk.rx+(e.clientY-vuk.y)*.01)); });
  mesto.addEventListener('pointerup',()=>vuk=null);
  mesto.querySelectorAll('[data-u]').forEach(b=> b.onclick=()=>{ cilj=Math.PI+(+b.dataset.u)*Math.PI*.42; });
  S3.velicina=()=>{ const w=mesto.clientWidth,h=mesto.clientHeight; if(!w||!h) return; rend.setSize(w,h,false); cam.aspect=w/h; cam.updateProjectionMatrix(); };
  new ResizeObserver(S3.velicina).observe(mesto); S3.velicina();
  (function petlja(){ requestAnimationFrame(petlja); if(MODUL!=='solja') return;
    if(cilj!==null){ rotY+=(cilj-rotY)*.12; if(Math.abs(cilj-rotY)<.002) cilj=null; }
    grupa.rotation.y=rotY; grupa.rotation.x=rotX; rend.render(sc,cam); })();
  S3.osvezi();
}
new ResizeObserver(()=>sCrtaj()).observe(sScena);

/* ---------- štampa, PDF, biblioteka ---------- */
function sKopije(n){ n=Math.max(1,Math.min(50,Math.round(+n)||1)); $('#so-kop').value=n;
  $('#so-stampaj').textContent='Štampaj '+n+' '+(n%10===1&&n%100!==11?'list':(n%10>=2&&n%10<=4&&(n%100<12||n%100>14)?'lista':'listova')); }
$('#so-kop-manje').onclick=()=> sKopije(+$('#so-kop').value-1);
$('#so-kop-vise').onclick=()=> sKopije(+$('#so-kop').value+1);
$('#so-kop').onchange=()=> sKopije($('#so-kop').value);
$('#so-stampaj').onclick=async ()=>{
  if(!SP.dz.elementi.length){ poruka('Šolja je prazna.','Štampa'); return; }
  clearTimeout(tSolja);
  await fetch('/api/solja',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({dizajn:SP.dz})});
  const n=+$('#so-kop').value||1;
  if(!SP.stampac){ poruka('Nema štampača za šolje (Epson L8050). Izaberi ga u Podešavanja → Štampač za šolje.','Štampa'); return; }
  if(!SP.drajver){ poruka('Prvo u Podešavanja → Štampač za šolje klikni „Zapamti podešavanja drajvera…“ i izaberi preset Šolja A4.','Štampa'); return; }
  if(!await potvrdi('Štampaj '+n+' A4 '+(n===1?'list':'lista')+' na '+SP.stampac+'?','Štampa','Štampaj')) return;
  const b=$('#so-stampaj'); b.disabled=true; b.textContent='Šaljem…';
  let r; try{ r=await (await fetch('/api/solja/stampaj',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({kopija:n})})).json(); }catch(e){ r={ok:false,poruka:String(e)}; }
  b.disabled=false; sKopije(n);
  poruka(r.ok ? 'Poslato na štampač: '+n+' '+(n===1?'list':'lista')+'. Presa: 180 °C, 150 s.' : (r.poruka||'Štampa nije uspela.'),'Štampa');
};
$('#so-pdf').onclick=async ()=>{
  clearTimeout(tSolja);
  await fetch('/api/solja',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({dizajn:SP.dz})});
  const r=await (await fetch('/api/solja/pdf',{method:'POST'})).json();
  if(r.ok) window.open('/api/preuzmi/'+r.ime,'_blank'); else poruka(r.poruka||'PDF nije napravljen.');
};
$('#so-sacuvaj').onclick=async ()=>{
  if(!SP.dz.elementi.length) return;
  const n=await pitajNaziv('Šolja'); if(!n) return;
  clearTimeout(tSolja);
  await fetch('/api/solja',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({dizajn:SP.dz})});
  const r=await (await fetch('/api/solja/sacuvaj',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({naziv:n})})).json();
  if(r.ok) crtajDrvo(); else poruka(r.poruka||'Šolja nije sačuvana.');
};
async function sOtvori(put){
  const r=await (await fetch('/api/solja/otvori',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({put})})).json();
  if(!r.ok){ poruka(r.poruka||'Ne mogu da otvorim tu šolju.'); return; }
  await povuci(); crtajRed(); await ucitajSolju();
}

/* ---------- podešavanja: štampač za šolje ---------- */
async function sPodesavanja(){
  const st=STAMPAC && STAMPAC.ok ? STAMPAC.stampaci : [];
  puniSelect($('#so-izbor-stampaca'), st, SP.stampac||'', 'ime', 'ime');
  $('#so-drajver-stanje').textContent = SP.drajver ? 'zapamćeno' : 'nije zapamćeno';
}
$('#so-izbor-stampaca').onchange=async ()=>{
  const r=await (await fetch('/api/solja/stampac',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({stampac:$('#so-izbor-stampaca').value})})).json();
  SP.stampac=r.stampac; SP.drajver=r.drajver; sPodesavanja();
};
$('#so-drajver').onclick=async ()=>{
  const b=$('#so-drajver'); b.disabled=true;
  let r; try{ r=await (await fetch('/api/solja/drajver',{method:'POST'})).json(); }catch(e){ r={ok:false,poruka:String(e)}; }
  b.disabled=false;
  if(r.ok){ SP.drajver=r.drajver; SP.stampac=r.stampac; }
  else if(!r.otkazano) poruka(r.poruka||'Podešavanja nisu zapamćena.');
  sPodesavanja();
};
