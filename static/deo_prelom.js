/* ============================================ Editor: Prelom (SPEC §7) i Šolja (SPEC §6)
   Fabric.js samo crta i pamti scenu; PDF i štampu pravi server (prelom.py, solja.py) iz scene u mm.
   Id-jevi počinju sa pl-. Platno je komad SA napustom, K px po mm. Šolja = isti editor,
   format 210 × 100 bez napusta i poleđine, svoj Tabak i 3D pogled. */
const PL={mod:null, api:'/api/prelom', dok:null, sol:null, formati:[], papiri:[], fontovi:[], strana:'lice', tab:'strana', zum:1, uklopljeno:true,
          undo:{}, redo:{}, izm:{}, stanje:null, menja:-1, pre:null, ucitava:false, upozorenja:[]};
const PL_K=4, PL_PT=0.3528*PL_K;                 // px po mm; px po tački (pt)
const PL_PROPS=['sid','ime','fil','brojac','zakljucan','senka'];
/* zaključan element: čuva se samo `zakljucan`; lock* se postavljaju pri učitavanju (plPrimeniZakljucano).
   Ne čuvati lock*: Fabric ih privremeno uključi dok se kuca u tekst, pa bi tekst ostao zaključan posle ponovnog otvaranja (1.14.3). */
const PL_ZAKLJUCAJ=da=>({lockMovementX:da, lockMovementY:da, lockScalingX:da, lockScalingY:da, lockRotation:da, hasControls:!da});
function plPrimeniZakljucano(){ plCv.getObjects().forEach(o=>{ o.set(PL_ZAKLJUCAJ(!!o.zakljucan)); if(o.senka) plPrimeniSenku(o); }); }
const PL_SENKA={boja:'#000000', prov:.4, x:1.5, y:1.5, zam:2};   // mm; pomak po strani (ne okreće se sa elementom)
function plPrimeniSenku(o){
  /* senka je u mm (o.senka); Fabric je crta u jedinicama platna, nezavisno od razmere elementa — isto kao server (prelom._senka) */
  const s=o.senka;
  if(!s){ o.set('shadow', null); return; }
  const h=s.boja||'#000000', r=parseInt(h.slice(1,3),16), g=parseInt(h.slice(3,5),16), b=parseInt(h.slice(5,7),16);
  o.set('shadow', new fabric.Shadow({color:'rgba('+r+','+g+','+b+','+(s.prov??.4)+')', blur:(s.zam||0)*PL_K,
    offsetX:(s.x||0)*PL_K, offsetY:(s.y||0)*PL_K, nonScaling:true, affectStroke:true}));
}
const PL_BOJE=PALETA;          // ista paleta kao u Ramiću i Printeru
const PL_FONT='IBM Plex Sans';
let plCv=null, tPrelom=null;

function plUcitajSkriptu(src){
  return new Promise((ok,ne)=>{ const s=document.createElement('script'); s.src=src; s.onload=ok; s.onerror=ne; document.head.appendChild(s); });
}
const plN=()=>PL.dok.napust, plW=()=>(PL.dok.format.w+2*plN())*PL_K, plH=()=>(PL.dok.format.h+2*plN())*PL_K;

/* ---------- fontovi: isti TTF kao u PDF-u ---------- */
const PL_UCITANI={};
function plFontInfo(ime){ return PL.fontovi.find(f=>f.ime===ime); }
async function plUcitajFont(ime){
  if(!ime || PL_UCITANI[ime]) return PL_UCITANI[ime];
  const f=plFontInfo(ime); if(!f) return;
  PL_UCITANI[ime]=Promise.all(f.stilovi.map(async s=>{
    try{
      const ff=new FontFace(ime,'url(/api/prelom/font?ime='+encodeURIComponent(ime)+'&s='+s+')',
        {weight:s.includes('b')?'bold':'normal', style:s.includes('i')?'italic':'normal'});
      document.fonts.add(await ff.load());
    }catch(e){}
  })).then(()=>{ if(window.fabric) fabric.util.clearFabricFontCache(ime); });
  return PL_UCITANI[ime];
}
function plFontoviIz(json){
  const s=new Set(), st=v=>{ if(v && v.fontFamily) s.add(v.fontFamily); };
  (json&&json.objects||[]).forEach(o=>{ if(o.fontFamily) s.add(o.fontFamily);
    if(Array.isArray(o.styles)) o.styles.forEach(x=> st(x.style));                       // Fabric 5.3: [{start,end,style}]
    else if(o.styles) Object.values(o.styles).forEach(red=> Object.values(red||{}).forEach(st)); });
  return [...s];
}

/* ---------- ulaz u modul ---------- */
const plSol=()=>PL.mod==='solja';
const plKljuc=()=>PL.mod+':'+PL.strana;
async function ucitajEditor(mod){
  if(plCv && PL.mod && PL.dok && !PL.prelaz){ plSnimi(false); await plSnimi(true); }
  /* prelaz između Preloma i Šolje: platno se odmah prazni i ništa se ne snima dok se novi dokument ne učita,
     inače zakasnelo snimanje (slika, font, panel) upiše sadržaj jednog dela u dokument drugog */
  const zeton=PL.zeton=(PL.zeton||0)+1;
  PL.prelaz=true; clearTimeout(tPrelom);
  if(plCv){ PL.ucitava=true; plCv.discardActiveObject(); plCv.clear(); PL.ucitava=false; }
  PL.mod=mod; PL.api=mod==='solja'?'/api/solja':'/api/prelom';
  try{
    if(!window.fabric) await plUcitajSkriptu('/static/fabric.min.js');
    const r=await (await fetch(PL.api)).json();
    PL.dok=r.dok; PL.fontovi=r.fontovi;
    if(r.formati){ PL.formati=r.formati; PL.papiri=r.papiri; }
    if(mod==='solja') PL.sol={stampac:r.stampac, drajver:r.drajver, solja:r.solja, maks:r.maks_kom, kalibracija:r.kalibracija, tabak:r.tabak};
  }catch(e){ PL.prelaz=false; poruka('Editor nije učitan: '+e, mod==='solja'?'Šolja':'Prelom'); return; }
  if(zeton!==PL.zeton) return;                     // u međuvremenu je izabran drugi deo
  if(!plCv) plNapraviPlatno();
  $('#pl-strane').hidden=plSol(); $('#solja3d').hidden=!plSol();
  if(plSol()) PL.strana='lice';
  PL.menja=-1; $('#pl-kop').value = PL.dok.tabak.kolicina||1;
  await plUcitajFont(PL_FONT);
  await plPostaviStranu(PL.strana, true);
  if(zeton!==PL.zeton) return;
  PL.prelaz=false;
  if(PL.dok.stari) await plIzStarog(PL.dok.stari);
  if(plSol()) sSolja3d();
}
async function plIzStarog(stari){
  /* šolja iz 1.7.0: elementi (centar, mm) postaju elementi editora */
  PL.ucitava=true;
  for(const e of stari){
    if(e.t==='slika' && e.sid){
      const im=await new Promise(ok=> fabric.Image.fromURL('/api/solja/slika/'+e.sid+'?w=1600', ok));
      if(!im || !im.width) continue;
      im.set({left:e.x*PL_K, top:e.y*PL_K, originX:'center', originY:'center', angle:e.r||0,
              scaleX:(e.w||50)*PL_K/im.width, scaleY:(e.h||50)*PL_K/im.height, sid:e.sid, ime:e.ime});
      plCv.add(im);
    } else if(e.t==='tekst' && e.tekst){
      await plUcitajFont(e.font);
      plCv.add(new fabric.Textbox(e.tekst,{left:e.x*PL_K, top:e.y*PL_K, originX:'center', originY:'center', angle:e.r||0,
        width:210*PL_K, fontFamily:plFontInfo(e.font)?e.font:PL_FONT, fontSize:(e.vis||10)*PL_K, fill:e.boja||'#000000', textAlign:'center'}));
    }
  }
  delete PL.dok.stari; PL.ucitava=false; plZabelezi(); plSnimi(true); plDugmad();
}
/* Windowsov I-kursor (tekst) se crta obrnutim bojama i ume da nestane preko platna u WebView2 (Mirko: kursor nestaje
   desno od rama dok se kuca). Fabric pri kucanju stavlja „text“ na celo platno; ovde je svoj kursor, crn sa belom ivicom. */
const PL_KURSOR_TEKST='url("data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="24">'
  +'<path d="M5 3h6M8 3v18M5 21h6" stroke="#fff" stroke-width="4" stroke-linecap="round" fill="none"/>'
  +'<path d="M5 3h6M8 3v18M5 21h6" stroke="#111" stroke-width="1.6" stroke-linecap="round" fill="none"/></svg>')+'") 8 12, text';
function plKursorTeksta(){            // poziva se kad je Fabric učitan (plNapraviPlatno)
  if(fabric.IText.prototype.__kpKursor) return; fabric.IText.prototype.__kpKursor=true;
  const izvorni=fabric.IText.prototype._setEditingProps;
  fabric.IText.prototype._setEditingProps=function(){
    izvorni.call(this);
    this.hoverCursor=PL_KURSOR_TEKST;
    if(this.canvas){ this.canvas.defaultCursor=this.canvas.moveCursor=PL_KURSOR_TEKST; this.canvas.setCursor(PL_KURSOR_TEKST); }
  };
}
function plNapraviPlatno(){
  plKursorTeksta();
  fabric.Object.prototype.set({borderColor:BOJA_IZBORA, cornerColor:'#fff', cornerStrokeColor:BOJA_IZBORA,
    cornerStyle:'circle', cornerSize:9, transparentCorners:false, borderScaleFactor:1.2,
    snapAngle:90, snapThreshold:3});          // rotacija: mali magnet na 0, ±90, 180
  plCv=new fabric.Canvas('pl-platno',{preserveObjectStacking:true, selection:true});
  plCv.on('after:render', plVodice);
  ['selection:created','selection:updated','selection:cleared','text:editing:entered','text:editing:exited'].forEach(ev=> plCv.on(ev, ()=> plTekstTraka()));
  plCv.on('text:selection:changed', ()=>{ clearTimeout(PL.tTraka); PL.tTraka=setTimeout(plTekstTraka, 80); });
  plCv.on('after:render', e=>{ if(e && e.ctx && e.ctx!==plCv.getContext()) return;   // okvir izabranog i van strane (1.26.1)
    if(!PL.tOkvir) PL.tOkvir=requestAnimationFrame(()=>{ PL.tOkvir=0; plLenjir(); }); });
  ['object:modified','object:added','object:removed'].forEach(ev=> plCv.on(ev, ()=>{ if(!PL.ucitava) plZabelezi(); }));
  ['selection:created','selection:updated'].forEach(ev=> plCv.on(ev, ()=>{ plBojaDugme();
    if(PL.tab==='boja' && plSlikaIz()) plPanel(); else if(PL.tab!=='element') plTab('element'); else plPanel(); }));
  plCv.on('selection:cleared', ()=>{ plBojaDugme(); if(PL.tab==='boja' || PL.tab==='element') plTab('strana'); });
  plCv.on('object:moving', plMagnet);
  plCv.on('mouse:up', ()=>{ if(PL.vod || PL.ugao){ PL.vod=null; PL.ugao=null; plCv.requestRenderAll(); } });
  plCv.on('object:rotating', e=>{ const a=((e.target.angle%360)+360)%360;
    PL.ugao={st:Math.round((a>180?a-360:a)*10)/10, x:e.pointer.x, y:e.pointer.y}; });
  plCv.on('after:render', plCrteSredine); plCv.on('after:render', plUgao);
  plCv.on('object:moving', plPanelPolja); plCv.on('object:scaling', plPanelPolja); plCv.on('object:rotating', plPanelPolja);
  plCv.on('after:render', e=>{ if(plSol() && e && e.ctx===plCv.getContext() && S3.osvezi) S3.zakazi(); });
  plCv.on('text:selection:changed', e=>{ const o=e.target; if(o.selectionStart<o.selectionEnd){ PL.selTekst={o, a:o.selectionStart, b:o.selectionEnd}; clearTimeout(window.__pls2); window.__pls2=setTimeout(()=>{ if(PL.tab==='element') plPanel(); },150); } else if(PL.selTekst && PL.selTekst.o===o){ PL.selTekst=null; } });
  plCv.on('selection:cleared', ()=>{ PL.selTekst=null; if(PL.krop) plKropKraj(true); });
  plCv.on('text:changed', ()=>{ clearTimeout(window.__plt); window.__plt=setTimeout(plZabelezi,500); });
  new ResizeObserver(()=>{ if(!['prelom','solja'].includes(MODUL)) return;
    if(PL.uklopljeno && !PL.bezUklapanja) plUklopi(); else plLenjir();      // traka za tekst ne menja zum (1.30.2)
    PL.bezUklapanja=false; }).observe($('#pl-povrs'));
}

/* ---------- strana i čuvanje ---------- */
function plSlicica(o){
  /* Fabricov toDataURL otkaže zakazano crtanje platna (cancelRequestedRender): vrati ga ako je čekalo */
  const ceka=!!plCv.isRendering, url=plCv.toDataURL(o);
  if(ceka) plCv.requestRenderAll();
  return url;
}
function plPrazna(){ return {version:fabric.version, objects:[], background:PL.dok.strane[PL.strana].scena.pozadina||'#FFFFFF'}; }
async function plPostaviStranu(s, prvi){
  if(!prvi) plSnimi(false);
  PL.strana=s;
  $$('#pl-strane button').forEach(b=>b.classList.toggle('aktivan', b.dataset.s===s));
  const json=PL.dok.strane[s].fabric || plPrazna();
  await Promise.all(plFontoviIz(json).map(plUcitajFont));
  PL.ucitava=true;
  plCv.setDimensions({width:plW(), height:plH()});
  await new Promise(ok=> plCv.loadFromJSON(json, ok));
  plPrimeniZakljucano(); plUskladiSlike();
  plCv.getObjects().forEach(o=>{ if(o.initDimensions) o.initDimensions(); o.setCoords(); });
  PL.ucitava=false; PL.stanje=JSON.stringify(plCv.toJSON(PL_PROPS));
  PL.undo[plKljuc()]=PL.undo[plKljuc()]||[]; PL.redo[plKljuc()]=PL.redo[plKljuc()]||[];
  plUklopi(); plPanel(); plDugmad(); plOpis();
}
function plOpis(){   // traka iznad platna, kao u Ramiću i Printeru: ime pripreme levo, mera desno
  const f=PL.dok.format;
  const el=$('#ime-fajla'), x=PL.menja>=0 ? KORPA[PL.menja] : null;   // 1.31.6: uvek se vidi šta je otvoreno
  el.textContent = x ? 'Iz korpe: '+nazivStavke(x) : PL.dok.ime ? PL.dok.ime+(PL.izm[PL.mod]?' •':'') : 'Nova priprema · nije sačuvana';
  el.classList.toggle('nesacuvano', !x && !PL.dok.ime);
  if(typeof tabCrtaj==='function') tabCrtaj();
  $('#opis-lista').textContent= plSol() ? '210 × 100 mm' : f.ime+' · '+f.w+' × '+f.h+' mm'+(PL.dok.napust?' · napust '+plBr(PL.dok.napust)+' mm':'');
}
function plDeloviReda(o, i){
  /* red teksta u delove: svaka reč i svaka promena stila posebno, sa x koji je izmerio Fabric
     (pa server ne meri ništa: isto poravnanje, i obostrano, isti mešani fontovi i veličine) */
  if(o._textLines && o._textLines[i] && !(o.__charBounds && o.__charBounds[i])){ if(!o.__charBounds) o.__charBounds=[]; o.measureLine(i); }   // 1.32.2: mere slova još nisu izračunate (tekst nije nacrtan) -> bez ovoga delova nema i PDF dobije osnovni font
  const l=o._textLines[i], gr=o.__charBounds && o.__charBounds[i]; if(!l || !gr) return [];
  const lev=-o.width/2+o._getLineLeftOffset(i), out=[]; let d=null, kljuc='';
  for(let j=0;j<l.length;j++){
    const ch=l[j];
    if(/\s/.test(ch)){ d=null; continue; }
    const s=o.getCompleteStyleDeclaration(i,j), k=[s.fontFamily,s.fontWeight,s.fontStyle,s.fontSize,s.fill,!!s.underline,!!s.linethrough].join('|');
    if(!d || k!==kljuc){ d={t:'', x:lev+gr[j].left, font:s.fontFamily, b:s.fontWeight==='bold', i:s.fontStyle==='italic', vel:s.fontSize, boja:s.fill,
      u:!!s.underline, s:!!s.linethrough};
      out.push(d); kljuc=k; }
    d.t+=ch;
  }
  return out;
}
function plIzvoz(){
  /* scena u mm za server: centar, ugao, razmera (mm po lokalnoj jedinici) i lokalni oblik */
  return {pozadina:plCv.backgroundColor||'#FFFFFF', objekti:plCv.getObjects().filter(o=>o.visible!==false).map(o=>{
    const c=o.getCenterPoint(), b={cx:c.x/PL_K, cy:c.y/PL_K, ugao:o.angle||0,
      sx:o.scaleX/PL_K*(o.flipX?-1:1), sy:o.scaleY/PL_K*(o.flipY?-1:1), prov:o.opacity??1, senka:o.senka||null};
    const potez={potez:o.stroke||null, sw:o.stroke?o.strokeWidth:0};
    if(o.type==='rect') return {...b, t:'pravougaonik', w:o.width, h:o.height, rx:o.rx||0, boja:o.fill, ...potez};
    if(o.type==='circle') return {...b, t:'krug', r:o.radius, boja:o.fill, ...potez};
    if(o.type==='line'){ const p=o.calcLinePoints(); return {...b, t:'linija', x1:p.x1, y1:p.y1, x2:p.x2, y2:p.y2, potez:o.stroke, sw:o.strokeWidth}; }
    if(o.type==='image'){ const el=plElDim(o), kr=(o.cropX||o.cropY||o.width<el.w-.5||o.height<el.h-.5)
        ? {x:(o.cropX||0)/el.w, y:(o.cropY||0)/el.h, w:o.width/el.w, h:o.height/el.h} : null;
      return {...b, t:'slika', w:o.width, h:o.height, sid:o.sid, ime:o.ime, filteri:o.fil||null, krop:kr}; }
    if(o.type==='textbox'){
      let y=-o.height/2; const redovi=o._textLines.map((l,i)=>{ const H=o.getHeightOfLine(i);
        const r={t:l.join(''), y:y+H/o.lineHeight*(1-o._fontSizeFraction), delovi:plDeloviReda(o,i)}; y+=H; return r; });
      return {...b, t:'tekst', w:o.width, h:o.height, font:o.fontFamily, b:o.fontWeight==='bold', i:o.fontStyle==='italic', u:!!o.underline, s:!!o.linethrough,
              vel:o.fontSize, boja:o.fill, poravnanje:o.textAlign, razmak:(o.charSpacing||0)/1000*o.fontSize, redovi};
    }
    return null;
  }).filter(Boolean)};
}
function plSnimi(odmah){
  if(!plCv || !PL.dok || PL.prelaz) return Promise.resolve();
  PL.dok.strane[PL.strana]={fabric:plCv.toJSON(PL_PROPS), scena:plIzvoz()};
  if(PL.menja>=0) return Promise.resolve();      // menja se stavka iz korpe: tekuća priprema na serveru ostaje
  clearTimeout(tPrelom);
  const api=PL.api, telo=JSON.stringify({dok:PL.dok});           // modul se može promeniti pre slanja
  const posalji=()=> fetch(api,{method:'POST',headers:{'Content-Type':'application/json'},body:telo});
  if(odmah) return posalji();
  tPrelom=setTimeout(posalji, 400);
}

