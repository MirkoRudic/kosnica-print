/* ============================================ Šolja: papir za sublimaciju jedne šolje (SPEC §6)
   Od 1.8.1 isti editor kao Prelom (deo_prelom.js, PL.mod='solja'); ovde su samo kartice
   Strana i Tabak Šolje, 3D pogled, štampa na L8050 i podešavanja štampača za šolje.
   List za štampu crta server (solja.py). Ogledalo radi Epsonov preset zapamćen iz drajvera, ne app. */

/* ---------- kartica Strana: pozadina i sigurna zona ---------- */
function plStranaSolje(t){
  t.innerHTML='<section class="grupa"><span class="nalepnica">Pozadina</span>'+plBojice('poz', plBezPozadine(), true)+'</section>'
    +'<hr class="crta"><section class="grupa"><span class="nalepnica">Ivice (mm)</span><div class="dvoje">'
    +'<label class="polje"><span>Sigurna zona</span><input type="number" min="0" max="30" step="0.5" data-s="sigurno" value="'+PL.dok.sigurno+'"></label><span></span></div></section>';
}

/* ---------- kartica Tabak: 1-3 iste šolje na A4, po šablonu ---------- */
function plTabakSolje(t){
  const s=(PL.sol&&PL.sol.tabak)||PL.dok.sol, src=plSlicica({format:'jpeg', quality:.8, multiplier:Math.min(1, 420/(plW()*PL.zum))});
  let el='';
  for(let i=0;i<s.kom;i++) el+='<image href="'+src+'" x="0" y="'+(i*100)+'" width="210" height="100" preserveAspectRatio="none"/>';
  if(s.linije) for(let i=1;i<=s.kom;i++) if(i*100<297) el+='<line x1="0" x2="210" y1="'+(i*100)+'" y2="'+(i*100)+'" stroke="#999" stroke-width=".5"/>';
  t.innerHTML='<section class="grupa"><span class="nalepnica">A4</span>'
    +'<svg class="pl-tabak" viewBox="-4 -4 218 305"><rect width="210" height="297" fill="#fff" stroke="rgba(0,0,0,.25)" stroke-width=".5"/>'+el+'</svg>'
    +'<span class="nalepnica">Komada na tabaku</span><div class="izbor">'
    +[1,2,3].slice(0,PL.sol?PL.sol.maks:3).map(n=>'<button data-kom="'+n+'" class="'+(s.kom===n?'aktivan':'')+'">'+n+'</button>').join('')+'</div>'
    +'<label class="cek"><input type="checkbox" data-sol="linije" '+(s.linije?'checked':'')+'> Marke za sečenje</label></section>';
}
async function plSolTabak(x){   // 1.41.0: važi za sve pripreme i za korpu, ne samo za otvorenu
  const t=Object.assign({}, (PL.sol&&PL.sol.tabak)||PL.dok.sol, x);
  if(PL.sol) PL.sol.tabak=t; Object.assign(PL.dok.sol, x); plPanel();
  try{ const r=await JSONP('/api/solja/tabak', x); if(r.ok && PL.sol) PL.sol.tabak=r.tabak; }catch(e){}
  plSnimi();
}
function plKlikSolje(b){
  if(b.dataset.kom){ plSolTabak({kom:+b.dataset.kom}); return; }
  return plKlikStrane(b);
}
function plPoljeSolje(i){
  if(i.dataset.sol==='linije'){ plSolTabak({linije:i.checked}); }
}

