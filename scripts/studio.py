"""Brief → storyboard, calage de la voix off, contrôle qualité."""
import json, re, subprocess, pathlib

# les effets baissent automatiquement quand la voix parle
MIX_AUTO = ('[2]loudnorm=I=-16:TP=-1.5,aresample=48000,asplit[v][k0];[k0]apad[k];[1]volume=0.35[s0];'
            '[s0][k]sidechaincompress=threshold=0.03:ratio=6:attack=5:release=250[s];')

DIRECTIONS = {
 'luxe':    {'style':'ios',    'palette':'luxe',   'typo':'masque',    'transition':'auto', 'fond':'halos',  'profondeur':True, 'mix':'auto'},
 'tech':    {'style':'ios',    'palette':'tech',   'typo':'deforme',   'transition':'auto', 'fond':'vagues', 'profondeur':True, 'mix':'auto'},
 'energie': {'style':'impact', 'palette':'alerte', 'typo':'cinetique', 'transition':'auto', 'fond':'vagues', 'mix':'auto'},
 'doux':    {'style':'ios',    'palette':'doux',   'typo':'masque',    'transition':'auto', 'fond':'halos', 'mix':'auto'},
}
PALETTES = {'alerte','cuivre','creme','rouge','luxe','tech','doux'}
TYPES = {'message','chiffre','liste','fin','audio','image','chat','site','ordinateur','lecteur','interrupteurs','courbe','galerie','avantapres','produit'}
REQUIS = {'message':['texte'],'chiffre':['valeur'],'liste':['items'],'image':['fichier'],'chat':['texte'],'site':['accroche'],
          'interrupteurs':['items'],'courbe':['points'],'galerie':['fichiers']}

def direction(V):
    """Complète seulement les champs absents."""
    if V.get('direction') in DIRECTIONS:
        for k, v in DIRECTIONS[V['direction']].items(): V.setdefault(k, v)
    return V

def duree_media(f):
    r = subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)], capture_output=True, text=True)
    try: return float(r.stdout)
    except ValueError: return None

def parole(f):
    dur = duree_media(f)
    log = subprocess.run(['ffmpeg','-i',str(f),'-af','silencedetect=noise=-38dB:d=0.18','-f','null','-'], capture_output=True, text=True).stderr
    a = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
    b = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    return dur, [(s, e) for s, e in zip([0] + b, a + [dur]) if e - s > .08]