/* ---------- poništi / ponovi (UI17: Prelom je editor) ---------- */
function plZabelezi(){
  if(PL.krop || PL.prelaz) return;                      // usred isecanja: beleži se tek kad se primeni
  const s=JSON.stringify(plCv.toJSON(PL_PROPS));
  if(s===PL.stanje) return;
  const u=PL.undo[plKljuc()]; u.push(PL.stanje); if(u.length>60) u.shift();
  PL.redo[plKljuc()]=[]; PL.stanje=s;
  if(PL.menja<0) PL.izm[PL.mod]=true;
  plSnimi(); plDugmad(); plPanel();
}
async function plVrati(iz, u){
  const st=PL[iz][plKljuc()]; if(!st.length) return;
  PL[u][plKljuc()].push(PL.stanje); PL.stanje=st.pop();
  PL.ucitava=true;
  await new Promise(ok=> plCv.loadFromJSON(JSON.parse(PL.stanje), ok));
  plPrimeniZakljucano(); plUskladiSlike();
  PL.ucitava=false; plCv.requestRenderAll(); plSnimi(); plDugmad(); plPanel();
}
function plDugmad(){
  plOpis();
  $('#pl-undo').disabled=!(PL.undo[plKljuc()]||[]).length; $('#pl-redo').disabled=!(PL.redo[plKljuc()]||[]).length;
  const druga=PL.strana==='lice'?'ledja':'lice', prazno=!plCv.getObjects().length && !(PL.dok.strane[druga].scena.objekti||[]).length;
  $('#pl-sacuvaj').disabled=prazno; $('#pl-sacuvaj-ik').disabled=$('#pl-sacuvaj').disabled; $('#pl-sacuvaj-kao-ik').disabled=$('#pl-sacuvaj').disabled; $('#pl-korpa').disabled=prazno;   // kao u Ramiću i Printeru
  $('#pl-stampaj').disabled=(prazno && !KORPA.length);   // 1.31.3: štampa i dok je otvorena stavka iz korpe
}
function plImaSadrzaj(){
  const druga=PL.strana==='lice'?'ledja':'lice';
  return !!(plCv.getObjects().length || (PL.dok.strane[druga].scena.objekti||[]).length);
}
$('#pl-undo').onclick=()=>plVrati('undo','redo'); $('#pl-redo').onclick=()=>plVrati('redo','undo');

/* ---------- zum i vodice ---------- */
function plZumiraj(z, uklopi){
  const p=$('#pl-povrs');
  const OKV=4;                                       // mm papira izvan strane, samo na ekranu (Mirko, 10.12.2026)
  if(uklopi) z=Math.min((p.clientWidth-76)/(plW()+2*OKV*PL_K), (p.clientHeight-76)/(plH()+2*OKV*PL_K));   // padding sa lenjirom
  z=Math.max(0.1, Math.min(6, z)); PL.zum=z; PL.uklopljeno=!!uklopi;
  p.style.setProperty('--okv', Math.round(OKV*PL_K*z)+'px');
  plCv.setZoom(z); plCv.setDimensions({width:Math.round(plW()*z), height:Math.round(plH()*z)});
  plCv.requestRenderAll(); plLenjir(); prikaziZum();      // 100 % = prava veličina na ekranu
}
function plLenjir(){
  /* isti lenjir kao u Ramiću i Printeru: 0 je na ivici reza, traka = komad, naglašeno = sigurna zona */
  const c=$('#pl-lenjir'), p=$('#pl-povrs'); if(!PL.dok || !p.clientWidth) return;
  const o=plCv && plCv.getActiveObject();
  const pom=plPomocne();
  if(!lin('lenjir') && !lin('rez') && !o && !pom.v.length && !pom.h.length && !PL.vuceVod){ c.width=c.width; return; }
  const d=Math.min(2, devicePixelRatio||1), W=p.clientWidth, H=p.clientHeight;
  c.style.top=p.offsetTop+'px'; c.style.width=W+'px'; c.style.height=H+'px';
  c.width=W*d; c.height=H*d;
  const g=c.getContext('2d'); g.setTransform(d,0,0,d,0,0); g.clearRect(0,0,W,H);
  const pr=p.getBoundingClientRect(), cr=plCv.lowerCanvasEl.getBoundingClientRect();
  const mm=PL_K*PL.zum, n=plN()*mm, s=PL.dok.sigurno*mm, f=PL.dok.format;
  const rez={x:cr.left-pr.left+n, y:cr.top-pr.top+n, w:f.w*mm, h:f.h*mm};
  if(lin('rez')){ g.save(); g.beginPath(); g.rect(0,0,W,H); g.clip(); crtajMakaze(g, rez, '#C10E1A'); g.restore(); }
  if(o && o.oCoords){        // deo okvira izabranog elementa koji je van strane: kontura i ručke se vide i preko stola
    const ox=cr.left-pr.left, oy=cr.top-pr.top, k=cr.width/(plCv.getWidth()||1), C=o.oCoords;
    g.save(); g.beginPath(); g.rect(0,0,W,H); g.rect(ox,oy,cr.width,cr.height); g.clip('evenodd');
    g.strokeStyle=BOJA_IZBORA; g.lineWidth=1.2; g.beginPath();
    ['tl','tr','br','bl'].forEach((t,i)=>{ const x=ox+C[t].x*k, y=oy+C[t].y*k; i?g.lineTo(x,y):g.moveTo(x,y); }); g.closePath(); g.stroke();
    if(o.hasControls!==false) ['tl','tr','br','bl','ml','mr','mt','mb'].forEach(t=>{ if(!C[t] || (o.isControlVisible && !o.isControlVisible(t))) return;
      g.beginPath(); g.arc(ox+C[t].x*k, oy+C[t].y*k, 4.5, 0, 7); g.fillStyle='#fff'; g.fill(); g.stroke(); });
    g.restore();
  }   // makaze na liniji reza, i kad je ona na ivici platna
  plCrtajPomocne(g, W, H, rez, mm);
  if(lin('lenjir')) crtajLenjire(W,H,rez,{x:rez.x+s, y:rez.y+s, w:rez.w-2*s, h:rez.h-2*s},f.w,f.h,g,mm);
}
$('#pl-povrs').addEventListener('scroll', plLenjir);
/* 1.36.2: srednje dugme (točkić) drži i vuče = pomeranje pogleda na sve strane; bez Windowsovog auto-skrola */
$('#pl-povrs').addEventListener('mousedown', e=>{
  if(e.button!==1) return;
  e.preventDefault(); e.stopPropagation();
  const p=$('#pl-povrs'), x0=e.clientX, y0=e.clientY, sl=p.scrollLeft, st=p.scrollTop;
  document.body.classList.add('pan-mod');
  const pomeri=ev=>{ p.scrollLeft=sl-(ev.clientX-x0); p.scrollTop=st-(ev.clientY-y0); };
  const pusti=ev=>{ if(ev.button!==1) return; window.removeEventListener('mousemove', pomeri); window.removeEventListener('mouseup', pusti, true);
    document.body.classList.remove('pan-mod'); };
  window.addEventListener('mousemove', pomeri); window.addEventListener('mouseup', pusti, true);
}, true);
$('#pl-povrs').addEventListener('auxclick', e=>{ if(e.button===1) e.preventDefault(); });
/* 1.36.0: vodilje (kao u Photoshopu/Canvi) — vuku se iz levog i gornjeg lenjira, ima ih koliko treba,
   nestaju kad se vrate na lenjir; čuvaju se u dokumentu u mm od linije reza; magnet ih hvata */
const VODILJE={};          // 1.36.1: važe za ceo deo (svi tabovi), ne za pripremu; Prelom i Šolja svaki svoje
function plPomocne(){
  const m=PL.mod||'prelom';
  if(!VODILJE[m]){ let p=null; try{ p=JSON.parse(localStorage.getItem('kp-vodilje-'+m)||'null'); }catch(e){}
    VODILJE[m]={v:(p&&p.v)||[], h:(p&&p.h)||[]}; }
  return VODILJE[m];
}
function plSacuvajPomocne(){ try{ localStorage.setItem('kp-vodilje-'+(PL.mod||'prelom'), JSON.stringify(plPomocne())); }catch(e){} }
function plGeom(){       // isto što plLenjir: početak reza na površi i px po mm
  const p=$('#pl-povrs'), pr=p.getBoundingClientRect(), cr=plCv.lowerCanvasEl.getBoundingClientRect(), mm=PL_K*PL.zum, n=plN()*mm;
  return {pr, x0:cr.left-pr.left+n, y0:cr.top-pr.top+n, mm};
}
function plCrtajPomocne(g, W, H, rez, mm){
  const pom=plPomocne(), v=PL.vuceVod;
  g.save(); g.lineWidth=1;
  const crta=(os, m, akt)=>{ g.strokeStyle=BOJA_POMOCNE; g.globalAlpha=akt?1:0.85; g.beginPath();
    if(os==='v'){ const x=Math.round(rez.x+m*mm)+.5; g.moveTo(x,LENJIR); g.lineTo(x,H); }
    else { const y=Math.round(rez.y+m*mm)+.5; g.moveTo(LENJIR,y); g.lineTo(W,y); }
    g.stroke(); };
  pom.v.forEach((m,i)=>{ if(!(v && v.os==='v' && v.i===i)) crta('v', m); });
  pom.h.forEach((m,i)=>{ if(!(v && v.os==='h' && v.i===i)) crta('h', m); });
  if(v && !v.brisi){
    crta(v.os, v.mm, true);
    const t=(Math.round(v.mm*10)/10).toFixed(1).replace(/\.0$/,'').replace('.',',')+' mm';
    g.font='600 11px ui-monospace,"Cascadia Mono",Consolas,monospace'; g.textBaseline='middle';
    const w=g.measureText(t).width+10, x=v.os==='v' ? rez.x+v.mm*mm+6 : v.mx+12, y=v.os==='v' ? v.my-9 : rez.y+v.mm*mm-22;
    g.globalAlpha=1; g.fillStyle=BOJA_POMOCNE; g.beginPath(); g.roundRect(x,y,w,18,5); g.fill(); g.fillStyle='#fff'; g.fillText(t,x+5,y+9.5);
  }
  g.restore();
}
function plVodiljaNa(e){   // {os, i?} kad klik počinje vodilju: na lenjiru nova, pored postojeće ta
  if(!plCv || !PL.dok || e.button!==0 || e.target.closest('.alati, button, input, select')) return null;
  const G=plGeom(), x=e.clientX-G.pr.left, y=e.clientY-G.pr.top;
  if(x<0 || y<0 || x>G.pr.width || y>G.pr.height) return null;
  if(lin('lenjir')){
    if(y<LENJIR && x>LENJIR) return {os:'h', nova:1};
    if(x<LENJIR && y>LENJIR) return {os:'v', nova:1};
  }
  const pom=plPomocne(); let best=null;
  pom.v.forEach((m,i)=>{ const d=Math.abs(G.x0+m*G.mm-x); if(d<=4 && (!best || d<best.d)) best={os:'v', i, d}; });
  pom.h.forEach((m,i)=>{ const d=Math.abs(G.y0+m*G.mm-y); if(d<=4 && (!best || d<best.d)) best={os:'h', i, d}; });
  return best;
}
$('#pl-povrs').addEventListener('mousedown', e=>{
  const h=plVodiljaNa(e); if(!h) return;
  e.preventDefault(); e.stopPropagation();
  const pom=plPomocne();
  if(h.nova){ pom[h.os].push(0); h.i=pom[h.os].length-1; }
  PL.vuceVod={os:h.os, i:h.i, mm:pom[h.os][h.i]};
  const pomeri=ev=>{
    const G=plGeom(), x=ev.clientX-G.pr.left, y=ev.clientY-G.pr.top, v=PL.vuceVod;
    v.mx=x; v.my=y;
    let m=((v.os==='v' ? x-G.x0 : y-G.y0)/G.mm);
    const f=PL.dok.format, prag=6/G.mm;          // lepi se na ivice reza, sredinu i sigurnu zonu
    [0, (v.os==='v'?f.w:f.h)/2, v.os==='v'?f.w:f.h, PL.dok.sigurno, (v.os==='v'?f.w:f.h)-PL.dok.sigurno].forEach(c=>{ if(Math.abs(m-c)<prag) m=c; });
    v.mm=Math.round(m*10)/10;
    v.brisi = v.os==='v' ? x<LENJIR : y<LENJIR;   // vraćena na lenjir
    plLenjir();
  };
  const pusti=()=>{
    window.removeEventListener('mousemove', pomeri); window.removeEventListener('mouseup', pusti);
    const v=PL.vuceVod; PL.vuceVod=null; if(!v) return;
    if(v.brisi || v.mx===undefined && h.nova) pom[v.os].splice(v.i,1); else pom[v.os][v.i]=v.mm;
    plSacuvajPomocne(); plLenjir();
  };
  window.addEventListener('mousemove', pomeri); window.addEventListener('mouseup', pusti);
  pomeri(e);
}, true);
$('#pl-povrs').addEventListener('mousemove', e=>{
  if(e.buttons || PL.vuceVod) return;
  const h=plVodiljaNa(e), p=$('#pl-povrs');
  if(h){ p.style.cursor = h.os==='v' ? 'col-resize' : 'row-resize'; p.dataset.vod='1'; }
  else if(p.dataset.vod){ p.style.cursor=''; delete p.dataset.vod; }
});
/* 1.35.4: ručke i telo izabranog elementa van strane se hvataju i sa stola oko strane — klik se prosledi Fabricu
   sa istim koordinatama (Fabric posle prati miš na celom dokumentu, pa vučenje radi i van platna) */
