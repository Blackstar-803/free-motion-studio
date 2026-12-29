<script>
/* Free Motion Studio 3 : extensions. Rien ne change sans les nouveaux champs. */
P.luxe=['#0b0a08','#d4af6a','#fff8ec']; P.tech=['#060b1a','#3d8bff','#eef4ff']; P.doux=['#f4f1fb','#6b4fd8','#1c1433'];

/* Nouvelles transitions : le contenu arrive pendant le passage, les sons suivent */
scenes.forEach((c,i)=>{
 const k=c.transition||V.transition;
 if(!i||!['auto','iris','volet','traversee','montee'].includes(k))return;
 const tt=c.at_titre??-.15, tc=c.at_corps??.15, dt=c.tt-tt, dc=c.tc-tc, d=c.duree||4;
 window.events.forEach(e=>{if(e[0]<=c.d+.001||e[0]>=c.d+d)return;
  const titre=(c.titre||[]).some((x,n)=>Math.abs(e[0]-(c.d+c.tt+n*.4))<.001);
  e[0]=Math.max(c.d+.01,e[0]-(titre?dt:dc))});
 c.tt=tt;c.tc=tc;
});

/* Transitions "auto" : choisies selon le rôle de la scène suivante */
scenes.forEach((c,i)=>{
 if((c.transition||V.transition)!=='auto')return;
 if(!i){c.transition='zoom';return}
 const choix={fin:['iris','zoom'],chiffre:['traversee','zoom'],liste:['montee','glisse'],produit:['volet','iris'],avantapres:['balayage','volet'],chat:['glisse','montee'],message:['glisse','montee']}[c.type]||['fondu','glisse','bascule'];
 c.transition=choix.find(k=>k!==scenes[i-1].transition)||choix[0];
});

/* Objet 3D : boîte, téléphone, canette, bouteille. +z vers la caméra, lumière en haut à gauche. */
function objet3d(c,parent){
 const obj=el('div','obj',null,parent), faces=[], im=c.faces_src||{};
 const face=(w,h,tf,src,fond,angle,classe)=>{const f=el('div','face '+(classe||''),null,obj);
  Object.assign(f.style,{width:w+'px',height:h+'px',marginLeft:-w/2+'px',marginTop:-h/2+'px',transform:tf});
  f.style.background=src?`url(${src}) center/cover`:fond;
  faces.push({o:el('i','ombre',null,f),f,angle});return f};
 const fond='linear-gradient(150deg,var(--accent),color-mix(in oklab,var(--accent) 45%,#000))';
 const forme=c.forme||'boite';
 if(forme==='boite'||forme==='telephone'){
  const tel=forme==='telephone', [w,h,d]=c.taille||(tel?[380,780,44]:[460,620,230]), bord=tel?'#1b1b20':fond;
  const av=face(w,h,`translateZ(${d/2}px)`,im.avant||c.src,tel?fond:fond,0,tel?'ecran3d':'');
  const ar=face(w,h,`rotateY(180deg) translateZ(${d/2}px)`,im.arriere,bord,180,tel?'ecran3d':'');
  face(d,h,`rotateY(90deg) translateZ(${w/2}px)`,im.cote,bord,90);
  face(d,h,`rotateY(-90deg) translateZ(${w/2}px)`,im.cote,bord,-90);
  face(w,d,`rotateX(90deg) translateZ(${h/2}px)`,im.dessus,bord,null);
  face(w,d,`rotateX(-90deg) translateZ(${h/2}px)`,null,bord,null);
  if(c.marque&&!(im.avant||c.src))el('b','marque',c.marque,av);
 }else{
  const bt=forme==='bouteille', r=bt?150:200, h=bt?520:620, n=40, w=2*Math.PI*r/n, src=c.src||im.avant;
  const bande=(rayon,hh,y,couleur,etiquette)=>{const ww=2*Math.PI*rayon/n;for(let k=0;k<n;k++){const a=k*360/n;
    const f=face(ww+1.5,hh,`translateY(${y}px) rotateY(${a}deg) translateZ(${rayon}px)`,null,couleur,a);
    if(etiquette){const x=((k-n/2+n)%n);f.style.background=`url(${etiquette}) ${-x*ww}px 0/${n*ww}px ${hh}px`}}};
  bande(r,h,0,'var(--accent)',src);
  const disque=(rayon,y,couleur)=>face(2*rayon,2*rayon,`translateY(${y}px) rotateX(90deg)`,null,couleur,null,'rond');
  if(bt){bande(r*.72,50,-h/2-20,'var(--accent)');bande(r*.4,120,-h/2-100,'var(--accent)');bande(r*.45,50,-h/2-180,'#d8d8dd');disque(r*.45,-h/2-205,'#eee')}
  else{bande(r*.96,26,-h/2-12,'#c9c9d0');bande(r*.96,26,h/2+12,'#c9c9d0');disque(r*.96,-h/2-25,'radial-gradient(circle,#999 30%,#e6e6ea 62%,#aaa)')}
  disque(r,-h/2,'#bbb');
  if(c.marque&&!src){const m=el('b','marque cyl',c.marque,obj);m.style.transform=`translate(-50%,-50%) translateZ(${r+3}px)`}
 }
 const bas=bt=>bt==='bouteille'?110:0;
 obj.dataset.bas=bas(forme);
 return ry=>{faces.forEach(x=>{if(x.angle==null){x.o.style.opacity=.12;return}
   const a=(x.angle+ry+35)*Math.PI/180, lum=Math.cos(a);
   x.o.style.opacity=.55*(1-Math.max(0,lum));
   x.o.style.background=lum>.9?`linear-gradient(105deg,transparent 30%,#ffffff${Math.round((lum-.9)*500).toString(16).padStart(2,'0')} 50%,transparent 70%),#000`:'#000';
   if(lum>.9)x.o.style.opacity=.3;
   x.o.style.mixBlendMode=lum>.9?'screen':'normal'})};
}