/* ---------- 3D šolja (three.js, lokalno /static/three.min.js); vrti se mišem ---------- */
const S3={};
async function sKodek(W, FPS){   // H.264 preko WebCodecs, ako ga ovaj prozor ima (High, pa Main, pa Baseline)
  if(!window.VideoEncoder) return null;
  for(const codec of ['avc1.640028','avc1.4d0028','avc1.420028']){
    const k={codec, width:W, height:W, bitrate:5e6, framerate:FPS, avc:{format:'avc'}};
    try{ if((await VideoEncoder.isConfigSupported(k)).supported) return k; }catch(e){}
  }
  return null;
}
function sMmPapir(W, mm){     // milimetarski papir (boja mreže iz brend buka, kao .mm u dizajnu šolje)
  const c=document.createElement('canvas'); c.width=c.height=W; const g=c.getContext('2d');
  g.fillStyle='#FFFFFF'; g.fillRect(0,0,W,W);
  for(let i=0, x=0; x<=W; i++, x=i*mm){
    const cm=i%10===0, pola=i%5===0;
    g.fillStyle=cm ? 'rgba(217,165,140,.55)' : pola ? 'rgba(217,165,140,.32)' : 'rgba(217,165,140,.18)';
    const d=cm?1.5:1; g.fillRect(Math.round(x),0,d,W); g.fillRect(0,Math.round(x),W,d);
  }
  return c;
}
function sPotpis(W){          // dole desno: srce sa ožiljkom + „PROIZVEDENO U / RADIONICI OŽILJAK“ (Saira Stencil One, Grafit)
  const c=document.createElement('canvas'); c.width=c.height=W; const g=c.getContext('2d');
  const m=48, f='"Saira Stencil One", sans-serif';
  g.textAlign='right'; g.textBaseline='alphabetic'; g.fillStyle='#222221';
  g.font='38px '+f; g.fillText('RADIONICI OŽILJAK', W-m, W-m);
  const w2=g.measureText('RADIONICI OŽILJAK').width;
  g.font='18px '+f; if('letterSpacing' in g) g.letterSpacing='3px';
  g.fillText('PROIZVEDENO U', W-m, W-m-42);
  const p=new Path2D(document.querySelector('#i-srce-oziljak path').getAttribute('d'));
  g.save(); g.translate(W-m-w2-70, W-m-58); g.scale(2.6,2.6); g.fillStyle='#C10E1A'; g.fill(p,'evenodd'); g.restore();
  return c;
}
function sSolja3d(){
  if(S3.gotovo || MODUL!=='solja') { if(S3.velicina) S3.velicina(); if(S3.osvezi) S3.osvezi(); return; }
  if(!window.THREE){
    if(!S3.ucitava){ S3.ucitava=true; const sc=document.createElement('script'); sc.src='/static/three.min.js';
      sc.onload=()=>sSolja3d(); document.head.appendChild(sc); }
    return;
  }
  S3.gotovo=true;
  const mere=(PL.sol&&PL.sol.solja)||{precnik:82,visina:96};
  const PXC=80;   // px po cm teksture (oštro i na celom ekranu)
  const mesto=$('#solja3d'), R=mere.precnik/20, H=mere.visina/10, OBIM=2*Math.PI*R;   // cm
  const rend=new THREE.WebGLRenderer({antialias:true,alpha:true}); rend.setPixelRatio(devicePixelRatio); mesto.prepend(rend.domElement);
  const sc=new THREE.Scene(), cam=new THREE.PerspectiveCamera(30,1,.1,100); cam.position.set(0,4,33); cam.lookAt(0,-.3,0);
  sc.add(new THREE.HemisphereLight(0xffffff,0x8a7a6a,1.0)); const sv=new THREE.DirectionalLight(0xffffff,.35); sv.position.set(6,10,14); sc.add(sv);
  const tex=document.createElement('canvas'); tex.width=Math.round(OBIM*PXC); tex.height=Math.round(H*PXC); const tg=tex.getContext('2d');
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
    const ceka=!!plCv.isRendering, sl=plCv.toCanvasElement(Math.min(4, (210/10*PXC)/(plW()*PL.zum)));
    if(ceka) plCv.requestRenderAll();                // toCanvasElement otkaže zakazano crtanje platna
    tg.drawImage(sl,0,0,sl.width,sl.height,(OBIM/2-21/2)*PXC,(H-10)/2*PXC,21*PXC,10*PXC);
    ct.needsUpdate=true;
  };
  S3.zakazi=()=>{ if(S3.tajmer) return; S3.tajmer=setTimeout(()=>{ S3.tajmer=null; S3.osvezi(); },120); };
  let rotY=Math.PI, rotX=.12, cilj=null, ciljX=null, vuk=null;
  mesto.addEventListener('pointerdown',e=>{ if(e.target.closest('button')) return; vuk={x:e.clientX,y:e.clientY,ry:rotY,rx:rotX}; mesto.setPointerCapture(e.pointerId); cilj=null; ciljX=null; });
  mesto.addEventListener('pointermove',e=>{ if(!vuk) return; rotY=vuk.ry+(e.clientX-vuk.x)*.012; rotX=Math.max(-1.5,Math.min(1.5,vuk.rx+(e.clientY-vuk.y)*.01)); });
  mesto.addEventListener('pointerup',()=>vuk=null);
  const POGLED={spreda:[Math.PI,.12], pozadi:[0,.12], desno:[Math.PI/2,.12], levo:[Math.PI*1.5,.12], gore:[null,1.5], dole:[null,-1.5], kuca:[Math.PI-.55,.42]};   // početni: 3/4 pogled odozgo, kao u slajseru
  // kocka pogleda se i vuče mišem (okreće šolju); kratak klik bez pomeranja bira stranu
  $('#kocka').addEventListener('pointerdown', e=>{
    e.stopPropagation();
    const p0={x:e.clientX, y:e.clientY, ry:rotY, rx:rotX}; let pomeren=false;
    const mic=ev=>{ const dx=ev.clientX-p0.x, dy=ev.clientY-p0.y;
      if(!pomeren && Math.hypot(dx,dy)<4) return;
      pomeren=true; cilj=null; ciljX=null;
      rotY=p0.ry+dx*.02; rotX=Math.max(-1.5,Math.min(1.5,p0.rx+dy*.015)); };
    const kraj=ev=>{ window.removeEventListener('pointermove',mic); window.removeEventListener('pointerup',kraj);
      if(pomeren){ const zaustavi=c=>{ c.stopPropagation(); c.preventDefault(); window.removeEventListener('click',zaustavi,true); };
        window.addEventListener('click',zaustavi,true); setTimeout(()=>window.removeEventListener('click',zaustavi,true),0); } };
    window.addEventListener('pointermove',mic); window.addEventListener('pointerup',kraj);
  });
  mesto.querySelectorAll('[data-v]').forEach(b=> b.onclick=()=>{       // kocka pogleda: najkraćim putem do strane
    const [y,x]=POGLED[b.dataset.v];
    if(y!==null){ const d=((y-rotY)%(2*Math.PI)+3*Math.PI)%(2*Math.PI)-Math.PI; cilj=rotY+d; }
    ciljX=x; if(b.dataset.v==='kuca') dalj=33;
  });
  let dalj=33;
  const kocka=$('#kocka');
  const ceo=on=>{ mesto.classList.toggle('ceo', on);
    $('#solja3d-ceo use').setAttribute('href', on?'#i-umanji':'#i-ceo');
    $('#solja3d-ceo').dataset.savet = on ? 'Smanji (Esc)' : 'Uvećaj (Esc zatvara)';
    if(!on){ dalj=33; } S3.velicina(); };
  S3.ceo=ceo;
  $('#solja3d-ceo').onclick=()=> ceo(!mesto.classList.contains('ceo'));
  mesto.addEventListener('dblclick',e=>{ if(!e.target.closest('button')) ceo(!mesto.classList.contains('ceo')); });
  document.addEventListener('keydown',e=>{ if(e.key==='Escape' && mesto.classList.contains('ceo')){ e.preventDefault(); e.stopPropagation(); ceo(false); } }, true);
  mesto.addEventListener('wheel',e=>{ if(!mesto.classList.contains('ceo')) return; e.preventDefault();
    dalj=Math.max(16,Math.min(60,dalj*(e.deltaY>0?1.1:1/1.1))); }, {passive:false});
  S3.velicina=()=>{ const w=mesto.clientWidth,h=mesto.clientHeight; if(!w||!h) return; rend.setSize(w,h,false); cam.aspect=w/h; cam.updateProjectionMatrix(); };
  new ResizeObserver(S3.velicina).observe(mesto); S3.velicina();
  S3.video=async ()=>{
    /* 10 s, 1080×1080: kamera priđe šolji, pa je mirno obiđe (sve brže) i završi spreda; pozadina milimetarski papir,
       dole desno potpis po brend buku. Prvo se bira gde se čuva (ime = ime pripreme), pa se pravi video:
       WebCodecs kadar po kadar sa zamućenjem pokreta (6 podkadrova, zatvarač 180°) → MP4 (mp4-muxer);
       gde WebCodecs nema H.264, snima se uživo (MediaRecorder), bez zamućenja. */
    if(S3.snima) return;
    const W=1080, T=10000, FPS=30, b=$('#solja3d-video'), nap=$('#solja3d-napredak');
    const ime=((PL.dok && PL.dok.ime) || 'Šolja')+' - pregled';
    let od; try{ od=await JSONP('/api/solja/video/odrediste',{ime}); }catch(e){ od={ok:false}; }
    if(od.otkazano) return;
    const kljuc=od.ok ? od.kljuc : '';
    S3.osvezi();
    await plUcitajFont('Saira Stencil One');
    if(!window.Mp4Muxer) await plUcitajSkriptu('/static/mp4-muxer.js').catch(()=>{});
    const r2=new THREE.WebGLRenderer({antialias:true, alpha:true, preserveDrawingBuffer:true}); r2.setPixelRatio(1); r2.setSize(W,W,false);
    r2.setClearColor(0x000000, 0);
    const c2=new THREE.PerspectiveCamera(30,1,.1,100);
    const pozadina=sMmPapir(W, 6), potpis=sPotpis(W);
    const platno=()=>{ const c=document.createElement('canvas'); c.width=c.height=W; return [c, c.getContext('2d')]; };
    const [sklop, sx]=platno(), [pod, px]=platno();
    const staro={y:grupa.rotation.y, x:grupa.rotation.x};
    S3.snima=true; b.classList.add('snima'); b.disabled=true; nap.hidden=false; nap.textContent='Pravim video…';
    const glatko=x=> x<0?0:x>1?1:x*x*(3-2*x);
    // senka ispod šolje (samo za video): daje dubinu, šolja „stoji“ na podlozi
    const sk=document.createElement('canvas'); sk.width=sk.height=256; const sg=sk.getContext('2d');
    const gr=sg.createRadialGradient(128,128,0,128,128,128); gr.addColorStop(0,'rgba(60,45,30,.45)'); gr.addColorStop(.55,'rgba(60,45,30,.18)'); gr.addColorStop(1,'rgba(60,45,30,0)');
    sg.fillStyle=gr; sg.fillRect(0,0,256,256);
    const senka=new THREE.Mesh(new THREE.PlaneGeometry(R*4.2,R*4.2), new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(sk), transparent:true, depthWrite:false}));
    senka.rotation.x=-Math.PI/2; senka.position.y=-H/2-.02; sc.add(senka);
    const kadar=t=>{             // t 0..1 — mirna kamera u tri ose: prilaz, obilazak (2 kruga, sve brži), blago penjanje i spuštanje
      const pri=glatko(t/0.25), d=56-(56-35)*pri-2*Math.sin(Math.PI*t);
      const o=glatko((t-0.12)/0.88);
      const az=-4*Math.PI*o;                                             // završi spreda
      const el=(5 + 18*Math.sin(Math.PI*o) + 5*(1-pri))*Math.PI/180;
      c2.position.set(d*Math.cos(el)*Math.sin(az), d*Math.sin(el)+.3, d*Math.cos(el)*Math.cos(az));
      const nag=.03*Math.sin(Math.PI*o);
      c2.up.set(Math.sin(az)*nag, 1, Math.cos(az)*nag);
      c2.lookAt(.3*Math.sin(2*Math.PI*t), -.3+.3*Math.sin(Math.PI*o), 0);
      grupa.rotation.y=Math.PI; grupa.rotation.x=0;
      r2.render(sc,c2);
    };
    let blob=null, tip='video/mp4', greska=null;
    try{
      const kodek=await sKodek(W, FPS);
      if(kodek && window.Mp4Muxer){
        /* kadar po kadar: svaki je prosek 6 podkadrova u pola trajanja kadra (zamućenje pokreta) */
        const muxer=new Mp4Muxer.Muxer({target:new Mp4Muxer.ArrayBufferTarget(), video:{codec:'avc', width:W, height:W, frameRate:FPS}, fastStart:'in-memory'});
        const enc=new VideoEncoder({output:(c,m)=>muxer.addVideoChunk(c,m), error:e=>{ greska=e; }});
        enc.configure(kodek);
        const N=Math.round(T/1000*FPS), K=6, ZATVARAC=.5;
        for(let i=0;i<N && !greska;i++){
          for(let k=0;k<K;k++){
            kadar(Math.min(1,(i+ZATVARAC*(k/K-.5))/(N-1)));
            px.globalAlpha=1; px.drawImage(pozadina,0,0); px.drawImage(r2.domElement,0,0);
            sx.globalAlpha=1/(k+1); sx.drawImage(pod,0,0);
          }
          sx.globalAlpha=1; sx.drawImage(potpis,0,0);
          const f=new VideoFrame(sklop,{timestamp:Math.round(i*1e6/FPS), duration:Math.round(1e6/FPS)});
          enc.encode(f,{keyFrame:i%(FPS*2)===0}); f.close();
          if(i%5===0){ nap.textContent='Pravim video '+Math.round(i/N*100)+' %'; await new Promise(ok=>setTimeout(ok,0)); }
          while(enc.encodeQueueSize>8) await new Promise(ok=>setTimeout(ok,5));
        }
        await enc.flush(); enc.close();
        if(greska) throw greska;
        muxer.finalize();
        blob=new Blob([muxer.target.buffer],{type:'video/mp4'});
      } else {
        /* rezerva: snimanje uživo, bez zamućenja */
        const tipovi=['video/mp4;codecs=avc1.42E01E','video/mp4;codecs=avc1','video/mp4','video/webm;codecs=vp9','video/webm'];
        const t2=window.MediaRecorder && tipovi.find(t=> MediaRecorder.isTypeSupported(t));
        if(!t2) throw new Error('Ovaj prozor ne može da pravi video.');
        tip=t2.split(';')[0];
        const tok=sklop.captureStream(FPS), rec=new MediaRecorder(tok,{mimeType:t2, videoBitsPerSecond:6e6}), delovi=[];
        rec.ondataavailable=e=>{ if(e.data && e.data.size) delovi.push(e.data); };
        const kraj=new Promise(ok=> rec.onstop=ok);
        const crtaj=t=>{ kadar(t); sx.drawImage(pozadina,0,0); sx.drawImage(r2.domElement,0,0); sx.drawImage(potpis,0,0); };
        crtaj(0); rec.start(200);
        const t0=performance.now();
        await new Promise(ok=>{ (function k(){ const t=(performance.now()-t0)/T; crtaj(Math.min(1,t)); nap.textContent='Snimam video '+Math.round(Math.min(1,t)*100)+' %';
          if(t<1) requestAnimationFrame(k); else ok(); })(); });
        await new Promise(ok=> setTimeout(ok, 150)); rec.stop(); await kraj;
        tok.getTracks().forEach(x=>x.stop());
        blob=new Blob(delovi,{type:tip});
      }
    }catch(e){ greska=e; }
    r2.dispose(); sc.remove(senka);
    grupa.rotation.y=staro.y; grupa.rotation.x=staro.x; rotY=staro.y; rotX=staro.x;
    S3.snima=false; b.classList.remove('snima'); b.disabled=false; nap.hidden=true;
    if(!blob){ poruka('Video nije napravljen: '+(greska&&greska.message||greska||''),'Video'); return; }
    let r; try{ r=await (await fetch('/api/solja/video?k='+encodeURIComponent(kljuc),{method:'POST', headers:{'Content-Type':tip}, body:blob})).json(); }catch(e){ r={poruka:String(e)}; }
    const mb=(blob.size/1048576).toFixed(1).replace('.',',')+' MB';
    if(r && r.ok && r.put) poruka('Video je sačuvan ('+mb+'):\n'+r.put,'Video');
    else if(r && r.ok){ window.open('/api/preuzmi/'+encodeURIComponent(r.ime),'_blank');
      poruka('Video je sačuvan u fasciklu izlaz aplikacije ('+mb+'): '+r.ime+'\nPreuzimanje je pokrenuto.','Video'); }
    else poruka((r&&r.poruka)||'Video nije sačuvan.','Video');
  };
  $('#solja3d-video').onclick=()=> S3.video();
  (function petlja(){ requestAnimationFrame(petlja); if(MODUL!=='solja' || S3.snima) return;
    if(cilj!==null){ rotY+=(cilj-rotY)*.12; if(Math.abs(cilj-rotY)<.002) cilj=null; }
    if(ciljX!==null){ rotX+=(ciljX-rotX)*.12; if(Math.abs(ciljX-rotX)<.002) ciljX=null; }
    if(mesto.classList.contains('ceo')) kocka.style.transform='rotateX('+(-rotX)+'rad) rotateY('+(rotY-Math.PI)+'rad)';
    cam.position.set(0,4*dalj/33,dalj); cam.lookAt(0,-.3,0);
    grupa.rotation.y=rotY; grupa.rotation.x=rotX; rend.render(sc,cam); })();
  S3.osvezi();
}