function plVanStrane(e){
  if(!plCv || e.target===plCv.upperCanvasEl || e.target.closest('.canvas-container, .alati, button, input, select')) return null;
  const cr=plCv.upperCanvasEl.getBoundingClientRect();
  if(e.clientX>=cr.left && e.clientX<=cr.right && e.clientY>=cr.top && e.clientY<=cr.bottom) return null;
  const o=plCv.getActiveObject(); if(!o || o.isEditing) return null;
  const k=cr.width/(plCv.getWidth()||1), p={x:(e.clientX-cr.left)/k, y:(e.clientY-cr.top)/k};
  const ugao=o.hasControls!==false && o._findTargetCorner(p, false);
  if(ugao) return {o, ugao};
  return o.containsPoint(plCv.restorePointerVpt(p)) && !plZakljucan(o) ? {o, ugao:null} : null;
}
function plOdselektujVan(e){   // 1.40.3: klik na tamnu površinu van strane skida izbor (Mirko)
  if(!plCv || PL.krop || e.defaultPrevented || !plCv.getActiveObject()) return;
  if(e.target===plCv.upperCanvasEl || e.target.closest('.canvas-container, .alati, .ploca-dno, button, input, select')) return;
  const cr=plCv.upperCanvasEl.getBoundingClientRect();
  if(e.clientX>=cr.left && e.clientX<=cr.right && e.clientY>=cr.top && e.clientY<=cr.bottom) return;
  plCv.discardActiveObject(); plCv.requestRenderAll();
}
$('#pl-povrs').addEventListener('mousedown', e=>{
  if(e.button!==0) return;
  const h=plVanStrane(e);
  if(!h){ plOdselektujVan(e); return; }
  e.preventDefault(); e.stopPropagation();
  plCv.upperCanvasEl.dispatchEvent(new MouseEvent('mousedown', {bubbles:true, cancelable:true, view:window,
    clientX:e.clientX, clientY:e.clientY, screenX:e.screenX, screenY:e.screenY, button:0, buttons:1,
    shiftKey:e.shiftKey, ctrlKey:e.ctrlKey, altKey:e.altKey, metaKey:e.metaKey}));
}, true);
$('#pl-povrs').addEventListener('mousemove', e=>{
  if(e.buttons) return;
  const p=$('#pl-povrs'); if(p.dataset.vod) return;      // kursor vodilje ima prednost
  const h=plVanStrane(e);
  p.style.cursor = !h ? '' : h.ugao ? (h.ugao==='mtr' ? 'crosshair' : (h.o.controls[h.ugao].cursorStyleHandler(e, h.o.controls[h.ugao], h.o) || 'move')) : 'move';
});
const plUklopi=()=> plZumiraj(1, true);
$('#pl-uklopi').onclick=plUklopi;
$('#pl-zum-vise').onclick=()=>plZumiraj(PL.zum*1.2); $('#pl-zum-manje').onclick=()=>plZumiraj(PL.zum/1.2);
$('#pl-povrs').addEventListener('wheel', e=>{ if(!e.ctrlKey) return; e.preventDefault(); plZumiraj(PL.zum*(e.deltaY<0?1.1:1/1.1)); }, {passive:false});
function plVodice(e){
  if(!PL.dok || (e && e.ctx && e.ctx!==plCv.getContext())) return;   // u izvozu sličice i 3D nema pomoćnih linija
  const g=plCv.getContext(), z=PL.zum, n=plN()*PL_K*z, s=(plN()+PL.dok.sigurno)*PL_K*z, W=plW()*z, H=plH()*z;
  g.save(); g.setTransform(devicePixelRatio||1,0,0,devicePixelRatio||1,0,0);
  if(lin('mreza')) crtajMrezu(g, {x:n, y:n, w:W-2*n, h:H-2*n}, lin('korak')*PL_K*z);
  if(n && lin('napust')) srafuraPojasa(g, {x:0,y:0,w:W,h:H}, {x:n,y:n,w:W-2*n,h:H-2*n}, 'rgba(138,90,59,.28)');   // napust: otpada pri sečenju
  if(lin('rez')){ g.strokeStyle='#C10E1A'; g.lineWidth=1; g.strokeRect(n+.5,n+.5,W-2*n-1,H-2*n-1); }
  if(lin('sigurna')){ g.setLineDash([4,3]); g.strokeStyle='rgba(30,58,95,.7)'; g.lineWidth=1; g.strokeRect(s+.5,s+.5,W-2*s-1,H-2*s-1); g.setLineDash([]); }
  if(lin('sredina')){ g.strokeStyle=BOJA_VODICE; g.lineWidth=1; g.beginPath();
    g.moveTo(Math.round(W/2)+.5,0); g.lineTo(Math.round(W/2)+.5,H); g.moveTo(0,Math.round(H/2)+.5); g.lineTo(W,Math.round(H/2)+.5); g.stroke(); }
  g.restore();
}

/* ---------- magnet: sredina strane (kao u Canvi) ---------- */
function plMagnet(e){
  /* kao Canva: sredina strane, pa ivice i sredine drugih elemenata, pa mreža; tanka roze crta pokazuje šta je zalepilo */
  const o=e.target; if(!o || plZakljucan(o) || PL.krop) return;
  const prag=6/PL.zum, W=plW(), H=plH(), p=plSredina();
  const ja=o.type==='activeSelection' ? o.getObjects() : [o];
  let br=o.getBoundingRect(true,true);
  const moje={x:[br.left, br.left+br.width/2, br.left+br.width], y:[br.top, br.top+br.height/2, br.top+br.height]};
  const kand={x:[{v:p.x, a:0, b:H, str:1}], y:[{v:p.y, a:0, b:W, str:1}]};    // sredina strane: crta preko cele strane
  { const pom=plPomocne(), n=plN()*PL_K;     // vodilje iz lenjira (1.36.0)
    pom.v.forEach(m=> kand.x.push({v:n+m*PL_K, a:0, b:H, str:1, pom:1})); pom.h.forEach(m=> kand.y.push({v:n+m*PL_K, a:0, b:W, str:1, pom:1})); }
  plCv.getObjects().forEach(x=>{ if(ja.includes(x) || x.visible===false) return;
    const r=x.getBoundingRect(true,true);
    [r.left, r.left+r.width/2, r.left+r.width].forEach(v=> kand.x.push({v, r}));
    [r.top, r.top+r.height/2, r.top+r.height].forEach(v=> kand.y.push({v, r})); });
  const najbliza=os=>{ let best=null;
    moje[os].forEach((m,i)=> kand[os].forEach(k=>{ const d=k.v-m;
      if(Math.abs(d)<prag && (!best || Math.abs(d)<Math.abs(best.d)-1e-6 || (Math.abs(Math.abs(d)-Math.abs(best.d))<1e-6 && k.str))) best={d, k, i}; }));
    return best; };
  const bx=najbliza('x'), by=najbliza('y');
  if(bx) o.left+=bx.d; if(by) o.top+=by.d;
  if(lin('mreza')){                              // mreža: leva i gornja ivica, kad ništa drugo nije zalepilo
    const n=plN()*PL_K, k=lin('korak')*PL_K;
    if(!bx){ const d=n+Math.round((br.left-n)/k)*k-br.left; if(Math.abs(d)<prag) o.left+=d; }
    if(!by){ const d=n+Math.round((br.top-n)/k)*k-br.top; if(Math.abs(d)<prag) o.top+=d; }
  }
  o.setCoords(); br=o.getBoundingRect(true,true);
  const crte=[];
  if(bx){ const k=bx.k; crte.push(k.str ? {x:k.v, a:0, b:H} : {x:k.v, a:Math.min(br.top,k.r.top)-8, b:Math.max(br.top+br.height,k.r.top+k.r.height)+8}); }
  if(by){ const k=by.k; crte.push(k.str ? {y:k.v, a:0, b:W} : {y:k.v, a:Math.min(br.left,k.r.left)-8, b:Math.max(br.left+br.width,k.r.left+k.r.width)+8}); }
  PL.vod={crte, razmaci:plRazmaci(o, ja, !bx, !by, prag)};
}
function plRazmaci(o, ja, slobX, slobY, prag){
  /* kao Canva: razmak do najbližeg suseda levo, desno, gore, dole (ili do linije reza); jednak razmak sa obe strane se zalepi */
  const n=plN()*PL_K, W=plW(), H=plH();
  const ostali=plCv.getObjects().filter(x=> !ja.includes(x) && x.visible!==false).map(x=> x.getBoundingRect(true,true));
  const susedi=br=>{
    const pr=(a1,a2,b1,b2)=> Math.min(a2,b2)-Math.max(a1,b1) > 0.5;
    let L=null, R=null, T=null, B=null;
    ostali.forEach(r=>{
      if(pr(br.top, br.top+br.height, r.top, r.top+r.height)){
        if(r.left+r.width<=br.left+0.5 && (!L || r.left+r.width>L.left+L.width)) L=r;
        if(r.left>=br.left+br.width-0.5 && (!R || r.left<R.left)) R=r; }
      if(pr(br.left, br.left+br.width, r.left, r.left+r.width)){
        if(r.top+r.height<=br.top+0.5 && (!T || r.top+r.height>T.top+T.height)) T=r;
        if(r.top>=br.top+br.height-0.5 && (!B || r.top<B.top)) B=r; } });
    return {
      l: L ? L.left+L.width : n, r: R ? R.left : W-n, t: T ? T.top+T.height : n, b: B ? B.top : H-n,
      sus:{l:!!L, r:!!R, t:!!T, b:!!B} };
  };
  let br=o.getBoundingRect(true,true), s=susedi(br);
  // jednak razmak između dva suseda (ili do obe ivice strane)
  const gl=br.left-s.l, gd=s.r-(br.left+br.width), gg=br.top-s.t, gdo=s.b-(br.top+br.height);
  let jx=false, jy=false;
  if(slobX && s.sus.l===s.sus.r && gl>0 && gd>0 && Math.abs(gl-gd)<2*prag){ o.left+=(gd-gl)/2; jx=true; }
  if(slobY && s.sus.t===s.sus.b && gg>0 && gdo>0 && Math.abs(gg-gdo)<2*prag){ o.top+=(gdo-gg)/2; jy=true; }
  if(jx||jy){ o.setCoords(); br=o.getBoundingRect(true,true); s=susedi(br); }
  const isto=(a,b,c,d)=> a>0 && b>0 && c===d && Math.abs(a-b)<0.05*PL_K;      // jednako i kad je zalepio magnet
  jx=isto(br.left-s.l, s.r-br.left-br.width, s.sus.l, s.sus.r); jy=isto(br.top-s.t, s.b-br.top-br.height, s.sus.t, s.sus.b);
  const cy=br.top+br.height/2, cx=br.left+br.width/2, out=[];
  const dodaj=(x1,y1,x2,y2,d,jed)=>{ if(d>0.05*PL_K) out.push({x1,y1,x2,y2,mm:d/PL_K,jed}); };
  dodaj(s.l, cy, br.left, cy, br.left-s.l, jx);
  dodaj(br.left+br.width, cy, s.r, cy, s.r-(br.left+br.width), jx);
  dodaj(cx, s.t, cx, br.top, br.top-s.t, jy);
  dodaj(cx, br.top+br.height, cx, s.b, s.b-(br.top+br.height), jy);
  return out;
}
function plCrteRazmaka(g, z){
  const r=(PL.vod && PL.vod.razmaci)||[]; if(!r.length) return;
  g.font='600 11px ui-monospace,"Cascadia Mono",Consolas,monospace'; g.textBaseline='middle';
  r.forEach(c=>{
    const x1=c.x1*z, y1=c.y1*z, x2=c.x2*z, y2=c.y2*z, uspr=c.x1===c.x2;
    g.strokeStyle=BOJA_RAZMAKA; g.lineWidth=1; g.beginPath();
    if(uspr){ const x=Math.round(x1)+.5; g.moveTo(x,y1); g.lineTo(x,y2); g.moveTo(x-4,y1+.5); g.lineTo(x+4,y1+.5); g.moveTo(x-4,y2-.5); g.lineTo(x+4,y2-.5); }
    else { const y=Math.round(y1)+.5; g.moveTo(x1,y); g.lineTo(x2,y); g.moveTo(x1+.5,y-4); g.lineTo(x1+.5,y+4); g.moveTo(x2-.5,y-4); g.lineTo(x2-.5,y+4); }
    g.stroke();
    const t=(Math.round(c.mm*10)/10).toFixed(1).replace(/\.0$/,'').replace('.',',')+(c.jed?' =':''), w=g.measureText(t).width+10;
    const mx=(x1+x2)/2, my=(y1+y2)/2, x=uspr? mx+6 : mx-w/2, y=uspr? my-9 : my-22;
    g.fillStyle=BOJA_RAZMAKA; g.beginPath(); g.roundRect(x,y,w,18,5); g.fill();
    g.fillStyle='#fff'; g.fillText(t,x+5,y+9.5); });
}
function plUgao(e){                // dok se okreće: stepeni pored miša
  if(!PL.ugao || (e && e.ctx && e.ctx!==plCv.getContext())) return;
  const g=plCv.getContext(), z=PL.zum, t=(PL.ugao.st>0?'+':'')+String(PL.ugao.st).replace('.',',')+'°';
  const pun=[0,90,-90,180,-180].includes(PL.ugao.st);
  g.save(); g.setTransform(devicePixelRatio||1,0,0,devicePixelRatio||1,0,0);
  g.font='600 12px ui-monospace,"Cascadia Mono",Consolas,monospace';
  const w=g.measureText(t).width+14, x=PL.ugao.x*z+16, y=PL.ugao.y*z-30;
  g.fillStyle=pun?BOJA_VODICE:'rgba(30,28,24,.85)';
  g.beginPath(); g.roundRect(x,y,w,22,6); g.fill();
  g.fillStyle='#fff'; g.textBaseline='middle'; g.fillText(t,x+7,y+11.5);
  g.restore();
}
function plCrteSredine(e){
  if(!PL.vod || (e && e.ctx && e.ctx!==plCv.getContext())) return;   // ne u sličici
  const g=plCv.getContext(), z=PL.zum;
  g.save(); g.setTransform(devicePixelRatio||1,0,0,devicePixelRatio||1,0,0);
  g.strokeStyle=BOJA_VODICE; g.lineWidth=1; g.beginPath();
  (PL.vod.crte||[]).forEach(c=>{
    if(c.x!==undefined){ const x=Math.round(c.x*z)+.5; g.moveTo(x,c.a*z); g.lineTo(x,c.b*z); }
    else { const y=Math.round(c.y*z)+.5; g.moveTo(c.a*z,y); g.lineTo(c.b*z,y); } });
  g.stroke();
  plCrteRazmaka(g, z);                 // razmaci preko crte magneta
  g.restore();
}

/* ---------- alati ---------- */
function plUbaci(o){ plCv.add(o); plCv.setActiveObject(o); plCv.requestRenderAll(); }
function plSredina(){ return {x:plW()/2, y:plH()/2}; }
$$('#scena-prelom [data-alat]').forEach(b=> b.onclick=()=> plAlat(b.dataset.alat));
async function plAlat(a){
  const c=plSredina(), mm=PL_K;
  if(a==='tekst'){
    await plUcitajFont(PL_FONT);
    plUbaci(new fabric.Textbox('Tekst',{left:c.x, top:c.y, originX:'center', originY:'center', width:Math.min(plW()*0.6,80*mm),
      fontFamily:PL_FONT, fontSize:14*PL_PT, fill:'#222221', lineHeight:1.15, textAlign:'left'}));
    const t=plCv.getActiveObject(); t.enterEditing(); t.selectAll(); plCv.requestRenderAll();   // odmah se kuca
  } else if(a==='pravougaonik') plUbaci(new fabric.Rect({left:c.x, top:c.y, originX:'center', originY:'center', width:40*mm, height:25*mm, fill:'#C10E1A', strokeWidth:0}));
  else if(a==='krug') plUbaci(new fabric.Circle({left:c.x, top:c.y, originX:'center', originY:'center', radius:15*mm, fill:'#1E3A5F', strokeWidth:0}));
  else if(a==='linija') plUbaci(new fabric.Line([c.x-25*mm, c.y, c.x+25*mm, c.y],{stroke:'#222221', strokeWidth:0.5*mm, strokeLineCap:'round'}));
}
function plSpustiSliku(s, e){
  /* slika iz Biblioteke prevučena na stranu: na sliku = zamena (isto mesto, veličina, ugao), inače nova slika */
  const t=plCv.findTarget(e, false);
  if(!t || t.type!=='image') return plDodajSliku(s.id, s.ime);
  fabric.Image.fromURL('/api/solja/slika/'+s.id+'?w=1600', im=>{
    if(!im || !im.width) { poruka('Slika nije učitana.','Prelom'); return; }
    const w=t.width*t.scaleX, h=t.height*t.scaleY, k=Math.min(w/im.width, h/im.height);
    const c=t.getCenterPoint(), i=plCv.getObjects().indexOf(t);
    im.set({left:c.x, top:c.y, originX:'center', originY:'center', scaleX:k, scaleY:k, angle:t.angle,
            flipX:t.flipX, flipY:t.flipY, opacity:t.opacity, sid:s.id, ime:s.ime});
    PL.ucitava=true; plCv.remove(t); plCv.insertAt(im, i); PL.ucitava=false;
    plCv.setActiveObject(im); plCv.requestRenderAll(); plZabelezi();
  });
}
function plDodajSliku(sid, ime){
  if(!plCv) return;
  fabric.Image.fromURL('/api/solja/slika/'+sid+'?w=1600', im=>{
    if(!im || !im.width) { poruka('Slika nije učitana.','Prelom'); return; }
    const s0=(PL.dok.format.w-2*PL.dok.sigurno)*PL_K/im.width, s1=(PL.dok.format.h-2*PL.dok.sigurno)*PL_K/im.height;
    const s=Math.min(s0,s1,1e9), c=plSredina();
    im.set({left:c.x, top:c.y, originX:'center', originY:'center', scaleX:s, scaleY:s, sid, ime});
    plUbaci(im);
  });
}

