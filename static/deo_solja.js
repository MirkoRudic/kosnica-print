/* ============================================ Šolja: papir za sublimaciju jedne šolje (SPEC §6)
   Od 1.8.1 isti editor kao Prelom (deo_prelom.js, PL.mod='solja'); ovde su samo kartice
   Strana i Tabak Šolje, 3D pogled, štampa na L8050 i podešavanja štampača za šolje.
   List za štampu crta server (solja.py). Ogledalo radi Epsonov preset zapamćen iz drajvera, ne app. */

/* ---------- kartica Strana: pozadina i sigurna zona ---------- */
function plStranaSolje(t){
  t.innerHTML='<section class="grupa"><span class="nalepnica">Pozadina</span>'+plBojice('poz', plCv.backgroundColor)+'</section>'
    +'<hr class="crta"><label class="cek"><input type="checkbox" data-s="vodice" '+(PL.dok.vodice?'checked':'')+'> Sigurna zona 1 cm od ivice</label>';
}

/* ---------- kartica Tabak: 1-3 iste šolje na A4, po šablonu ---------- */
function plTabakSolje(t){
  const s=PL.dok.sol, src=plSlicica({format:'jpeg', quality:.8, multiplier:Math.min(1, 420/(plW()*PL.zum))});
  let el='';
  for(let i=0;i<s.kom;i++) el+='<image href="'+src+'" x="0" y="'+(i*100)+'" width="210" height="100" preserveAspectRatio="none"/>';
  if(s.linije) for(let i=1;i<=s.kom;i++) if(i*100<297) el+='<line x1="0" x2="210" y1="'+(i*100)+'" y2="'+(i*100)+'" stroke="#999" stroke-width=".5"/>';
  t.innerHTML='<section class="grupa"><span class="nalepnica">A4</span>'
    +'<svg class="pl-tabak" viewBox="-4 -4 218 305"><rect width="210" height="297" fill="#fff" stroke="rgba(0,0,0,.25)" stroke-width=".5"/>'+el+'</svg>'
    +'<span class="nalepnica">Komada na listu</span><div class="izbor">'
    +[1,2,3].slice(0,PL.sol?PL.sol.maks:3).map(n=>'<button data-kom="'+n+'" class="'+(s.kom===n?'aktivan':'')+'">'+n+'</button>').join('')+'</div>'
    +'<label class="cek"><input type="checkbox" data-sol="linije" '+(s.linije?'checked':'')+'> Linije za sečenje</label></section>'
    +'<hr class="crta"><button class="sporedno" id="pl-pdf">Napravi PDF umesto štampe</button>';
}
function plKlikSolje(b){
  if(b.dataset.kom){ PL.dok.sol.kom=+b.dataset.kom; plSnimi(); plPanel(); return; }
  return plKlikStrane(b);
}
function plPoljeSolje(i){
  if(i.dataset.sol==='linije'){ PL.dok.sol.linije=i.checked; plSnimi(); plPanel(); }
}

/* ---------- 3D šolja (three.js, lokalno /static/three.min.js); vrti se mišem ---------- */
const S3={};
function sSolja3d(){
  if(S3.gotovo || MODUL!=='solja') { if(S3.velicina) S3.velicina(); if(S3.osvezi) S3.osvezi(); return; }
  if(!window.THREE){
    if(!S3.ucitava){ S3.ucitava=true; const sc=document.createElement('script'); sc.src='/static/three.min.js';
      sc.onload=()=>sSolja3d(); document.head.appendChild(sc); }
    return;
  }
  S3.gotovo=true;
  const mere=(PL.sol&&PL.sol.solja)||{precnik:82,visina:96};
  const mesto=$('#solja3d'), R=mere.precnik/20, H=mere.visina/10, OBIM=2*Math.PI*R;   // cm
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
    if(!plCv || !plSol()) return;
    tg.fillStyle='#fff'; tg.fillRect(0,0,tex.width,tex.height);
    const ceka=!!plCv.isRendering, sl=plCv.toCanvasElement(Math.min(2, (210/10*40)/(plW()*PL.zum)));
    if(ceka) plCv.requestRenderAll();                // toCanvasElement otkaže zakazano crtanje platna
    tg.drawImage(sl,0,0,sl.width,sl.height,(OBIM/2-21/2)*40,(H-10)/2*40,21*40,10*40);
    ct.needsUpdate=true;
  };
  S3.zakazi=()=>{ if(S3.tajmer) return; S3.tajmer=setTimeout(()=>{ S3.tajmer=null; S3.osvezi(); },120); };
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

/* ---------- štampa na L8050 ---------- */
async function sStampaj(){
  if(!plCv.getObjects().length){ poruka('Šolja je prazna.','Štampa'); return; }
  plSnimi(false); await plSnimi(true);
  const n=+$('#pl-kop').value||1, st=PL.sol||{};
  if(!st.stampac){ poruka('Nema štampača za šolje (Epson L8050). Izaberi ga u Podešavanja → Šolja → Štampač za šolje.','Štampa'); return; }
  if(!st.drajver){ poruka('Prvo u Podešavanja → Šolja → Štampač za šolje klikni „Zapamti podešavanja drajvera…“ i izaberi preset Šolja A4.','Štampa'); return; }
  if(!await potvrdi('Štampaj '+n+' A4 '+(n===1?'list':'lista')+' na '+st.stampac+'?','Štampa','Štampaj')) return;
  const b=$('#pl-stampaj'); b.disabled=true; b.textContent='Šaljem…';
  let r; try{ r=await (await fetch('/api/solja/stampaj',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({kopija:n})})).json(); }catch(e){ r={ok:false,poruka:String(e)}; }
  b.disabled=false; plKopije(n);
  poruka(r.ok ? 'Poslato na štampač: '+n+' '+(n===1?'list':'lista')+'. Presa: 180 °C, 150 s.' : (r.poruka||'Štampa nije uspela.'),'Štampa');
}

/* ---------- podešavanja: štampač za šolje ---------- */
async function sPodesavanja(){
  if(!PL.sol){ try{ const r=await (await fetch('/api/solja')).json(); PL.sol={stampac:r.stampac, drajver:r.drajver, solja:r.solja, maks:r.maks_kom}; }catch(e){ return; } }
  const st=STAMPAC && STAMPAC.ok ? STAMPAC.stampaci : [];
  puniSelect($('#so-izbor-stampaca'), st, PL.sol.stampac||'', 'ime', 'ime');
  $('#so-drajver-stanje').textContent = PL.sol.drajver ? 'zapamćeno' : 'nije zapamćeno';
}
$('#so-izbor-stampaca').onchange=async ()=>{
  const r=await (await fetch('/api/solja/stampac',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({stampac:$('#so-izbor-stampaca').value})})).json();
  PL.sol.stampac=r.stampac; PL.sol.drajver=r.drajver; sPodesavanja();
};
$('#so-drajver').onclick=async ()=>{
  const b=$('#so-drajver'); b.disabled=true;
  let r; try{ r=await (await fetch('/api/solja/drajver',{method:'POST'})).json(); }catch(e){ r={ok:false,poruka:String(e)}; }
  b.disabled=false;
  if(r.ok){ PL.sol.drajver=r.drajver; PL.sol.stampac=r.stampac; }
  else if(!r.otkazano) poruka(r.poruka||'Podešavanja nisu zapamćena.');
  sPodesavanja();
};