/* ---------- podešavanja: štampač za šolje ---------- */
async function sPodesavanja(){
  if(!PL.sol || PL.sol.kalibracija==null){ try{ const r=await (await fetch('/api/solja')).json(); PL.sol={stampac:r.stampac, drajver:r.drajver, opis:r.drajver_opis, korekcija:r.korekcija_sive!==false, solja:r.solja, maks:r.maks_kom, kalibracija:r.kalibracija, tabak:r.tabak}; }catch(e){ return; } }
  $('#so-kal-faktor').value=(PL.sol.kalibracija/100).toFixed(4)+'  ('+(+PL.sol.kalibracija).toFixed(2)+' %)';
  const st=STAMPAC && STAMPAC.ok ? STAMPAC.stampaci : [];
  puniSelect($('#so-izbor-stampaca'), st, PL.sol.stampac||'', 'ime', 'ime');
  $('#so-korekcija').checked = PL.sol.korekcija!==false;
  $('#so-korekcija').onchange = async e=>{ const r=await JSONP('/api/solja/korekcija',{ukljuceno:e.target.checked}); if(r.ok) PL.sol.korekcija=r.korekcija_sive; };
  const op=PL.sol.opis;   // 1.33.4: ono što je bitno, bez otvaranja Epsonovog prozora
  $('#so-drajver-stanje').textContent = !PL.sol.drajver ? 'nije zapamćeno'
    : 'zapamćeno'+(op ? (op.a4 ? ' · A4' : ' · papir NIJE A4')+(op.privatno ? '' : ' · bez ogledala i boja') : '');
}
$('#so-izbor-stampaca').onchange=async ()=>{
  const r=await (await fetch('/api/solja/stampac',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({stampac:$('#so-izbor-stampaca').value})})).json();
  PL.sol.stampac=r.stampac; PL.sol.drajver=r.drajver; PL.sol.opis=r.drajver_opis; sPodesavanja();
};
$('#so-drajver').onclick=async ()=>{
  const b=$('#so-drajver'); b.disabled=true;
  let r; try{ r=await (await fetch('/api/solja/drajver',{method:'POST'})).json(); }catch(e){ r={ok:false,poruka:String(e)}; }
  b.disabled=false;
  if(r.ok){ PL.sol.drajver=r.drajver; PL.sol.opis=r.drajver_opis; PL.sol.stampac=r.stampac; }
  else if(!r.otkazano) poruka(r.poruka||'Podešavanja nisu zapamćena.');
  sPodesavanja();
};

$('#so-kontrolni').onclick=async ()=>{
  const b=$('#so-kontrolni'); b.disabled=true; b.textContent='Šaljem…';
  let r; try{ r=await JSONP('/api/solja/kontrolni',{}); }catch(e){ r={ok:false, poruka:String(e)}; }
  b.disabled=false; b.textContent='Odštampaj kontrolni list';
  $('#so-kal-poruka').textContent = r.ok ? 'Kontrolni list je poslat. Izmeri razmak između linija.' : (r.poruka||'Nije uspelo.');
};
$('#so-kal-upisi').onclick=async ()=>{
  const r=await JSONP('/api/solja/kalibracija',{izmereno:+$('#so-kal').value});
  if(!r.ok){ poruka(r.poruka||'Mera nije upisana.','Kalibracija'); return; }
  PL.sol.kalibracija=r.kalibracija; $('#so-kal').value=100; sPodesavanja();
};