function plDodajPozadinu(sid, ime){   // pozadina i patern iz Brendova: pokriva celu stranu sa napustom, ide na dno (1.26.0)
  if(!plCv) return;
  fabric.Image.fromURL('/api/solja/slika/'+sid+'?w=2400', im=>{
    if(!im || !im.width) { poruka('Slika nije učitana.', plSol()?'Šolja':'Prelom'); return; }
    const s=Math.max(plW()/im.width, plH()/im.height), c=plSredina();
    im.set({left:c.x, top:c.y, originX:'center', originY:'center', scaleX:s, scaleY:s, sid, ime});
    plCv.add(im); plCv.sendToBack(im); plCv.setActiveObject(im); plCv.requestRenderAll(); plZabelezi();
  });
}

/* ---------- desna kolona ---------- */
const plIz=()=>plCv && plCv.getActiveObject();
const plBr=(v,d=1)=>{ const x=Math.round(v*10**d)/10**d; return String(x).replace('.',','); };
function plBezPozadine(){   // bela pozadina = papir bez boje (prvo polje „bez boje“)
  const b=(plCv.backgroundColor||'#FFFFFF').toUpperCase(); return b==='#FFFFFF'||b==='TRANSPARENT' ? '' : b;
}
function plBojice(kljuc, tekuca, bez){
  return '<div class="bojice-red"><div class="bojice" data-bk="'+kljuc+'">'+(bez?'<button class="bojica bez'+(!tekuca?' aktivna':'')+'" data-h="" aria-label="Bez boje"></button>':'')
    +PL_BOJE.map(([n,h])=>'<button class="bojica'+((tekuca||'').toUpperCase()===h?' aktivna':'')+'" style="background:'+h+'" data-h="'+h+'" aria-label="'+n+'"></button>').join('')
    +'</div><button class="birac-boje pipeta" data-savet="Pipeta: uzmi boju sa ekrana"><svg class="ik"><use href="#i-pipeta"/></svg></button>'   // 1.30.6
    +'<label class="birac-boje" data-savet="Druga boja"><svg class="ik"><use href="#i-paleta"/></svg>'
    +'<input type="color" data-bk-birac="'+kljuc+'" value="'+(/^#[0-9a-f]{6}$/i.test(tekuca||'')?tekuca:'#222221')+'" aria-label="Druga boja"></label></div>';
}
function plHex(c){ const m=String(c).match(/\d+/g); return c[0]==='#' ? c.toUpperCase() : '#'+m.slice(0,3).map(x=>(+x).toString(16).padStart(2,'0')).join('').toUpperCase(); }
function plPipetaPostavi(inp, hex){ inp.value=hex.toLowerCase(); inp.dispatchEvent(new Event('input',{bubbles:true})); inp.dispatchEvent(new Event('change',{bubbles:true})); }
function plPipeta(dugme){   // 1.30.7: svoj režim (EyeDropper u WebView2 ne radi): klik na platno, bojicu ili sliku u app; Esc odustaje
  const inp=dugme.parentElement.querySelector('input[type=color]'); if(!inp) return;
  if(document.body.classList.contains('pipeta-mod')) return kraj();
  document.body.classList.add('pipeta-mod'); dugme.classList.add('aktivna');
  const TIP=['pointerdown','mousedown','mouseup','click','touchstart'];
  function kraj(){ document.body.classList.remove('pipeta-mod'); dugme.classList.remove('aktivna');
    TIP.forEach(t=>document.removeEventListener(t, uzmi, true)); document.removeEventListener('keydown', esc, true); }
  plPipeta.kraj=kraj;
  const esc=e=>{ if(e.key==='Escape'){ e.stopPropagation(); e.preventDefault(); kraj(); } };
  function piksel(el, e){ const r=el.getBoundingClientRect();
    const w=el.width||el.naturalWidth, h=el.height||el.naturalHeight;
    const x=Math.floor((e.clientX-r.left)*w/r.width), y=Math.floor((e.clientY-r.top)*h/r.height);
    if(x<0||y<0||x>=w||y>=h) return null;
    let c=el; if(el.tagName==='IMG'){ c=document.createElement('canvas'); c.width=w; c.height=h; c.getContext('2d').drawImage(el,0,0); }
    try{ const d=c.getContext('2d').getImageData(x,y,1,1).data; return d[3]<10 ? null : plHex('rgb('+d[0]+','+d[1]+','+d[2]+')'); }catch(_){ return null; } }
  function uzmi(e){
    if(e.target.closest && e.target.closest('.birac-boje.pipeta')) return;   // drugi klik na pipetu = odustani (rešava click handler)
    e.stopPropagation(); e.preventDefault(); if(e.type!=='pointerdown') return;
    let hex=null; const t=e.target;
    const bj=t.closest && t.closest('.bojica[data-h]'); if(bj && bj.dataset.h) hex=bj.dataset.h;
    if(!hex && plCv){ const r=plCv.upperCanvasEl.getBoundingClientRect();
      if(e.clientX>=r.left && e.clientX<r.right && e.clientY>=r.top && e.clientY<r.bottom) hex=piksel(plCv.lowerCanvasEl, e); }
    if(!hex && (t.tagName==='IMG' || t.tagName==='CANVAS')) hex=piksel(t, e);
    kraj(); if(hex) plPipetaPostavi(inp, hex);
  }
  setTimeout(()=>{ TIP.forEach(t=>document.addEventListener(t, uzmi, true)); document.addEventListener('keydown', esc, true); });
}
document.addEventListener('click', e=>{ const b=e.target.closest('.birac-boje.pipeta'); if(b){ e.preventDefault(); e.stopPropagation(); plPipeta(b); } }, true);
document.addEventListener('mousedown', e=>{ if(e.target.closest('.birac-boje.pipeta')) e.preventDefault(); }, true);   // obeležen tekst ostaje
/* ---------- kartica Slika (ranije Boja): ista kao u Ramiću (sekcija data-panel="boja"), za izabranu sliku ---------- */
const plSlikaIz=()=>{ const o=plIz(); return o && o.type==='image' && o.sid ? o : null; };
function plBojaDugme(){   // Boja i Element su sive dok ništa nije izabrano (isto ponašanje)
  const b=$('#pl-tabovi [data-pt="boja"]'); if(b) b.disabled=!plSlikaIz();
  const e=$('#pl-tabovi [data-pt="element"]'); if(e) e.disabled=!plIz();
  const o=plIz(); $('#pl-krop').disabled=!PL.krop && !(o && o.type==='image' && !plZakljucan(o));
}
function plVratiBoju(){   // sekcija Boja se pozajmljuje editoru; vraća se na svoje mesto u Ramiću/Printeru
  const s=$('section[data-panel="boja"]'); if(s && s.parentElement!==$('#telo')){ $('#telo').prepend(s); $('#grupa-zum').hidden=false; }
}
function plBoja(t){
  const o=plSlikaIz(); if(!o){ plTab(plIz()?'element':'strana'); return; }
  if(!RED.find(x=>x.id===o.sid)){ t.innerHTML='<p class="poruka">Ova slika više nije dostupna (otvori je ponovo iz Biblioteke).</p>'; return; }
  TEKUCA=o.sid; crtajRed();
  const s=$('section[data-panel="boja"]'); t.innerHTML=''; t.append(s); s.hidden=false; $('#grupa-zum').hidden=true;
  ucitajPod(); osveziPresete();
}
function plUrlSlike(sid){       // adresa slike sa tekućom bojom iz kartice Slika (i pozadinom)
  const s=RED.find(x=>x.id===sid); if(!s) return null;
  const p=s.pod, v=[p.crna,p.bela,p.zasicenje,p.jasnoca,p.preset,p.jacina_preseta,s.bez_pozadine?1:0].join('_');
  return '/api/solja/slika/'+sid+'?w=1600&v='+encodeURIComponent(v);
}
function plZameniSrc(o, url, gotovo){
  /* setSrc vraća širinu/visinu na celu sliku: isečen deo, veličina i mesto se čuvaju (i ako nova slika ima druge mere) */
  const el=plElDim(o), st={cx:o.cropX||0, cy:o.cropY||0, w:o.width, h:o.height, sx:o.scaleX, sy:o.scaleY}, c=o.getCenterPoint();
  const dok=PL.dok;
  o.setSrc(url, ()=>{
    if(PL.dok!==dok || PL.prelaz || !plCv.getObjects().includes(o)) return;   // u međuvremenu je otvoren drugi dokument
    const e2=plElDim(o), kx=e2.w/el.w||1, ky=e2.h/el.h||1;
    o.set({cropX:st.cx*kx, cropY:st.cy*ky, width:st.w*kx, height:st.h*ky, scaleX:st.sx/kx, scaleY:st.sy/ky});
    o.setPositionByOrigin(c,'center','center'); o.setCoords(); plCv.requestRenderAll(); if(gotovo) gotovo(); });
}
function plOsveziSliku(sid){
  const url=plUrlSlike(sid); if(!url) return;
  plCv.getObjects().filter(o=>o.type==='image' && o.sid===sid).forEach(o=> plZameniSrc(o, url, plZabelezi));
}
function plUskladiSlike(){
  /* posle Poništi/Ponovi i otvaranja: boja slike je u kartici Slika (ne vraća se sa Poništi), pa slika na platnu prati nju — kao PDF */
  plCv.getObjects().forEach(o=>{ if(o.type!=='image' || !o.sid) return;
    const u=plUrlSlike(o.sid); if(u && !decodeURIComponent(o.getSrc()).endsWith(decodeURIComponent(u))) plZameniSrc(o, u); });
}
function plTrakaIzmene(){   // menja se stavka iz korpe: traka iznad platna kaže koja i vraća je
  let tr=$('#pl-izmena');
  if(PL.menja<0){ if(tr) tr.remove(); return; }
  const x=KORPA[PL.menja]; if(!x) return;
  if(!tr){ tr=document.createElement('div'); tr.id='pl-izmena'; tr.className='izmena'; $('#scena-prelom .alati').after(tr); }
  tr.innerHTML='<span>Menjaš stavku iz korpe: <b>'+ucini((x.broj?x.broj+' · ':'')+nazivStavke(x))+'</b></span>'
    +'<button class="glavno" id="pl-m-da">Vrati u korpu</button><button class="sporedno" id="pl-m-ne">Odustani</button>';
  $('#pl-m-da').onclick=()=>plKrajIzmene(true); $('#pl-m-ne').onclick=()=>plKrajIzmene(false);
}
function plTab(t){ PL.tab=t; $$('#pl-tabovi button').forEach(b=>b.classList.toggle('aktivan',b.dataset.pt===t)); plPanel(); }
$$('#pl-tabovi button').forEach(b=> b.onclick=()=>plTab(b.dataset.pt));
function plPanel(){
  if(!PL.dok) return;
  const t=$('#pl-telo');
  plVratiBoju(); plBojaDugme();
  plTrakaIzmene(); plTekstTraka();
  if(PL.tab==='boja') return plBoja(t);
  if(PL.tab==='strana') return plSol() ? plStranaSolje(t) : plStrana(t);
  if(PL.tab==='tabak') return plSol() ? plTabakSolje(t) : plTabak(t);
  const o=plIz();
  if(!o) return plTab('strana');            // Element je siv dok ništa nije izabrano
  const vise=o.type==='activeSelection';
  let h='<section class="grupa"><span class="nalepnica">Poravnaj na stranu</span>'   // položaj, veličina i ugao idu mišem
    +'<div class="izbor pl-por">'+[['l','Levo'],['cx','Sredina levo-desno'],['d','Desno'],['g','Gore'],['cy','Sredina gore-dole'],['dn','Dole']]
      .map(([k,n])=>'<button data-por="'+k+'" data-savet="'+n+'" aria-label="Poravnaj: '+n+'">'+ikona('i-por-'+k)+'</button>').join('')+'</div>'
    +'<div><div class="red"><label>Providnost</label><span class="mono" id="pl-prov-v"></span></div>'
    +'<input type="range" min="0" max="100" step="5" data-g="p"></div></section>';
  if(!vise && o.type==='textbox'){
    h+='<hr class="crta"><section class="grupa"><span class="nalepnica">Tekst</span>'   // font, veličina, stil, poravnanje: traka iznad platna (1.29.0)
      +'<label class="cek"><input type="checkbox" id="pl-brojac" '+(o.brojac?'checked':'')+'> Brojač: broj raste za svaki komad u korpi</label></section>';
  } else if(!vise && o.type==='image'){                    // boja slike je u kartici Slika (Python, kao Ramić)
    h+='<hr class="crta"><section class="grupa"><span class="nalepnica">Slika</span>'
      +'<div class="izbor"><button id="pl-popuni">Popuni stranu</button><button id="pl-uklopi">U sigurnu zonu</button></div></section>';
  } else if(!vise && ['rect','circle','line'].includes(o.type)){
    h+='<hr class="crta"><section class="grupa">'
      +(o.type!=='line'?'<span class="nalepnica">Ispuna</span>'+plBojice('fill', o.fill, true):'')
      +'<span class="nalepnica">Ivica</span>'+plBojice('stroke', o.stroke, o.type!=='line')
      +'<div class="dvoje"><label class="polje"><span>Debljina (mm)</span><input type="number" min="0" max="20" step="0.1" data-t="sw"></label>'
      +(o.type==='rect'?'<label class="polje"><span>Zaobljenje (mm)</span><input type="number" min="0" max="100" step="0.5" data-t="rx"></label>':'')
      +'</div></section>';
  }
  if(!vise){
    const sn=o.senka;
    h+='<hr class="crta"><section class="grupa"><label class="cek"><input type="checkbox" id="pl-senka" '+(sn?'checked':'')+'> Senka</label>'
      +(sn?plBojice('senka', sn.boja)
        +'<div class="dvoje"><label class="polje"><span>Pomak desno (mm)</span><input type="number" min="-50" max="50" step="0.5" data-s="x"></label>'
        +'<label class="polje"><span>Pomak dole (mm)</span><input type="number" min="-50" max="50" step="0.5" data-s="y"></label></div>'
        +'<div class="dvoje"><label class="polje"><span>Zamućenje (mm)</span><input type="number" min="0" max="30" step="0.5" data-s="zam"></label>'
        +'<label class="polje"><span>Jačina (%)</span><input type="number" min="0" max="100" step="5" data-s="prov"></label></div>':'')
      +'</section>';
  }
  h+='<hr class="crta"><div class="izbor"><button id="pl-ogledalo" aria-label="Okreni levo-desno">Ogledalo</button><button id="pl-napred">Napred</button><button id="pl-nazad">Nazad</button>'
    +'<button id="pl-dupli">Dupliraj</button><button id="pl-brisi">Obriši</button></div>';
  t.innerHTML=h; plPanelPolja();
}
function plCss(ime){ return '\''+String(ime||'').replace(/['\\]/g,'')+'\', sans-serif'; }
function plBirajFont(dugme){
  /* spisak fontova, svaki ispisan svojim slovima (učitava se tek kad se pojavi u spisku) */
  const st=document.querySelector('.font-pop'); if(st){ st.remove(); return; }
  const o=plIz(), tek=o && o.fontFamily, g={ozi:'Ožiljak',moji:'Dodati',win:'Windows'};
  const p=document.createElement('div'); p.className='font-pop';
  p.innerHTML='<input type="text" class="font-trazi" placeholder="Traži font">'
    +'<div class="font-lista">'+PL.fontovi.map((f,i)=>(i===0||PL.fontovi[i-1].grupa!==f.grupa?'<div class="font-grupa">'+g[f.grupa]+'</div>':'')
      +'<button data-f="'+ucini(f.ime)+'" class="'+(f.ime===tek?'aktivan':'')+'" style="font-family:'+plCss(f.ime)+'">'+ucini(f.ime)+'</button>').join('')+'</div>';
  document.body.append(p);
  const r=dugme.getBoundingClientRect(), vis=Math.min(380, innerHeight-r.bottom-16);
  p.style.left=r.left+'px'; p.style.width=Math.max(r.width,240)+'px';
  if(vis>200){ p.style.top=(r.bottom+4)+'px'; p.style.maxHeight=vis+'px'; }
  else { p.style.bottom=(innerHeight-r.top+4)+'px'; p.style.maxHeight=Math.min(380, r.top-16)+'px'; }
  const lista=p.querySelector('.font-lista');
  const io=new IntersectionObserver(es=> es.forEach(e=>{ if(e.isIntersecting){ plUcitajFont(e.target.dataset.f); io.unobserve(e.target); } }), {root:lista});
  lista.querySelectorAll('[data-f]').forEach(b=> io.observe(b));
  const ak=lista.querySelector('.aktivan'); if(ak) ak.scrollIntoView({block:'center'});
  const zatvori=()=>{ io.disconnect(); p.remove(); document.removeEventListener('pointerdown', van); document.removeEventListener('keydown', esc, true); };
  const van=e=>{ if(!p.contains(e.target) && !dugme.contains(e.target)) zatvori(); };
  const esc=e=>{ if(e.key==='Escape'){ e.stopPropagation(); zatvori(); } };
  setTimeout(()=>{ document.addEventListener('pointerdown', van); document.addEventListener('keydown', esc, true); });
  lista.onclick=e=>{ const b=e.target.closest('[data-f]'); if(!b) return; zatvori(); plFont(b.dataset.f).then(()=>plPanel()); };
  const tr=p.querySelector('.font-trazi'); tr.focus();
  tr.oninput=()=>{ const q=tr.value.trim().toLowerCase();
    lista.querySelectorAll('[data-f]').forEach(b=> b.hidden=!!q && !b.dataset.f.toLowerCase().includes(q));
    lista.querySelectorAll('.font-grupa').forEach(h=>{ let n=h.nextElementSibling, ima=false;
      while(n && !n.classList.contains('font-grupa')){ if(!n.hidden) ima=true; n=n.nextElementSibling; } h.hidden=!ima; }); };
  tr.onkeydown=e=>{ if(e.key==='Enter'){ const b=[...lista.querySelectorAll('[data-f]')].find(x=>!x.hidden); if(b) b.click(); } };
}
function plOpcijeFontova(tek){
  const g={ozi:'Ožiljak',moji:'Dodati',win:'Windows'}; let h='', posl='';
  PL.fontovi.forEach(f=>{ if(f.grupa!==posl){ if(posl) h+='</optgroup>'; h+='<optgroup label="'+g[f.grupa]+'">'; posl=f.grupa; }
    h+='<option'+(f.ime===tek?' selected':'')+'>'+ucini(f.ime)+'</option>'; });
  return h+(posl?'</optgroup>':'');
}
function plPanelPolja(){
  const o=plIz(), t=$('#pl-telo'); if(!o || PL.tab!=='element' || !t.querySelector('[data-g]')) return;
  const br=o.getBoundingRect(true,true), n=plN();
  const v={x:br.left/PL_K-n, y:br.top/PL_K-n, w:br.width/PL_K, h:br.height/PL_K, r:Math.round(o.angle||0), p:Math.round((o.opacity??1)*100)};
  t.querySelectorAll('[data-g]').forEach(i=>{ if(document.activeElement!==i) i.value=Math.round(v[i.dataset.g]*10)/10; });
  const pv=$('#pl-prov-v'); if(pv) pv.textContent=v.p+' %';
  if(o.senka) t.querySelectorAll('[data-s]').forEach(i=>{ if(document.activeElement!==i)
    i.value= i.dataset.s==='prov' ? Math.round(o.senka.prov*100) : o.senka[i.dataset.s]; });
  if(o.type==='textbox') t.querySelectorAll('[data-t]').forEach(i=>{ if(document.activeElement===i) return;
    i.value={vel:Math.round(plStilKursora(o,'fontSize')*o.scaleY/PL_PT*10)/10, prored:o.lineHeight, razmak:o.charSpacing||0}[i.dataset.t]; });
  else t.querySelectorAll('[data-t]').forEach(i=>{ if(document.activeElement===i) return;
    i.value={sw:Math.round((o.stroke?o.strokeWidth:0)*o.scaleX/PL_K*10)/10, rx:Math.round((o.rx||0)*o.scaleX/PL_K*10)/10}[i.dataset.t]; });
}
function plPromeni(o, p){ o.set(p); o.setCoords(); plCv.requestRenderAll(); }
function plTekstStil(o, p){
  /* tekst: ako je deo teksta obeležen (ili je bio, pre klika na polje), stil ide samo na taj deo; inače na ceo okvir */
  const s=PL.selTekst, r = (o.isEditing && o.selectionStart<o.selectionEnd) ? {a:o.selectionStart, b:o.selectionEnd}
                         : (s && s.o===o && s.a<s.b ? s : null);
  if(r) o.setSelectionStyles(p, r.a, r.b);
  else { o.set(p); if(o.removeStyle) Object.keys(p).forEach(k=> o.removeStyle(k)); }
  if(o.initDimensions) o.initDimensions(); o.setCoords(); plCv.requestRenderAll();
}
function plStilKursora(o, k){       // vrednost na obeleženom delu (za prikaz u panelu), inače celog okvira
  const s=PL.selTekst;
  if(s && s.o===o && s.a<s.b && o.getSelectionStyles){ const st=o.getSelectionStyles(s.a, s.a+1, true)[0]; if(st && st[k]!==undefined) return st[k]; }
  return o[k];
}
function plPoljeElementa(i){
  const o=plIz(); if(!o) return;
  const v=parseFloat(String(i.value).replace(',','.')); if(isNaN(v)) return;
  if(i.dataset.g){
    const g=i.dataset.g, br=o.getBoundingRect(true,true), n=plN();
    if(g==='x') plPromeni(o,{left:o.left+(v+n)*PL_K-br.left});
    else if(g==='y') plPromeni(o,{top:o.top+(v+n)*PL_K-br.top});
    else if(g==='r') o.rotate(v), o.setCoords(), plCv.requestRenderAll();
    else if(g==='p') plPromeni(o,{opacity:Math.max(0,Math.min(100,v))/100});
    else if(v>0){
      const k=v*PL_K/(g==='w'?br.width:br.height);
      if(o.type==='textbox' && g==='w') plPromeni(o,{width:o.width*k});
      else if(['image','circle','textbox','activeSelection'].includes(o.type)) plPromeni(o,{scaleX:o.scaleX*k, scaleY:o.scaleY*k});
      else plPromeni(o, g==='w'?{scaleX:o.scaleX*k}:{scaleY:o.scaleY*k});
    }
  } else if(i.dataset.t){
    const k=i.dataset.t;
    if(k==='vel' && v>0) plTekstStil(o,{fontSize:v*PL_PT/o.scaleY});
    if(k==='prored' && v>0) plPromeni(o,{lineHeight:v});
    if(k==='razmak') plPromeni(o,{charSpacing:v});
    if(k==='sw') plPromeni(o,{strokeWidth:v*PL_K/o.scaleX, stroke:o.stroke||(v>0?'#222221':null)});
    if(k==='rx') plPromeni(o,{rx:v*PL_K/o.scaleX, ry:v*PL_K/o.scaleY});
  }
}
async function plFilter(o){
  const f={}; $$('#pl-telo [data-fil]').forEach(i=>{ f[i.dataset.fil]= i.type==='checkbox' ? i.checked : (+i.value)/100;
    if(i.type!=='checkbox') i.previousElementSibling.lastChild.textContent=i.value; });
  o.fil=f;
  const F=fabric.Image.filters, l=[];
  if(f.svetlo) l.push(new F.Brightness({brightness:f.svetlo}));
  if(f.kontrast) l.push(new F.Contrast({contrast:f.kontrast}));
  if(f.zasicenje) l.push(new F.Saturation({saturation:f.zasicenje}));
  if(f.cb) l.push(new F.Grayscale({mode:'average'}));
  o.filters=l; o.applyFilters(); plCv.requestRenderAll();
}
function plPoravnaj(k){
  const o=plIz(); if(!o) return;
  const br=o.getBoundingRect(true,true), n=plN()*PL_K, W=PL.dok.format.w*PL_K, H=PL.dok.format.h*PL_K;
  const dx={l:n-br.left, cx:n+(W-br.width)/2-br.left, d:n+W-br.width-br.left}[k], dy={g:n-br.top, cy:n+(H-br.height)/2-br.top, dn:n+H-br.height-br.top}[k];
  plPromeni(o,{left:o.left+(dx||0), top:o.top+(dy||0)}); plZabelezi();
}
function plPokrij(o, unutra){
  /* slika: popuni ceo komad sa napustom, ili stani u sigurnu zonu */
  o.rotate(0);
  const s=unutra ? Math.min((PL.dok.format.w-2*PL.dok.sigurno)*PL_K/o.width, (PL.dok.format.h-2*PL.dok.sigurno)*PL_K/o.height)
                 : Math.max(plW()/o.width, plH()/o.height);
  const c=plSredina(); o.set({scaleX:s, scaleY:s}); o.setPositionByOrigin(new fabric.Point(c.x,c.y),'center','center');
  o.setCoords(); plCv.requestRenderAll(); plZabelezi();
}
function plDupliraj(){
  const o=plIz(); if(!o) return;
  o.clone(c=>{ c.set({left:o.left+5*PL_K, top:o.top+5*PL_K, evented:true}); if(c.type==='activeSelection'){ c.canvas=plCv; c.forEachObject(x=>plCv.add(x)); c.setCoords(); plCv.setActiveObject(c); plCv.requestRenderAll(); plZabelezi(); } else plUbaci(c); }, PL_PROPS);
}
function plObrisi(){
  const o=plIz(); if(!o || o.isEditing) return;
  PL.ucitava=true; (o.type==='activeSelection'?o.getObjects():[o]).forEach(x=>plCv.remove(x)); PL.ucitava=false;
  plCv.discardActiveObject(); plCv.requestRenderAll(); plZabelezi();
}
const plTelo=$('#pl-telo');
plTelo.addEventListener('mousedown', e=>{ const o=plIz(); if(o && o.isEditing && e.target.closest('button')) e.preventDefault(); });   // tekst ostaje obeležen
plTelo.addEventListener('input', e=>{
  const i=e.target;
  if(PL.tab==='element'){
    if(i.dataset.fil) return plFilter(plIz());
    if(i.dataset.bkBirac==='senka' || i.dataset.s){ const o=plIz(); if(!o || !o.senka) return;
      if(i.dataset.s){ const v=parseFloat(String(i.value).replace(',','.')); if(isNaN(v)) return;
        o.senka={...o.senka, [i.dataset.s]: i.dataset.s==='prov' ? Math.max(0,Math.min(100,v))/100 : v}; }
      else o.senka={...o.senka, boja:i.value.toUpperCase()};
      plPrimeniSenku(o); plCv.requestRenderAll(); return; }
    if(i.dataset.bkBirac){ plPromeni(plIz(),{[i.dataset.bkBirac]:i.value.toUpperCase()}); return; }
    if(i.dataset.g || i.dataset.t) plPoljeElementa(i);
  } else plPoljeStrane(i,false);
});
plTelo.addEventListener('change', e=>{
  const i=e.target;
  if(PL.tab==='element'){
    if(i.id==='pl-font') return plFont(i.value);
    if(i.id==='pl-senka'){ const o=plIz(); if(o){ o.senka=i.checked ? {...PL_SENKA} : null; plPrimeniSenku(o); plCv.requestRenderAll(); plZabelezi(); plPanel(); } return; }
    if(i.id==='pl-brojac'){ const o=plIz(); if(o){ o.brojac=i.checked; plZabelezi(); } return; }
    plZabelezi(); return;
  }
  plPoljeStrane(i,true);
});
plTelo.addEventListener('click', async e=>{
  const b=e.target.closest('button'); if(!b) return;
  const o=plIz();
  if(PL.tab!=='element') return plSol() ? plKlikSolje(b) : plKlikStrane(b);
  if(b.dataset.h!==undefined && b.closest('[data-bk="senka"]')){ o.senka={...o.senka, boja:b.dataset.h||'#000000'};
    plPrimeniSenku(o); plCv.requestRenderAll(); plZabelezi(); plPanel(); return; }
  if(b.dataset.h!==undefined && b.closest('[data-bk]')){ const kk=b.closest('[data-bk]').dataset.bk;
    if(o.type==='textbox' && kk==='fill') plTekstStil(o,{fill:b.dataset.h||'#222221'}); else plPromeni(o,{[kk]:b.dataset.h||null}); plZabelezi(); return; }
  if(b.dataset.por) return plPoravnaj(b.dataset.por);
  if(b.dataset.ta){ plPromeni(o,{textAlign:b.dataset.ta}); plZabelezi(); return; }
  if(b.dataset.stil==='b'){ const fw=plStilKursora(o,'fontWeight'); await plUcitajFont(plStilKursora(o,'fontFamily'));
    plTekstStil(o,{fontWeight:fw==='bold'?'normal':'bold'}); plZabelezi(); plPanel(); return; }
  if(b.dataset.stil==='i'){ const fs=plStilKursora(o,'fontStyle'); await plUcitajFont(plStilKursora(o,'fontFamily'));
    plTekstStil(o,{fontStyle:fs==='italic'?'normal':'italic'}); plZabelezi(); plPanel(); return; }
  if(b.id==='pl-popuni') return plPokrij(o,false);
  if(b.id==='pl-uklopi') return plPokrij(o,true);
  if(b.id==='pl-ogledalo'){ plPromeni(o,{flipX:!o.flipX}); plZabelezi(); return; }
  if(b.id==='pl-napred') return plRed('napred');
  if(b.id==='pl-nazad') return plRed('nazad');
  if(b.id==='pl-dupli') return plDupliraj();
  if(b.id==='pl-brisi') return plObrisi();
  if(b.id==='pl-dodaj-font') return $('#pl-font-fajl').click();
  if(b.id==='pl-font') return plBirajFont(b);
});
/* ---------- traka za tekst (1.29.0): uobičajene ikonice kao u Wordu i Canvi, iznad platna dok je izabran tekst ---------- */
const PL_TA=[['left','i-ta-l','Levo (Ctrl+L)'],['center','i-ta-c','Sredina (Ctrl+E)'],['right','i-ta-r','Desno (Ctrl+R)'],['justify','i-ta-j','Obostrano (Ctrl+J)']];
const PL_ST=[['b','i-b','Podebljano (Ctrl+B)'],['i','i-i','Kurziv (Ctrl+I)'],['u','i-u','Podvučeno (Ctrl+U)'],['s','i-s','Precrtano']];
function plTekstTraka(){
  const tr=$('#pl-tekst'); if(!tr) return;
  const o=plIz(), ok=o && o.type==='textbox' && !PL.krop;
  if(tr.hidden===ok) PL.bezUklapanja=true;            // pojava/nestanak trake menja visinu površi, a zum ostaje isti
  tr.hidden=!ok; if(!ok){ PL.trakaZa=null; return; }
  if(PL.trakaZa!==o){
    PL.trakaZa=o;
    tr.innerHTML='<button class="pl-font-dugme" id="pl-t-font"><span></span>'+ikona('i-dole')+'</button>'
      +'<button class="mini" id="pl-t-font-dodaj" data-savet="Dodaj font" aria-label="Dodaj font">'+ikona('i-plus')+'</button>'
      +'<input type="number" min="4" max="400" step="0.5" data-tt="vel" aria-label="Veličina (pt)" data-savet="Veličina slova (pt)">'
      +'<span class="crtica"></span>'
      +'<button class="mini boja-teksta" id="pl-t-boja" data-savet="Boja teksta" aria-label="Boja teksta">'+ikona('i-boja-teksta')+'<i></i></button>'
      +PL_ST.map(([k,ik,n])=>'<button class="mini" data-ts="'+k+'" data-savet="'+n+'" aria-label="'+n+'">'+ikona(ik)+'</button>').join('')
      +'<span class="crtica"></span>'
      +PL_TA.map(([k,ik,n])=>'<button class="mini" data-tta="'+k+'" data-savet="'+n+'" aria-label="'+n+'">'+ikona(ik)+'</button>').join('')
      +'<span class="crtica"></span>'
      +'<label class="malo-polje" data-savet="Prored">'+ikona('i-prored')+'<input type="number" min="0.6" max="3" step="0.05" data-tt="prored" aria-label="Prored"></label>'
      +'<label class="malo-polje" data-savet="Razmak slova">'+ikona('i-razmak-slova')+'<input type="number" min="-200" max="1000" step="10" data-tt="razmak" aria-label="Razmak slova"></label>';
  }
  const f=plStilKursora(o,'fontFamily')||'', fb=tr.querySelector('#pl-t-font');
  fb.querySelector('span').textContent=f; fb.style.fontFamily=plCss(f);
  const st={b:plStilKursora(o,'fontWeight')==='bold', i:plStilKursora(o,'fontStyle')==='italic',
            u:!!plStilKursora(o,'underline'), s:!!plStilKursora(o,'linethrough')};
  tr.querySelectorAll('[data-ts]').forEach(x=> x.classList.toggle('aktivan', st[x.dataset.ts]));
  tr.querySelectorAll('[data-tta]').forEach(x=> x.classList.toggle('aktivan', o.textAlign===x.dataset.tta));
  tr.querySelector('#pl-t-boja').style.setProperty('--b', plStilKursora(o,'fill')||'#222221');
  const v={vel:Math.round(plStilKursora(o,'fontSize')*o.scaleY/PL_PT*10)/10, prored:o.lineHeight, razmak:o.charSpacing||0};
  tr.querySelectorAll('[data-tt]').forEach(i=>{ if(document.activeElement!==i) i.value=v[i.dataset.tt]; });
}
async function plTekstAkcija(k){
  const o=plIz(); if(!o || o.type!=='textbox') return;
  if(k==='b'||k==='i') await plUcitajFont(plStilKursora(o,'fontFamily'));
  if(k==='b') plTekstStil(o,{fontWeight:plStilKursora(o,'fontWeight')==='bold'?'normal':'bold'});
  if(k==='i') plTekstStil(o,{fontStyle:plStilKursora(o,'fontStyle')==='italic'?'normal':'italic'});
  if(k==='u') plTekstStil(o,{underline:!plStilKursora(o,'underline')});
  if(k==='s') plTekstStil(o,{linethrough:!plStilKursora(o,'linethrough')});
  plZabelezi(); plTekstTraka();
}
function plBojaTekstaPop(dugme){
  const st=document.querySelector('.boja-pop'); if(st){ st.remove(); return; }
  const o=plIz(); if(!o) return;
  const p=document.createElement('div'); p.className='boja-pop'; p.innerHTML=plBojice('fill', plStilKursora(o,'fill'));
  document.body.append(p);
  const r=dugme.getBoundingClientRect(); p.style.left=Math.min(r.left, innerWidth-p.offsetWidth-8)+'px'; p.style.top=(r.bottom+6)+'px';
  p.addEventListener('mousedown', e=>{ if(!e.target.closest('input')) e.preventDefault(); });   // tekst ostaje obeležen
  p.onclick=e=>{ const b=e.target.closest('[data-h]'); if(!b) return; plTekstStil(o,{fill:b.dataset.h||'#222221'}); plZabelezi(); plTekstTraka(); p.remove(); };
  p.oninput=e=>{ if(e.target.type==='color'){ plTekstStil(o,{fill:e.target.value.toUpperCase()}); plTekstTraka(); } };
  p.onchange=e=>{ if(e.target.type==='color') plZabelezi(); };
  setTimeout(()=> document.addEventListener('pointerdown', function z(e){ if(p.contains(e.target)||dugme.contains(e.target)) return;
    p.remove(); document.removeEventListener('pointerdown', z); }));
}
(()=>{ const tr=$('#pl-tekst'); if(!tr) return;
  tr.addEventListener('mousedown', e=>{ if(e.target.closest('button')) e.preventDefault(); });   // klik na dugme ne gasi obeležen deo teksta
  tr.addEventListener('click', e=>{ const b=e.target.closest('button'); if(!b) return; const o=plIz(); if(!o) return;
    if(b.dataset.ts) return plTekstAkcija(b.dataset.ts);
    if(b.dataset.tta){ plPromeni(o,{textAlign:b.dataset.tta}); plZabelezi(); plTekstTraka(); return; }
    if(b.id==='pl-t-boja') return plBojaTekstaPop(b);
    if(b.id==='pl-t-font') return plBirajFont(b);
    if(b.id==='pl-t-font-dodaj') return $('#pl-font-fajl').click(); });
  tr.addEventListener('input', e=>{ const i=e.target; if(!i.dataset.tt) return; const o=plIz(); if(!o) return;
    const v=parseFloat(String(i.value).replace(',','.')); if(isNaN(v)) return;
    if(i.dataset.tt==='vel' && v>0) plTekstStil(o,{fontSize:v*PL_PT/o.scaleY});
    if(i.dataset.tt==='prored' && v>0) plPromeni(o,{lineHeight:v});
    if(i.dataset.tt==='razmak') plPromeni(o,{charSpacing:v}); });
  tr.addEventListener('change', e=>{ if(e.target.dataset.tt) plZabelezi(); });
})();
document.addEventListener('keydown', e=>{   // prečice kao u Wordu, dok je izabran tekst u editoru
  if(!(e.ctrlKey||e.metaKey) || e.altKey || !ED()) return;
  const o=plIz(); if(!o || o.type!=='textbox') return;
  if(/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) && document.activeElement!==o.hiddenTextarea) return;
  const k=e.key.toLowerCase(), st={b:'b',i:'i',u:'u'}[k], ta={l:'left',e:'center',r:'right',j:'justify'}[k];
  if(st){ e.preventDefault(); plTekstAkcija(st); }
  else if(ta && !e.shiftKey){ e.preventDefault(); plPromeni(o,{textAlign:ta}); plZabelezi(); plTekstTraka(); }
}, true);
async function plFont(ime){
  const o=plIz(); if(!o) return;
  await plUcitajFont(ime);
  plTekstStil(o,{fontFamily:ime}); plZabelezi();
}
$('#pl-font-fajl').onchange=async e=>{
  const f=e.target.files[0]; e.target.value=''; if(!f) return;
  const fd=new FormData(); fd.append('fajl', f);
  const r=await (await fetch('/api/prelom/font',{method:'POST', body:fd})).json();
  if(!r.ok){ poruka(r.poruka||'Font nije dodat.','Font'); return; }
  PL.fontovi=r.fontovi; plPanel();
};

/* ---------- kartica Strana ---------- */
function plStrana(t){
  const d=PL.dok, f=d.format, usp=f.h>=f.w;
  t.innerHTML='<section class="grupa"><span class="nalepnica">Format</span><div class="pl-formati">'
    +PL.formati.map(x=>{ const ak=x.ime===f.ime;
      return '<button class="sporedno'+(ak?' aktivan':'')+'" data-fmt="'+x.ime+'">'+x.ime+'<span class="mono">'+x.w+'×'+x.h+'</span></button>'; }).join('')+'</div>'
    +'<div class="dvoje"><label class="polje"><span>Širina (mm)</span><input type="number" min="20" max="450" step="1" data-s="w" value="'+f.w+'"></label>'
    +'<label class="polje"><span>Visina (mm)</span><input type="number" min="20" max="450" step="1" data-s="h" value="'+f.h+'"></label></div>'
    +'<div class="izbor"><button data-or="u" class="'+(usp?'aktivan':'')+'">Uspravno</button><button data-or="p" class="'+(!usp?'aktivan':'')+'">Položeno</button></div></section>'
    +'<hr class="crta"><section class="grupa"><span class="nalepnica">Pozadina</span>'+plBojice('poz', plBezPozadine(), true)+'</section>'
    +'<hr class="crta"><section class="grupa"><div class="dvoje">'
    +'<label class="polje"><span>Sigurna zona (mm)</span><input type="number" min="0" max="20" step="0.5" data-s="sigurno" value="'+d.sigurno+'"></label></div></section>'
    +(PL.strana==='ledja' && plCv.getObjects().length?'<hr class="crta"><button class="sporedno" id="pl-bez-ledja">Obriši poleđinu</button>':'');
}
async function plPreformatiraj(w, h, ime){
  PL.dok.format={ime, w, h};                       // objekti ostaju na mestu od gornjeg levog ugla
  if(PL.menja<0) PL.izm[PL.mod]=true;
  plCv.setDimensions({width:plW(), height:plH()}); plUklopi(); plSnimi(); plPanel(); plOpis();
}
function plPomeriSve(d){ plCv.getObjects().forEach(o=>{ o.set({left:o.left+d, top:o.top+d}); o.setCoords(); }); }
function plKlikStrane(b){
  if(b.dataset.fmt){ const x=PL.formati.find(f=>f.ime===b.dataset.fmt);   // format dolazi u svojoj orijentaciji (vizitka položeno)
    return plPreformatiraj(x.w,x.h,x.ime); }
  if(b.dataset.or){ const f=PL.dok.format, usp=f.h>=f.w; if((b.dataset.or==='u')!==usp) plPreformatiraj(f.h,f.w,f.ime); return; }
  if(b.dataset.h!==undefined && b.closest('[data-bk="poz"]')){ plCv.backgroundColor=b.dataset.h||'#FFFFFF'; plCv.requestRenderAll(); plZabelezi(); plPanel(); return; }
  if(b.id==='pl-bez-ledja'){ potvrdi('Obrisati sve sa poleđine?','Poleđina','Obriši').then(da=>{ if(!da) return;
    plCv.getObjects().slice().forEach(o=>plCv.remove(o)); plCv.backgroundColor='#FFFFFF'; plZabelezi(); plPanel(); }); return; }
  if(b.dataset.p){ PL.dok.tabak.papir=b.dataset.p; plSnimi(); plPanel(); return; }
  if(b.dataset.tstr){ PL.tabakStrana=b.dataset.tstr; plPanel(); return; }
  if(b.id==='pl-uklopi-list'){ const sk=plUklopiSkala();
    if(sk>=1){ poruka('Umanjenjem ne staje više komada na ovaj list.', 'Tabak'); return; }
    PL.dok.tabak.skala=sk; plSnimi(); plPanel(); const R=plRaspored();
    poruka('Komad je umanjen na '+plBr(sk*100,1)+' % da na list stane '+(R?R.n:'')+'. Ceo dizajn je umanjen srazmerno, zajedno sa napustom i sigurnom zonom. '
      +'Proveri još jednom dizajn: da tekst nije premali i da ništa važno nije preblizu ivice.', 'Uklopi u list'); return; }
  if(b.id==='pl-skala-vrati'){ PL.dok.tabak.skala=1; plSnimi(); plPanel(); return; }
}
function plPoljeStrane(i, kraj){
  if(i.dataset.sol) return plPoljeSolje(i, kraj);
  const d=PL.dok, k=i.dataset.s;
  if(i.dataset.bkBirac==='poz'){ plCv.backgroundColor=i.value.toUpperCase(); plCv.requestRenderAll(); if(kraj){ plZabelezi(); } return; }
  if(!k) return;
  if(k==='vodice'){ d.vodice=i.checked; plCv.requestRenderAll(); plSnimi(); return; }
  if(k==='marke'){ d.tabak.marke=i.checked; plSnimi(); if(kraj) plPanel(); return; }
  if(k==='marke_unutra'){ d.tabak.marke_unutra=i.checked; plSnimi(); if(kraj) plPanel(); return; }
  if(k==='zajednicki'){ d.tabak.zajednicki=i.checked; plSnimi(); plPanel(); return; }
  const v=parseFloat(String(i.value).replace(',','.')); if(isNaN(v) || v<0 || !kraj) return;
  if(k==='w' || k==='h'){ if(v>=20) plPreformatiraj(k==='w'?v:d.format.w, k==='h'?v:d.format.h, 'Ručno'); return; }
  if(k==='napust'){ const dd=(v-d.napust)*PL_K; plPomeriSve(dd);
    const dr=PL.strana==='lice'?'ledja':'lice', ds=d.strane[dr];      // i druga strana, da ostane poravnata sa licem
    (ds.fabric&&ds.fabric.objects||[]).forEach(o=>{ o.left+=dd; o.top+=dd; });
    (ds.scena.objekti||[]).forEach(o=>{ o.cx+=dd/PL_K; o.cy+=dd/PL_K; });
    d.napust=v;
    plCv.setDimensions({width:plW(), height:plH()}); plUklopi(); plZabelezi(); plSnimi(); plOpis(); if(PL.tab==='tabak') plPanel(); return; }
  if(k==='sigurno'){ d.sigurno=v; plCv.requestRenderAll(); plLenjir(); plSnimi(); return; }
  if(['kolicina','razmak','margina'].includes(k)){ d.tabak[k]= k==='kolicina'?Math.max(1,Math.round(v)):v; plSnimi(); plPanel(); }
}

/* ---------- kartica Tabak (raspored računa i server; ovo je samo prikaz) ---------- */
function plRaspored(){
  const d=PL.dok, P=PL.papiri.find(p=>p.id===d.tabak.papir)||PL.papiri[0], sk=d.tabak.skala||1, n=d.napust*sk, m=d.tabak.margina;
  const g=d.tabak.zajednicki ? -2*n : d.tabak.razmak;      // zajednički rez: komadi dele liniju reza (kao prelom.raspored)
  const w=(d.format.w+2*d.napust)*sk, h=(d.format.h+2*d.napust)*sk, rub=d.tabak.marke?5:0; let R=null;
  for(const [pw,ph] of [[P.w,P.h],[P.h,P.w]]) for(const rot of [false,true]){
    const a=rot?h:w, b=rot?w:h, k=Math.floor((pw-2*m-2*rub+g)/(a+g)), r=Math.floor((ph-2*m-2*rub+g)/(b+g));
    if(k>0 && r>0 && (!R || k*r>R.n)) R={pw,ph,rot,k,r,a,b,n:k*r};
  }
  if(R){ R.g=g; R.ox=(R.pw-(R.k*R.a+(R.k-1)*g))/2; R.oy=(R.ph-(R.r*R.b+(R.r-1)*g))/2; R.tabaka=Math.ceil(d.tabak.kolicina/R.n); }
  return R;
}
function plUklopiSkala(){   // isto kao prelom.uklopi_skala: umanji komad da stane koliko bi bez napusta i margina (A6 na A4 → 4)
  const d=PL.dok, t=d.tabak, P=PL.papiri.find(p=>p.id===t.papir)||PL.papiri[0], n=d.napust, m=t.margina, rub=t.marke?5:0;
  const st=t.skala; t.skala=1; const R0=plRaspored(); t.skala=st; const imamo=R0?R0.n:0;
  let best=1;
  for(const [pw,ph] of [[P.w,P.h],[P.h,P.w]]) for(const rot of [false,true]){
    const cw=rot?d.format.h:d.format.w, ch=rot?d.format.w:d.format.h, k=Math.floor(pw/cw+1e-9), r=Math.floor(ph/ch+1e-9);
    if(k*r<=imamo || k<=0 || r<=0) continue;
    const uw=pw-2*m-2*rub, uh=ph-2*m-2*rub, g=t.razmak;
    let s=t.zajednicki ? Math.min(uw/(k*cw+2*n), uh/(r*ch+2*n)) : Math.min((uw-(k-1)*g)/(k*(cw+2*n)), (uh-(r-1)*g)/(r*(ch+2*n)));
    s=Math.floor(s*1000)/1000;
    if(s>=.3 && s<1 && (best===1 || s>best)) best=s;
  }
  return best;
}
async function plTabak(t){
  const d=PL.dok, R=plRaspored(), obe=PL.strana==='ledja' ? plCv.getObjects().length>0 : !!(d.strane.ledja.scena.objekti||[]).length;
  const src=plSlicica({format:'jpeg', quality:.8, multiplier:Math.min(1, 300/(plW()*PL.zum))});
  let svg='<p class="poruka">Format sa napustom ne staje na ovaj tabak.</p>';
  if(R){
    let el='', mk='';
    for(let i=0;i<R.k;i++) for(let j=0;j<R.r;j++){
      const x=R.ox+i*(R.a+R.g), y=R.oy+j*(R.b+R.g);
      el+= R.rot ? '<image href="'+src+'" width="'+R.b+'" height="'+R.a+'" preserveAspectRatio="none" transform="translate('+(x+R.a)+' '+y+') rotate(90)"/>'
                 : '<image href="'+src+'" x="'+x+'" y="'+y+'" width="'+R.a+'" height="'+R.b+'" preserveAspectRatio="none"/>';
    }
    svg='<svg class="pl-tabak" viewBox="-4 -4 '+(R.pw+8)+' '+(R.ph+8)+'"><rect width="'+R.pw+'" height="'+R.ph+'" fill="#fff" stroke="rgba(0,0,0,.25)" stroke-width=".5"/>'+el+'</svg>';
  }
  const P=PL.papiri.find(p=>p.id===d.tabak.papir);
  t.innerHTML='<section class="grupa"><span class="nalepnica">Tabak</span><div class="izbor">'
    +PL.papiri.map(p=>'<button data-p="'+p.id+'" class="'+(d.tabak.papir===p.id?'aktivan':'')+'">'+p.ime+'</button>').join('')+'</div>'
    +'<div class="izbor" id="pl-tabak-strana"><button data-tstr="lice" class="'+(PL.tabakStrana!=='ledja'?'aktivan':'')+'">Lice</button>'
    +'<button data-tstr="ledja" class="'+(PL.tabakStrana==='ledja'?'aktivan':'')+'">Poleđina</button></div>'
    +(R ? '<img class="pl-tabak pl-tabak-sl" id="pl-tabak-sl" alt="" style="aspect-ratio:'+R.pw+'/'+R.ph+'">' : svg)
    +'<div class="red"><span>Po tabaku</span><b class="mono">'+(R?R.n:0)+'</b></div>'
    +'<div class="red"><span>Tabaka</span><b class="mono">'+(R?R.tabaka:'—')+(obe?' × 2 strane':'')+'</b></div>'
    +(P && !P.stampa?'<span class="pl-sitno">'+P.ime+' ide samo u PDF (štamparija).</span>':'')+'</section>'
    +'<hr class="crta"><section class="grupa"><div class="dvoje">'
    +'<label class="polje"><span>Napust (mm)</span><input type="number" min="0" max="10" step="0.5" data-s="napust" value="'+d.napust+'"></label>'
    +'<label class="polje"><span>Margina (mm)</span><input type="number" min="0" max="20" step="0.5" data-s="margina" value="'+d.tabak.margina+'"></label></div>'
    +'<label class="cek"><input type="checkbox" data-s="zajednicki" '+(d.tabak.zajednicki?'checked':'')+'> Zajednički rez</label>'
    +((d.tabak.skala||1)<1
      ? '<div class="red"><span>Umanjeno na '+plBr((d.tabak.skala)*100,1)+' %</span><button class="sporedno" id="pl-skala-vrati">Vrati 100 %</button></div>'
      : '<button class="sporedno" id="pl-uklopi-list">Uklopi u list</button>')
    +(d.tabak.zajednicki?'':'<div class="dvoje"><label class="polje"><span>Razmak (mm)</span><input type="number" min="0" max="20" step="0.5" data-s="razmak" value="'+d.tabak.razmak+'"></label></div>')
    +'<label class="cek"><input type="checkbox" data-s="marke" '+(d.tabak.marke?'checked':'')+'> Marke za sečenje</label>'
    +(d.tabak.marke && !d.tabak.zajednicki ? '<label class="cek"><input type="checkbox" data-s="marke_unutra" '+(d.tabak.marke_unutra!==false?'checked':'')+'> Uglovi i između komada</label>' : '')+'</section>'
    +'<section class="grupa" id="pl-provera"></section>';
  await plSnimi(true);
  const il=$('#pl-tabak-sl');         // lice i poleđina iz PDF-a, tačno kako idu u štampač — ne zavisi od strane otvorene u editoru
  if(il) il.src='/api/prelom/pregled?izvor=ova&modul='+PL.mod+'&strana='+(PL.tabakStrana==='ledja'?'ledja':'lice')+'&t='+Date.now();
  const r=await (await fetch('/api/prelom/provera',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({dok:PL.dok})})).json();
  PL.upozorenja=r.upozorenja||[];
  const p=$('#pl-provera'); if(p && PL.tab==='tabak')
    p.innerHTML=PL.upozorenja.map(u=>'<div class="pl-upoz"><svg class="ik"><use href="#i-pazi"/></svg><span>'+ucini(u)+'</span></div>').join('');
}

/* ---------- štampa, PDF, biblioteka ---------- */
$$('#pl-strane button').forEach(b=> b.onclick=()=>{ if(b.dataset.s!==PL.strana) plPostaviStranu(b.dataset.s); });
async function plProvera(){
  plSnimi(false); await plSnimi(true);
  return await (await fetch('/api/prelom/provera',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})).json();
}
function okretanjeSlika(){   // 1.32.1: tri koraka za L18050 (zadnji ulaz); označena ivica zavisi od „Poleđina izlazi naopako“
  const dno=!!($('#p-ledja-180')||{}).checked;            // true: dno stranice ulazi prvo (prirodan pokret: ivica bliža štampaču)
  const ey=dno?118:20, N='var(--naglasak)';
  const list=(x, prazna)=>'<rect x="'+x+'" y="20" width="70" height="98" rx="2" fill="#fff" stroke="currentColor" stroke-width="1.5"'+(prazna?' stroke-dasharray="4 3"':'')+'/>'
    +(prazna?'':'<text x="'+(x+35)+'" y="82" text-anchor="middle" font-size="40" font-weight="700" fill="#2E2A24">1</text>')
    +'<line x1="'+x+'" y1="'+ey+'" x2="'+(x+70)+'" y2="'+ey+'" stroke="'+N+'" stroke-width="5" stroke-linecap="round"/>';
  const T=(x,t)=>'<text x="'+x+'" y="146" text-anchor="middle" font-size="11.5" fill="currentColor">'+t+'</text>';
  const K=(x,n)=>'<circle cx="'+x+'" cy="8" r="8" fill="'+N+'"/><text x="'+x+'" y="12" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">'+n+'</text>';
  return '<svg class="okreni-slika" viewBox="0 0 470 156" aria-hidden="true">'
    +K(16,1)+list(20,false)+T(55,'izvadi listove')
    +'<path d="M104 62c14-14 30-14 44 0" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M142 55l6 7-9 2" fill="none" stroke="currentColor" stroke-width="1.6"/>'
    +'<text x="126" y="84" text-anchor="middle" font-size="10" fill="currentColor">kao stranicu</text><text x="126" y="96" text-anchor="middle" font-size="10" fill="currentColor">knjige</text>'
    +K(164,2)+list(168,true)+T(203,'prazna strana gore')
    +'<path d="M252 69h22m-6-6 6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.6"/>'
    // 3: L18050 spreda — kućište, zadnji ulaz iza, list stoji u ulazu označenom ivicom dole, prazna strana ka tebi
    +K(292,3)
    +'<rect x="296" y="96" width="136" height="32" rx="6" fill="currentColor" opacity=".9"/>'
    +'<rect x="330" y="119" width="68" height="5" rx="2" fill="var(--papir)" opacity=".6"/>'
    +'<rect x="335" y="36" width="58" height="58" rx="2" fill="#fff" stroke="currentColor" stroke-width="1.5" stroke-dasharray="4 3"/>'
    +'<line x1="335" y1="94" x2="393" y2="94" stroke="'+N+'" stroke-width="5" stroke-linecap="round"/>'
    +'<path d="M364 22v8m-5-5 5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.6"/>'
    +T(364,'zadnji ulaz, prazna ka tebi')+'</svg>';
}
function pitajOkretanje(dugme){   // slika kako se list okreće za poleđinu (1.30.2, slika 1.32.1)
  return new Promise(res=>{ const d=$('#dij-okreni');
    const dno=!!($('#p-ledja-180')||{}).checked;
    $('#okreni-slika').innerHTML=okretanjeSlika();
    $('#okreni-tekst').textContent='Okreni listove kao stranicu knjige i vrati ih u zadnji ulaz, praznom stranom prema sebi. '
      +(dno ? 'Prva ulazi označena ivica — dno stranice, ona koja je bila bliže štampaču.' : 'Prva ulazi označena ivica — vrh stranice.');
    $('#okreni-da').textContent=dugme||'Štampaj poleđinu';
    $('#okreni-da').onclick=()=>{ d.close(); res(true); }; $('#okreni-ne').onclick=()=>{ d.close(); res(false); };
    d.showModal(); });
}
$('#okretanje-probni').onclick=async ()=>{
  let r=await JSONP('/api/prelom/okretanje',{strana:'lice'});
  if(!r.ok){ poruka(r.poruka||'Nije odštampano.','Obostrana štampa'); return; }
  if(!await pitajOkretanje('Štampaj dvojku')) return;
  r=await JSONP('/api/prelom/okretanje',{strana:'ledja'});
  if(!r.ok){ poruka(r.poruka||'Nije odštampano.','Obostrana štampa'); return; }
  await pitajRezultatOkretanja();
};
async function pitajRezultatOkretanja(){   // posle probnog lista: jedno pitanje, app sama podesi okretanje (1.30.4)
  const d=$('#dij-rezultat'); d.showModal();
  const izbor=await new Promise(res=>{ $('#rez-dobro').onclick=()=>res('dobro'); $('#rez-naopako').onclick=()=>res('naopako'); $('#rez-ne').onclick=()=>res(null); });
  d.close(); if(!izbor) return;
  if(izbor==='naopako'){
    const sad=!!$('#p-ledja-180').checked; $('#p-ledja-180').checked=!sad; await sacuvajApp();
    poruka('Zapamćeno: poleđina se odsad okreće za 180°. Pusti probni list još jednom da proveriš.','Obostrana štampa');
  } else poruka('Okretanje je dobro podešeno.','Obostrana štampa');
}
/* ---------- štampa: prozor „Pre štampe“ je zajednički (deo_skripta: otvoriStampu); ovde samo redosled strana ---------- */
let PL_PROV=null;
$('#pl-stampaj').onclick=()=> otvoriStampu();
async function plStampajPosao(p){
  const st=$('#s-strane').value||'obe', redom= st==='obe' ? ((PL_PROV&&PL_PROV.ledja)?['lice','ledja']:['lice']) : [st];
  let r, ukupno=0;
  for(const [i,strana] of redom.entries()){
    if(i>0 && !await pitajOkretanje())
      return {ok:true, tekst:'Odštampano lice: '+ukupno+' tabak(a).'};
    r=await JSONP('/api/prelom/stampaj',{...p, strana});
    if(!r.ok) return r;
    ukupno=r.listova||ukupno;
  }
  r.tekst='Poslato na štampač: '+(r.listova||1)+' tabak(a)'+(redom.length>1?' po strani':'')+'.'+((r.upozorenja||[]).length?'\n'+r.upozorenja.join('\n'):'');
  return r;
}