/* Titres animés */
function typo(c,genre){
 const mots=[...box.querySelectorAll('h1 span')], h=box.querySelector('h1'); if(!h)return;
 mots.forEach((s,n)=>{const ligne=[...h.children].indexOf(s.parentNode), j=[...s.parentNode.children].indexOf(s), at=c.tt+ligne*.4+j*.12;
  let cible=s;
  if(genre==='masque'){const m=document.createElement('span');m.className='masque';s.replaceWith(m);m.appendChild(s)}
  anim.push(t=>{const q=cl((t-at)/.45), r=spring(cl((t-at)/.7)), sortie=1-Math.pow(1-q,3);
   s.style.filter='none';s.style.opacity=cl(q*3);
   if(genre==='masque'){s.style.opacity=1;cible.style.transform=`translateY(${(1-sortie)*115}%)`}
   if(genre==='mot'){s.style.opacity=t>=at?1:0;s.style.transform=`scale(${1+.25*(1-cl((t-at)/.18))})`}
   if(genre==='cinetique')s.style.transform=`translateX(${(1-sortie)*(n%2?420:-420)}px) rotate(${(1-sortie)*(n%2?9:-9)}deg)`;
   if(genre==='echelle')s.style.transform=`scale(${1+(1-sortie)*2.2})`;
   if(genre==='deforme')s.style.transform=`skewX(${(1-r)*-28}deg) scaleY(${1+(1-r)*.9}) scaleX(${1-(1-r)*.35})`;
   if(genre==='audio'){const v=(V.env||[])[Math.round((c.d+t)*30)]||0;s.style.transform=`translateY(${(1-r)*70}px) scale(${1+.09*v})`}
  })});
}

/* avec des sous-titres mot à mot, on réserve leur bande en bas */
const karaoke=(V.soustitres||[]).some(x=>x.mots);
if(karaoke){S.classList.add('avecsub');MAXH=L?760:1100}
const base3=build;
build=c=>{
 base3(c);
 if(karaoke)S.classList.add('avecsub');
 let tourne=null;
 if(c.type==='produit'){
  const petit=karaoke?.82:1;
  const sc=el('div','scene3d'), socle=el('div','socle',null,sc);
  const reflet=el('div','reflet',null,sc), vue=el('div','vue',null,sc);
  const a=el('div','camera',null,vue), b=el('div','camera',null,el('div','vue',null,reflet));
  const l1=objet3d(c,a), l2=objet3d(c,b);
  if(c.accroche)el('div','info',c.accroche);
  const mvt=c.mouvement||'orbite', d=c.duree||4;
  tourne=t=>{const k=cl((t-c.tc)/(d-c.tc)), e=k*k*(3-2*k), entree=spring(cl((t-c.tc)/.9));
   const ry={orbite:-40+360*e*(c.tours||.25),tour:360*e*(c.tours||1),revelation:-110+90*(1-Math.pow(1-k,3)),balancier:Math.sin(t*1.5)*32,fixe:-24}[mvt]??-24;
   const zoom=mvt==='revelation'?.7+.35*e:1+.08*e, rx=-8-4*Math.sin(t*.8);
   [a,b].forEach(g=>g.style.transform=`scale(${zoom*(.55+.45*entree)*(c.forme==='bouteille'?.88:1)*petit}) rotateX(${rx}deg)`);
   [a,b].forEach(g=>g.firstChild.style.transform=`translateY(${(1-entree)*260+Math.sin(t*1.8)*8+ +g.firstChild.dataset.bas}px) rotateY(${ry}deg)`);
   sc.style.opacity=cl((t-c.tc)*5);socle.style.opacity=entree;l1(ry);l2(ry)};
  anim.push(tourne);
 }
 /* parallaxe : trois plans de particules à des vitesses différentes */
 S.querySelectorAll('.part').forEach(e=>e.remove());
 if(c.profondeur??V.profondeur){
  for(let n=0;n<18;n++){const plan=n%3, p=el('div','part',null,S), taille=[10,22,46][plan];
   p.style.cssText=`width:${taille}px;height:${taille}px;filter:blur(${[1,4,12][plan]}px);z-index:${plan===2?3:0}`;
   if(plan<2)S.insertBefore(p,box.parentNode);
   anim.push(t=>{const g=c.d+t, larg=S.offsetWidth, haut=S.offsetHeight;
    p.style.left=((n*397)%larg+Math.sin(g*.5+n)*30*(plan+1))%larg+'px';
    p.style.top=((n*719-g*[18,45,100][plan])%haut+haut)%haut+'px'})}
 }
 const g=c.typo||V.typo; if(g&&g!=='flou')typo(c,g);
};