def enveloppe(f, np):
    """Volume de la voix, 30 valeurs par seconde, entre 0 et 1."""
    brut = subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar','6000','-f','s16le','-'], capture_output=True, check=True).stdout
    s = np.frombuffer(brut, '<i2').astype(float)
    if not len(s): return []
    s = s[:len(s)//200*200].reshape(-1, 200); r = np.sqrt((s**2).mean(1))
    return [round(float(x), 2) for x in np.clip(r / (np.percentile(r, 95) or 1), 0, 1)]

def controle_fichiers(V, src):
    """Renvoie (erreurs, avertissements) avant tout rendu."""
    err, av = [], []
    sc = V.get('scenes') or []
    if not sc: return ['Aucune scène.'], []
    if V.get('format', '9:16') not in ('9:16', '16:9'): err.append(f"Format inconnu : {V['format']}")
    for i, c in enumerate(sc, 1):
        t = c.get('type')
        if t not in TYPES: err.append(f'Scène {i} : type inconnu « {t} ».'); continue
        for k in REQUIS.get(t, []):
            if c.get(k) in (None, '', []): err.append(f'Scène {i} ({t}) : champ « {k} » manquant.')
        if c.get('duree', 4) <= 0: err.append(f'Scène {i} : durée nulle ou négative.')
        elif c.get('duree', 4) < 2: av.append(f'Scène {i} : moins de 2 s, difficile à lire.')
        noms = [c.get(k) for k in ('fichier','logo','avant_fichier','apres_fichier')] + list(c.get('fichiers', [])) + list(c.get('faces', {}).values())
        err += [f'Scène {i} : fichier introuvable « {n} ».' for n in noms if n and not (src.parent / n).is_file()]
        p = c.get('palette') or V.get('palette')
        if p and p not in PALETTES and not (c.get('couleurs') or V.get('couleurs')): err.append(f'Scène {i} : palette inconnue « {p} ».')
    total = sum(c.get('duree', 4) for c in sc)
    if V.get('duree_cible') and abs(total - V['duree_cible']) > .5:
        err.append(f"Durée : {total:g} s au lieu de {V['duree_cible']:g} s demandées.")
    if V.get('voix'):
        f = src.parent / V['voix']
        d = duree_media(f) if f.is_file() else None
        if d is None: err.append(f"Voix off absente ou illisible : « {V['voix']} ».")
        elif d > total + .15: err.append(f'Voix off de {d:.1f} s pour {total:g} s de vidéo : elle serait coupée (lancer --caler).')
        elif total - d > 4: av.append(f'{total - d:.1f} s sans voix à la fin.')
    for x in V.get('soustitres', []):
        if not 0 <= x['d'] < x['f'] <= total + .05: err.append(f"Sous-titre hors minutage : « {x.get('texte','')} »")
    return err, av

MESURE = """()=>{const s=document.getElementById('s'),R=s.getBoundingClientRect(),out=[],b=document.getElementById('box');
 const q=[...b.querySelectorAll('h1 span,.pill,.btn,.info,.card,.ecran,.big'),...document.querySelectorAll('#sub span')];
 for(const e of q){const r=e.getBoundingClientRect(),n=(e.textContent||'').trim().slice(0,30);
  if(r.width&&(r.left<R.left-2||r.right>R.right+2||r.top<R.top-2||r.bottom>R.bottom+2))out.push('hors cadre : '+n);
  else if(!e.closest('.masque')&&e.scrollWidth>e.clientWidth+4&&e.clientWidth)out.push('texte coupé : '+n)}
 const sub=document.querySelector('#sub span');
 if(sub){const a=sub.getBoundingClientRect();for(const e of b.children){const r=e.getBoundingClientRect();
  if(r.bottom>a.top&&r.top<a.bottom){out.push('sous-titre superposé au contenu');break}}}
 const o=[...b.querySelectorAll('.scene3d > .vue .face')].map(e=>e.getBoundingClientRect());
 if(o.length){const haut=Math.min(...o.map(r=>r.top)),bas=Math.max(...o.map(r=>r.bottom));
  for(const e of b.querySelectorAll('h1 span,.info,.pill')){const r=e.getBoundingClientRect();
   if(r.bottom>haut+6&&r.top<bas-6)out.push('objet 3D superposé au texte : '+e.textContent.trim())}
  if(o.some(r=>r.left<R.left||r.right>R.right||r.top<R.top||r.bottom>R.bottom))out.push('objet 3D hors cadre')}
 const k=b.offsetHeight>MAXH?MAXH/b.offsetHeight:1; if(k<.75)out.push('scène trop chargée (réduite à '+Math.round(k*100)+' %)');
 return [...new Set(out)]}"""

def controle_ecran(V, pg):
    """Mesure la mise en page réelle au milieu et à la fin de chaque scène."""
    err, t = [], 0
    for i, c in enumerate(V['scenes'], 1):
        d = c.get('duree', 4); vus = set()
        for x in [t + d - .35] + [(s['d'] + s['f']) / 2 for s in V.get('soustitres', []) if t <= s['d'] < t + d]:
            pg.evaluate(f'renderAt({x})')
            pg.evaluate("()=>{const z=document.getElementById('box').parentNode;z.style.transform='none';z.style.clipPath='none'}")
            vus.update(pg.evaluate(MESURE))
        err += [f'Scène {i} : {m}' for m in sorted(vus)]
        t += d
    return err

def controle_sortie(out, V, total):
    r = json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-of','json',out], capture_output=True, text=True, check=True).stdout)['streams']
    v = next((s for s in r if s['codec_type'] == 'video'), None); a = next((s for s in r if s['codec_type'] == 'audio'), None)
    W, H = (1920, 1080) if V.get('format') == '16:9' else (1080, 1920)
    err = []
    if not v or (v['width'], v['height']) != (W, H): err.append('Résolution incorrecte.')
    if v and abs(float(v['duration']) - total) > .1: err.append('Durée vidéo incorrecte.')
    if not a: err.append('Piste audio absente.')
    elif abs(float(a['duration']) - total) > .15: err.append(f"Audio {float(a['duration']):.2f} s ≠ vidéo {total:g} s.")
    if V.get('voix') or V.get('sfx', True):
        log = subprocess.run(['ffmpeg','-i',out,'-af','volumedetect','-vn','-f','null','-'], capture_output=True, text=True).stderr
        m = re.search(r'max_volume: (-?[\d.]+) dB', log)
        if not m or float(m[1]) < -50: err.append('Piste audio silencieuse.')
    return err

def caler(src):
    """Ajuste durées et sous-titres à la voix, d'après le champ « narration » de chaque scène.
    Estimation : silences réels + longueur des mots (pas de reconnaissance vocale)."""
    V = json.loads(src.read_text(encoding='utf-8')); sc = V['scenes']
    if not V.get('voix') or not all(c.get('narration', '').strip() for c in sc):
        raise SystemExit('--caler exige « voix » et une « narration » dans chaque scène.')
    dur, seg = parole(src.parent / V['voix'])
    if not seg: raise SystemExit('Aucune parole détectée dans le fichier.')
    propre = lambda t: re.sub(r'\[[^\]]*\]', '', t).split()
    mots = [propre(c['narration']) for c in sc]
    poids = [sum(len(m) + 1 for m in x) for x in mots]
    parle = sum(e - s for s, e in seg); tout = sum(poids)
    def reel(p, fin=False):                       # temps de parole → temps réel
        for s, e in seg:
            if p < e - s - 1e-6 or (fin and p <= e - s + 1e-6): return s + p
            p -= e - s
        return seg[-1][1]
    pauses, acc = [], 0                           # (temps de parole, fin, début suivant)
    for (s, e), (s2, _) in zip(seg, seg[1:]): acc += e - s; pauses.append((acc, e, s2))
    bornes, cum, coupes, dernier = [0], 0, [], -1
    for p in poids[:-1]:
        cum += p; cible = cum / tout * parle
        libres = [(abs(x[0] - cible), n) for n, x in enumerate(pauses) if n > dernier]
        if libres and min(libres)[0] < max(1.0, parle * .12):
            dernier = min(libres)[1]; pos, fin, debut = pauses[dernier]
            bornes.append(max(fin, debut - .15)); coupes.append(pos)
        else: bornes.append(reel(cible)); coupes.append(cible)
    bornes.append(dur + .8)
    subs, p0 = [], 0
    for i, c in enumerate(sc):
        d0, d1 = bornes[i], bornes[i+1]
        c['duree'] = round(d1 - d0, 2); c['at_titre'] = .1; c['at_corps'] = round(min(.5, c['duree'] / 4), 2)
        p1 = coupes[i] if i < len(coupes) else parle
        n = sum(len(m) + 1 for m in mots[i]); cum = 0; temps = []
        for m in mots[i]:
            temps.append((m, round(reel(p0 + (p1 - p0) * cum / n), 2))); cum += len(m) + 1
        for j in range(0, len(temps), 3):
            g = temps[j:j+3]
            f = temps[j+3][1] if j + 3 < len(temps) else round(min(d1, reel(p1, True) + .25), 2)
            subs.append({'d': g[0][1], 'f': max(f, round(g[0][1] + .2, 2)), 'texte': ' '.join(m for m, _ in g), 'mots': g})
        p0 = p1
    V['soustitres'] = subs
    src.with_suffix('.avant-calage.json').write_bytes(src.read_bytes())
    src.write_text(json.dumps(V, ensure_ascii=False, indent=1), encoding='utf-8')
    total = sum(c['duree'] for c in sc)
    if V.get('duree_cible') and abs(total - V['duree_cible']) > .5:
        print(f"ATTENTION durée demandée {V['duree_cible']:g} s : raccourcir ou allonger la voix, ou corriger « duree_cible ».")
    print(f'Calé : {total:.2f} s (voix {dur:.2f} s) | scènes', [c['duree'] for c in sc])

def storyboard(src, sortie):
    V = direction(json.loads(src.read_text(encoding='utf-8')))
    COMPO = {'message':'bulle de message','chiffre':'grand chiffre animé','liste':'cartes empilées','fin':'appel à l’action','audio':'onde vocale',
             'image':'photo plein cadre','chat':'saisie, curseur, réponse','site':'maquette de site','ordinateur':'maquette d’ordinateur',
             'lecteur':'lecteur musical','interrupteurs':'réglages qui s’activent','courbe':'courbe tracée','galerie':'galerie d’images',
             'avantapres':'comparaison avant / après','produit':'produit en 3D'}
    L = [f"# Storyboard — {V.get('titre_video', src.stem)}", f"Format {V.get('format','9:16')} · style {V.get('style','impact')} · {sum(c.get('duree',4) for c in V['scenes']):g} s", '']
    t = 0
    for i, c in enumerate(V['scenes'], 1):
        d = c.get('duree', 4); ty = c.get('type')
        compo = COMPO.get(ty, ty) + (f" ({c.get('forme','boite')})" if ty == 'produit' else '')
        camera = c.get('mouvement', 'orbite') if ty == 'produit' else {'recul':'recul lent','fixe':'fixe'}.get(c.get('camera'), 'zoom lent')
        typo = c.get('typo', V.get('typo', 'flou'))
        ecran = ' / '.join(str(x) for x in [' '.join(c.get('titre', [])), c.get('pill'), c.get('texte'), c.get('accroche'), c.get('bouton'), c.get('infos')] + list(c.get('items', [])) if x)
        sons = [] if not V.get('sfx', True) else ['souffle', 'impact sur le titre'] + (['montée + impact'] if ty == 'produit' else []) + (['clics de saisie'] if ty in ('message','chat') else [])
        trans = c.get('transition', V.get('transition', 'alternance'))
        L += [f'## Scène {i} — {t:g} à {t+d:g} s ({d:g} s)', f'- Composition : {compo}', f'- Caméra : {camera}',
              f"- Animation : titre « {typo} »" + (', profondeur' if c.get('profondeur', V.get('profondeur')) else ''),
              f'- Texte à l’écran : {ecran or "—"}', f"- Voix off : {c.get('narration') or '—'}",
              f"- Effets sonores : {', '.join(sons) or 'aucun'}", f"- Transition d’entrée : {'—' if i == 1 else trans}", '']
        t += d
    pathlib.Path(sortie).write_text('\n'.join(L), encoding='utf-8'); print('OK', sortie)