/* ---------- korpa: dodaj, izmeni stavku ---------- */
const plKlon=x=>JSON.parse(JSON.stringify(x));
function plNazivStavke(){
  if(PL.dok.ime) return PL.dok.ime;                 // priprema iz biblioteke: njeno ime
  const sl=plCv.getObjects().find(o=>o.type==='image' && o.ime);
  return sl ? sl.ime : (plSol()?'Šolja':PL.dok.format.ime);
}
function plTekstovi(dok){   // tekstovi obe strane (za ime stavke u korpi)
  const t=[]; ['lice','ledja'].forEach(s=>((dok.strane[s].fabric||{}).objects||[]).forEach(o=>{ if(o.text) t.push(o.text.replace(/\s+/g,' ').trim()); }));
  return t;
}
function plRazlika(a, b){ const u=new Set(plTekstovi(b)); const r=plTekstovi(a).find(x=>x && !u.has(x)); return r ? (r.length>24 ? r.slice(0,23)+'…' : r) : ''; }
function plDodajUKorpu(osnova, dok){   // 1.31.2: ime nosi ono po čemu se razlikuje od prethodne stavke iste pripreme
  const pre=[...KORPA].reverse().find(x=>x.osnova===osnova && x.dok);
  let naziv=osnova;
  if(pre){
    const r=plRazlika(dok, pre.dok); if(r) naziv=osnova+' · '+r;
    if(!pre.preimenovana && pre.naziv===osnova){ const r0=plRazlika(pre.dok, dok); if(r0) pre.naziv=osnova+' · '+r0; }
  }
  if(KORPA.some(x=>x.naziv===naziv)){ let k=2; while(KORPA.some(x=>x.naziv===naziv+' ('+k+')')) k++; naziv+=' ('+k+')'; }
  return naziv;
}
$('#pl-korpa').onclick=()=>{
  const n=Math.max(1,+$('#pl-kop').value||1), br=plCv.getObjects().find(o=>o.brojac && /\d/.test(o.text||''));
  plSnimi(false);
  const osnova=plNazivStavke();
  if(PL.menja>=0){   // 1.31.2: otvorena stavka korpe ostaje kakva je bila, izmena ide kao nova stavka i ona je sad otvorena
    const dok=plKlon(PL.dok);
    KORPA.push({id:uid(), kom:n, osnova, naziv:plDodajUKorpu(osnova, dok), dok});
    PL.menja=KORPA.length-1; sacuvajKorpu(); crtajKorpu(); plTrakaIzmene(); plDugmad(); return;
  }
  const naziv=osnova;
  if(!br){ const dok=plKlon(PL.dok); KORPA.push({id:uid(), kom:n, osnova, naziv:plDodajUKorpu(osnova, dok), dok}); }
  else {                                  // brojač: svaki komad je svoja stavka sa svojim brojem
    const m=br.text.match(/\d+/), sirina=m[0].length, start=parseInt(m[0],10), fmt=v=>String(v).padStart(sirina,'0');
    for(let i=0;i<n;i++){
      br.set('text', br.text.replace(/\d+/, fmt(start+i))); br.initDimensions(); plSnimi(false);
      KORPA.push({id:uid(), kom:1, broj:fmt(start+i), naziv, dok:plKlon(PL.dok)});
    }
    br.set('text', br.text.replace(/\d+/, fmt(start+n))); br.initDimensions(); plCv.requestRenderAll(); plZabelezi();
  }
  $('#pl-kop').value=PL.dok.tabak.kolicina||1;
  sacuvajKorpu(); plDugmad();
};
async function plIzKorpe(i){
  if(PL.menja<0){ plSnimi(false); await plSnimi(true); PL.pre=plKlon(PL.dok); }
  PL.menja=i; PL.dok=plKlon(KORPA[i].dok);
  crtajKorpu(); await plPostaviStranu('lice', true); plDugmad();
}
async function plKrajIzmene(vrati){
  const i=PL.menja; if(i<0) return;
  if(vrati){ plSnimi(false); KORPA[i].dok=plKlon(PL.dok); }
  PL.menja=-1; PL.dok=PL.pre; PL.pre=null;
  await sacuvajKorpu(); await plPostaviStranu('lice', true); plDugmad(); plSnimi(true);
}