const rendu3=window.renderAt;
window.renderAt=async t=>{
 await rendu3(t);
 const i=cur,c=scenes[i],l=t-c.d,d=c.duree||4,z=box.parentNode;
 const k=c.transition||V.transition, suiv=scenes[i+1], ks=suiv&&(suiv.transition||V.transition);
 const e=i?1-Math.pow(1-cl(l/.45),3):1, s=suiv?cl((l-d+.25)/.25):0;
 S.style.clipPath='none';
 const garde=()=>{z.style.filter='none';z.style.opacity=(i?cl(l/.15):1)*(1-s)};
 if(k==='iris'){garde();z.style.clipPath=`circle(${e*130}% at 50% 50%)`}
 else if(k==='volet'){garde();z.style.clipPath=`inset(0 ${(1-e)*100}% 0 0)`}
 else z.style.clipPath='none';
 if(k==='traversee'){z.style.transform=`scale(${.35+.65*e+s*1.2})`}
 if(k==='montee'){z.style.transform=`translateY(${(1-e)*900-s*900}px)`}
 if(ks==='traversee'&&s)z.style.transform=`scale(${1+s*1.2})`;
 /* sous-titres mot à mot (temps produits par --caler) */
 const st=(V.soustitres||[]).find(x=>t>=x.d&&t<x.f&&x.mots);
 if(st){const sub=document.getElementById('sub');sub.textContent='';const p=el('span','',null,sub);
  st.mots.forEach(([m,at])=>{const s2=el('em','',m+' ',p);s2.style.opacity=t>=at?1:.4})}
};

/* Sons des nouveautés */
scenes.forEach((c,i)=>{const E=window.events;
 if(c.type==='produit')E.push([c.d+c.tc,'impact'],[c.d+Math.max(0,c.tc-.6),'montee']);
 if(i&&['iris','traversee'].includes(c.transition||V.transition))E.push([Math.max(0,c.d-.5),'montee']);
});
</script>
<style>
.scene3d{position:relative;width:100%;height:860px}.large .scene3d{height:640px}.large .scene3d .vue{scale:.75}
.vue{position:absolute;left:50%;top:48%;width:0;height:0;perspective:1800px}
.camera,.obj{position:absolute;width:0;height:0;transform-style:preserve-3d}
.face{position:absolute;left:0;top:0;backface-visibility:hidden;overflow:hidden;background-repeat:no-repeat}
.ecran3d{border:12px solid #111!important;border-radius:56px}.rond{border-radius:50%}
.ombre{position:absolute;inset:0;background:#000;pointer-events:none}
.marque{position:absolute;inset:0;display:grid;place-items:center;font-size:66px;font-weight:900;color:var(--sur,#fff);text-align:center;padding:20px}
.marque.cyl{inset:auto;left:0;top:0;width:320px;backface-visibility:hidden}
.reflet{position:absolute;inset:0;transform:scaleY(-1) translateY(-640px);opacity:.16;-webkit-mask-image:linear-gradient(transparent 45%,#000)}
.large .reflet{display:none}
.socle{position:absolute;left:8%;right:8%;bottom:20px;height:110px;border-radius:50%;background:radial-gradient(closest-side,#000a,transparent)}
.masque{display:inline-block;overflow:hidden;vertical-align:bottom;padding:.08em 0;margin:-.08em 0}
.part{position:absolute;border-radius:50%;background:var(--accent);opacity:.45;pointer-events:none}
#sub em{font-style:normal}
#s.avecsub .safe{bottom:600px}#s.avecsub.large .safe{bottom:240px}
#s.avecsub .scene3d{height:740px}#s.avecsub.large .scene3d{height:520px}
</style>