async function plSacuvaj(kao){      // true kad je sačuvano; već sačuvana priprema se čuva bez pitanja (1.35.1), „kao“ = Sačuvaj kao…
  if(!plImaSadrzaj()) return false;
  const deli=plImeUDrugomTabu(PL.dok.ime);           // 1.40.2: ista priprema u dva taba se ne prepisuje bez pitanja
  const odg=(PL.dok.ime && !kao && PL.menja<0 && !deli) ? {naziv:PL.dok.ime, prepisi:PL.dok.ime, projekat:null}
    : kao ? await pitajNaziv(PL.dok.ime ? PL.dok.ime+' (kopija)' : (plSol()?'Šolja':PL.dok.format.ime+' prelom'), null, 'priprema')   // Sačuvaj kao…: uvek nova
    : await pitajNaziv(plSol()?'Šolja':PL.dok.format.ime+' prelom', PL.menja<0 ? PL.dok.ime||null : null, 'priprema'); if(!odg) return false;
  const {naziv, prepisi, projekat}=odg;
  plSnimi(false); await plSnimi(true);
  const r=await JSONP(PL.api+'/sacuvaj',{naziv, prepisi, projekat});
  if(!r.ok){ poruka(r.poruka||'Priprema nije sačuvana.'); return false; }
  PL.dok.ime=r.fascikla; PL.izm[PL.mod]=false; plOpis(); plSnimi(true);
  const t=tabT(PL.mod);                              // drugi tab sa istim imenom više nije ta priprema na disku
  t.lista.forEach((x,i)=>{ if(i!==t.akt && x.dok && x.dok.ime===r.fascikla){ x.dok.ime=''; x.izm=true; } });
  tabUhvati(); tabSacuvaj();
  oznaciUBiblioteci(r.fascikla, projekat);
  tabCrtaj(); return true;
}
function plImeUDrugomTabu(ime){
  if(!ime || typeof tabT!=='function') return false;
  const t=tabT(PL.mod); return t.lista.some((x,i)=> i!==t.akt && x.dok && x.dok.ime===ime);
}
$('#pl-sacuvaj').onclick=()=> plSacuvaj();
async function plPreZamene(){       // pre nego što se tekuća priprema zameni drugom: sme li?
  if(!PL.izm[PL.mod] || PL.menja>=0 || !plImaSadrzaj()) return true;
  const o=await pitajCuvanje(PL.dok.ime);
  if(o==='ne') return true;
  if(o==='sacuvaj') return await plSacuvaj();
  return false;
}
async function plOtvori(put){
  const ime=String(put||'').split(/[\\/]/).pop(), t=tabT(PL.mod);   // 1.32.0: već otvorena priprema -> njen tab
  const j=ime ? t.lista.findIndex((x,i)=> (i===t.akt ? PL.dok.ime : (x.dok||{}).ime)===ime) : -1;
  if(j>=0){ await tabIdi(j); return; }
  if(plImaSadrzaj() || PL.dok.ime || PL.menja>=0){ if(!await tabNovi()) return; }   // tekuća ostaje u svom tabu
  else if(!await plPreZamene()) return;
  clearTimeout(tPrelom);                           // zakazano slanje starog dokumenta ne sme da ga vrati
  const r=await JSONP(PL.api+'/otvori',{put});
  if(!r.ok){ poruka(r.poruka||'Ne mogu da otvorim tu pripremu.'); return; }
  PL.dok=r.dok; PL.undo={}; PL.redo={}; PL.izm[PL.mod]=false;
  $('#pl-kop').value=PL.dok.tabak.kolicina||1;
  await povuci(); crtajRed(); await plPostaviStranu('lice', true);
  if(PL.dok.stari) await plIzStarog(PL.dok.stari);
  tabUhvati(); tabSacuvaj(); tabCrtaj();
}
async function plPrazanEditor(){   // prazna priprema, bez pitanja (1.31.1: posle izbacivanja stavke koja je otvorena)
  const d=PL.dok, prazna=()=>({scena:{pozadina:'#FFFFFF', objekti:[]}, fabric:null});
  PL.dok={...d, ime:'', strane:{lice:prazna(), ledja:prazna()}, tabak:{...d.tabak, kolicina:1}};
  delete PL.dok.stari;
  PL.undo={}; PL.redo={}; PL.izm[PL.mod]=false; $('#pl-kop').value=1;
  clearTimeout(tPrelom); await plPostaviStranu('lice', true); plDugmad(); await plSnimi(true);
}
async function plIzbaciOtvorenu(){   // stavka korpe koja je u editoru: izbaci je i ostavi prazan editor (1.31.1)
  const i=PL.menja; if(i<0) return;
  KORPA.splice(i,1); PL.menja=-1; PL.pre=null;
  await sacuvajKorpu(); await plPrazanEditor();
}
$('#pl-nova').onclick=()=> tabNovaPriprema();   // 1.32.0: Nova = novi tab
/* komada pored Štampaj, kao u svim delovima (Prelom: količina iz dokumenta) */
function plKopije(n){ n=Math.max(1,Math.min(999,Math.round(+n)||1)); $('#pl-kop').value=n;
  if(PL.dok && PL.menja<0){ PL.dok.tabak.kolicina=n; plSnimi(); if(PL.tab==='tabak' && PL.mod==='prelom') plPanel(); } }
$('#pl-kop-manje').onclick=()=> plKopije(+$('#pl-kop').value-1);
$('#pl-kop-vise').onclick=()=> plKopije(+$('#pl-kop').value+1);
$('#pl-kop').onchange=()=> plKopije($('#pl-kop').value);

/* ---------- isecanje slike (krop): okvir preko cele slike, Enter primeni, Esc odustani ---------- */
function plElDim(o){ const e=o._element||{}; return {w:e.naturalWidth||e.width||o.width, h:e.naturalHeight||e.height||o.height}; }
function plKrop(){
  if(PL.krop) return plKropKraj(true);
  const o=plIz(); if(!o || o.type!=='image' || plZakljucan(o)) return;
  const el=plElDim(o), stari={cropX:o.cropX||0, cropY:o.cropY||0, width:o.width, height:o.height, left:o.left, top:o.top, opacity:o.opacity};
  const c0=o.getCenterPoint();
  // vidljivi deo ostaje gde je; slika se raširi na ceo original (poluprovidna), okvir je ono što ostaje
  const m=fabric.util.transformPoint({x:-(stari.cropX+stari.width/2)+el.w/2, y:-(stari.cropY+stari.height/2)+el.h/2}, o.calcTransformMatrix(), false);
  const okvir=new fabric.Rect({width:stari.width*o.scaleX, height:stari.height*o.scaleY, angle:o.angle, originX:'center', originY:'center',
    left:c0.x, top:c0.y, fill:'rgba(0,0,0,0)', stroke:'#fff', strokeWidth:1.5/PL.zum, strokeUniform:true, strokeDashArray:[6/PL.zum,4/PL.zum],
    lockRotation:true, cornerColor:'#fff', cornerStrokeColor:'#111', cornerStyle:'rect', cornerSize:12, hasRotatingPoint:false,
    excludeFromExport:true});
  okvir.setControlsVisibility({mtr:false});
  PL.ucitava=true;
  o.set({cropX:0, cropY:0, width:el.w, height:el.h, opacity:.45, selectable:false, evented:false});
  o.setPositionByOrigin(new fabric.Point(m.x,m.y),'center','center'); o.setCoords();
  plCv.add(okvir); PL.ucitava=false;
  plCv.getObjects().forEach(x=>{ if(x!==o && x!==okvir){ x.__kropSel=x.selectable; x.selectable=false; x.evented=false; } });
  PL.krop={o, okvir, stari};
  okvir.on('moving', plKropOgranici); okvir.on('scaling', plKropOgranici);
  plCv.setActiveObject(okvir); plCv.requestRenderAll();
  $('#pl-krop').classList.add('ukljuceno');
}
function plKropUSlici(p){             // tačka platna -> koordinate originala slike (0..el)
  const k=PL.krop, el=plElDim(k.o), inv=fabric.util.invertTransform(k.o.calcTransformMatrix());
  const q=fabric.util.transformPoint(p, inv); return {x:q.x+el.w/2, y:q.y+el.h/2};
}
function plKropOgranici(){            // okvir ne izlazi iz slike
  const k=PL.krop, r=k.okvir, el=plElDim(k.o);
  r.setCoords(); const c=r.getCoords(true,true);
  const t=c.map(plKropUSlici), x0=Math.min(...t.map(q=>q.x)), x1=Math.max(...t.map(q=>q.x)), y0=Math.min(...t.map(q=>q.y)), y1=Math.max(...t.map(q=>q.y));
  let dx=0, dy=0;
  if(x1-x0>el.w+.5 || y1-y0>el.h+.5){ const f=Math.min(el.w/(x1-x0), el.h/(y1-y0)); r.set({scaleX:r.scaleX*f, scaleY:r.scaleY*f}); r.setCoords(); return plKropOgranici(); }
  if(x0<0) dx=-x0; if(x1>el.w) dx=el.w-x1; if(y0<0) dy=-y0; if(y1>el.h) dy=el.h-y1;
  if(dx||dy){ const a=fabric.util.degreesToRadians(k.o.angle||0), sx=k.o.scaleX*(k.o.flipX?-1:1), sy=k.o.scaleY*(k.o.flipY?-1:1);
    r.left+=dx*sx*Math.cos(a)-dy*sy*Math.sin(a); r.top+=dx*sx*Math.sin(a)+dy*sy*Math.cos(a); r.setCoords(); }
}
function plKropKraj(primeni){
  const k=PL.krop; if(!k) return; PL.krop=null;
  const {o, okvir, stari}=k;
  PL.ucitava=true;
  if(primeni){
    okvir.setCoords(); const t=okvir.getCoords(true,true).map(p=>{ const q=fabric.util.transformPoint(p, fabric.util.invertTransform(o.calcTransformMatrix())); const el=plElDim(o); return {x:q.x+el.w/2, y:q.y+el.h/2}; });
    const el=plElDim(o), x0=Math.max(0,Math.min(...t.map(q=>q.x))), y0=Math.max(0,Math.min(...t.map(q=>q.y)));
    const x1=Math.min(el.w,Math.max(...t.map(q=>q.x))), y1=Math.min(el.h,Math.max(...t.map(q=>q.y)));
    const c=okvir.getCenterPoint();
    o.set({cropX:x0, cropY:y0, width:Math.max(1,x1-x0), height:Math.max(1,y1-y0), opacity:stari.opacity});
    o.setPositionByOrigin(c,'center','center');
  } else o.set(stari);
  o.set({selectable:true, evented:true}); o.setCoords();
  plCv.remove(okvir);
  plCv.getObjects().forEach(x=>{ if('__kropSel' in x){ x.selectable=x.__kropSel; x.evented=true; delete x.__kropSel; } });
  PL.ucitava=false;
  plCv.setActiveObject(o); plCv.requestRenderAll(); $('#pl-krop').classList.remove('ukljuceno');
  if(primeni) plZabelezi();
}
$('#pl-krop').onclick=()=> plKrop();

/* ---------- desni klik (meni kao u Canvi) i međuspremnik ---------- */
const plGdeKlip=()=> PL.mod+'|'+((tabAkt(PL.mod)||{}).id||'')+'|'+PL.strana;
function plKopiraj(){ const o=plIz(); if(!o || o.isEditing) return; o.clone(c=>{ PL.klip=c; PL.klipIz=plGdeKlip(); }, PL_PROPS); }
function plNalepi(){
  if(!PL.klip) return;
  // 1.35.1: u drugu pripremu ili na drugu stranu ide na isto mesto (kao Canva); na istu stranu pomereno 5 mm da se vidi
  const pomak=PL.klipIz===plGdeKlip() ? 5*PL_K : 0;
  PL.klip.clone(c=>{
    c.set({left:c.left+pomak, top:c.top+pomak, evented:true}); PL.klip.set({left:PL.klip.left+pomak, top:PL.klip.top+pomak});
    if(c.type==='activeSelection'){ c.canvas=plCv; c.forEachObject(x=>plCv.add(x)); c.setCoords(); plCv.setActiveObject(c); plCv.requestRenderAll(); plZabelezi(); }
    else plUbaci(c);
    PL.klipIz=plGdeKlip();          // sledeće lepljenje na ovu stranu se pomera
  }, PL_PROPS);
}
function plSve(){
  const sv=plCv.getObjects(); if(!sv.length) return;
  plCv.discardActiveObject();
  plCv.setActiveObject(sv.length===1 ? sv[0] : new fabric.ActiveSelection(sv,{canvas:plCv})); plCv.requestRenderAll();
}
function plRed(k){       // redosled: vrh, napred, nazad, dno; napred/nazad preskaču elemente koji se ne preklapaju (kao Canva)
  const o=plIz(); if(!o) return;
  ({vrh:()=>o.bringToFront(), napred:()=>o.bringForward(true), nazad:()=>o.sendBackwards(true), dno:()=>o.sendToBack()})[k]();
  plCv.requestRenderAll(); plZabelezi();
}
function plZakljucan(o){ return !!(o && (o.zakljucan || (o.type==='activeSelection' && o.getObjects().every(x=>x.zakljucan)))); }
function plZakljucaj(o, da){
  (o.type==='activeSelection'?o.getObjects():[o]).forEach(x=>{ x.zakljucan=da; x.set(PL_ZAKLJUCAJ(da)); });
  o.set(PL_ZAKLJUCAJ(da));
  plCv.requestRenderAll(); plZabelezi();
}
$('#pl-povrs').addEventListener('contextmenu', e=>{
  e.preventDefault();
  let o=plIz();
  const t=plCv.findTarget(e,false);
  if(t && (!o || (o!==t && !(o.type==='activeSelection' && o.contains(t))))){ plCv.setActiveObject(t); plCv.requestRenderAll(); o=t; }
  if(o && o.isEditing) return;
  const ik=i=> ikona(i);
  const nema=!o, z=plZakljucan(o), slika=o && o.type==='image', tekst=o && /text/i.test(o.type);
  const nal=['', 'Nalepi', plNalepi, {key:'Ctrl+V', disabled:!PL.klip}];
  if(nema) return appwin.menu(e, [
    [ik('i-nova'), 'Nova', ()=>$('#pl-nova').click()],
    [ik('i-sacuvaj'), 'Sačuvaj pripremu', ()=>{ const b=$('#pl-sacuvaj'); if(!b.disabled) b.click(); }, {key:'Ctrl+S', disabled:$('#pl-sacuvaj').disabled}],
    [ik('i-sacuvaj'), 'Sačuvaj kao…', ()=>{ if(!$('#pl-sacuvaj').disabled) plSacuvaj(true); }, {key:'Ctrl+Shift+S', disabled:$('#pl-sacuvaj').disabled}],
    [ik('i-kopija'), 'Dupliraj pripremu', ()=> tabDupliraj(), {disabled:!plImaSadrzaj()}],
    [ik('i-stampac'), 'Probni otisak…', otvoriProbni], '-',
    nal, ['', 'Izaberi sve', plSve, {key:'Ctrl+A', disabled:!plCv.getObjects().length}], '-',
    [ik('i-ponisti'), 'Poništi', ()=>plVrati('undo','redo'), {key:'Ctrl+Z', disabled:!(PL.undo[plKljuc()]||[]).length}],
    [ik('i-ponovi'), 'Ponovi', ()=>plVrati('redo','undo'), {key:'Ctrl+Y', disabled:!(PL.redo[plKljuc()]||[]).length}], '-',
    [ik('i-tekst'), 'Dodaj tekst', ()=>plAlat('tekst'), {key:'T'}],
    [ik('i-plus'), 'Uvezi sliku…', ()=>$('#fajlovi').click()]]);
  appwin.menu(e, [
    [ik('i-kopija'), 'Kopiraj', plKopiraj, {key:'Ctrl+C'}], nal,
    ['', 'Dupliraj', plDupliraj, {key:'Ctrl+D'}],
    [ik('i-kanta'), 'Obriši', plObrisi, {key:'Del', danger:true}], '-',
    tekst && ['', 'Uredi tekst', ()=>{ o.enterEditing(); o.selectAll(); plCv.requestRenderAll(); }, {key:'Enter'}],
    slika && [ik('i-krop'), 'Iseci sliku', plKrop, {key:'C', disabled:z}],
    slika && ['', 'Popuni stranu', ()=>plPokrij(o,false)],
    slika && ['', 'Uklopi u sigurnu zonu', ()=>plPokrij(o,true)],
    slika && ['', 'Slika (boja, pozadina)…', ()=>plTab('boja')], '-',
    ['', 'Na vrh', ()=>plRed('vrh'), {key:'Ctrl+Shift+]'}],
    ['', 'Napred', ()=>plRed('napred'), {key:'Ctrl+]'}],
    ['', 'Nazad', ()=>plRed('nazad'), {key:'Ctrl+['}],
    ['', 'Na dno', ()=>plRed('dno'), {key:'Ctrl+Shift+['}], '-',
    [ik('i-ogledalo'), 'Okreni levo-desno', ()=>{ plPromeni(o,{flipX:!o.flipX}); plZabelezi(); }],
    ['', 'Okreni gore-dole', ()=>{ plPromeni(o,{flipY:!o.flipY}); plZabelezi(); }],
    ['', 'Na sredinu strane', ()=>{ plPoravnaj('cx'); plPoravnaj('cy'); }], '-',
    ['', z ? 'Otključaj' : 'Zaključaj', ()=>plZakljucaj(o,!z), {key:'Ctrl+L'}]]);
});

/* ---------- tastatura ---------- */
document.addEventListener('keydown',e=>{
  if(!['prelom','solja'].includes(MODUL) || !plCv || document.querySelector('dialog[open]')) return;
  const o=plIz(), pise=(o && o.isEditing) || /INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName), ctrl=e.ctrlKey||e.metaKey;
  if(PL.krop && !pise){ if(e.key==='Enter'){ e.preventDefault(); return plKropKraj(true); }
    if(e.key==='Escape'){ e.preventDefault(); return plKropKraj(false); } }
  if(e.key==='Escape' && o && !o.isEditing){ plCv.discardActiveObject(); plCv.requestRenderAll(); return; }
  if(pise) return;
  if(ctrl && e.key==='0'){ e.preventDefault(); return plUklopi(); }
  if(ctrl && e.key.toLowerCase()==='z'){ e.preventDefault(); return e.shiftKey ? plVrati('redo','undo') : plVrati('undo','redo'); }
  if(ctrl && e.key.toLowerCase()==='y'){ e.preventDefault(); return plVrati('redo','undo'); }
  if(ctrl && e.key.toLowerCase()==='v'){ e.preventDefault(); return plNalepi(); }
  if(ctrl && e.key.toLowerCase()==='a'){ e.preventDefault(); return plSve(); }
  if(!o) return;
  if(ctrl && e.key.toLowerCase()==='c'){ e.preventDefault(); return plKopiraj(); }
  if(ctrl && e.key.toLowerCase()==='x'){ e.preventDefault(); plKopiraj(); return plObrisi(); }
  if(ctrl && e.key.toLowerCase()==='l'){ e.preventDefault(); return plZakljucaj(o,!plZakljucan(o)); }
  if(ctrl && (e.key===']'||e.key==='}')){ e.preventDefault(); return plRed(e.shiftKey?'vrh':'napred'); }
  if(ctrl && (e.key==='['||e.key==='{')){ e.preventDefault(); return plRed(e.shiftKey?'dno':'nazad'); }
  if(e.key==='Enter' && /text/i.test(o.type)){ e.preventDefault(); o.enterEditing(); o.selectAll(); plCv.requestRenderAll(); return; }
  if(ctrl && e.key.toLowerCase()==='d'){ e.preventDefault(); return plDupliraj(); }
  if(!ctrl && !e.altKey && e.key.toLowerCase()==='c' && (o.type==='image' || PL.krop)){ e.preventDefault(); return plKrop(); }
  if(e.key==='Delete'||e.key==='Backspace'){ e.preventDefault(); return plObrisi(); }
  const k={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
  if(k && plZakljucan(o)) return;
  if(k){ e.preventDefault(); const d=(e.shiftKey?10:1)*PL_K; plPromeni(o,{left:o.left+k[0]*d, top:o.top+k[1]*d}); plPanelPolja();
    clearTimeout(window.__pls); window.__pls=setTimeout(plZabelezi,400); }
});
