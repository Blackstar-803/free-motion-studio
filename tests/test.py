#!/usr/bin/env python3
"""Tests : python tests/test.py [--ancien DOSSIER_V2]   (long : plusieurs minutes)"""
import sys, json, subprocess, shutil, tempfile, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
T = pathlib.Path(tempfile.mkdtemp()); resultats = []
ancien = pathlib.Path(sys.argv[sys.argv.index('--ancien')+1]).resolve() if '--ancien' in sys.argv else None

def sh(*a): return subprocess.run([str(x) for x in a], capture_output=True, text=True)
def make(*a, racine=R): return sh(sys.executable, racine/'scripts/make.py', *a)
def ok(nom, cond, detail=''):
    resultats.append(cond); print(('OK    ' if cond else 'ÉCHEC ') + nom + ('' if cond else f' : {detail[-400:]}'), flush=True)
def ecrire(nom, v): (T/nom).write_text(json.dumps(v, ensure_ascii=False), encoding='utf-8'); return T/nom

# fichiers de test
sh('ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=teal:s=600x600','-frames:v','1',T/'a.png')
def voix(nom, expr, d): sh('ffmpeg','-v','error','-y','-f','lavfi','-i',f"aevalsrc='{expr}':d={d}:s=48000",T/nom)
# trois « phrases » : 0-1,5 / 2-4 / 4,5-6
voix('v.wav', '0.3*sin(2*PI*220*t)*(lt(t,1.5)+between(t,2,4)+between(t,4.5,6))', 6)

# 1. compatibilité : mêmes images qu'avant
if ancien:
    anciens = {'video': json.loads((R/'exemples/video.json').read_text(encoding='utf-8')),
      'tous': {"style":"ios","palette":"cuivre","scenes":[
        {"type":"chat","titre":["Chat"],"texte":"Bonjour","reponse":"Salut","incline":True},
        {"type":"site","titre":["Site"],"accroche":"Exemple","bouton":"Voir","menu":["A"],"apres":"#2266aa"},
        {"type":"ordinateur","titre":["Ordi"],"fichier":"a.png"},{"type":"lecteur","morceau":"M","artiste":"A"},
        {"type":"interrupteurs","items":["Un","Deux"]},{"type":"courbe","points":[1,3,2,5]},
        {"type":"galerie","fichiers":["a.png","a.png"]},{"type":"avantapres","avant":"Avant","apres":"Après"},
        {"type":"audio","auteur":"A","texte":"Vocal"},{"type":"image","fichier":"a.png"},
        {"type":"fin","titre":["Fin"],"bouton":"Suivre","logo":"a.png"}]}}
    anciens['large'] = dict(anciens['tous'], format='16:9', fond='halos')
    for nom, v in anciens.items():
        f = ecrire(nom+'.json', v); images = []
        for racine, s in ((ancien, 'v2'), (R, 'v3')):
            p = make(f, T/f'{nom}_{s}.png', '--apercu', racine=racine)
            images.append((T/f'{nom}_{s}.png').read_bytes() if p.returncode == 0 else p.stderr)
        ok(f'compatibilité {nom} : aperçu identique à la v2', isinstance(images[0], bytes) and images[0] == images[1], str(images[1])[:300])
    md5 = []
    for racine, s in ((ancien, 'v2'), (R, 'v3')):
        f = ecrire('video.json', anciens['video']); make(f, T/f'{s}.mp4', racine=racine)
        md5.append([sh('ffmpeg','-v','error','-i',T/f'{s}.mp4','-map',m,'-f','framemd5','-').stdout for m in ('0:v','0:a')])
    ok('compatibilité : vidéo complète identique image par image', md5[0][0] != '' and md5[0][0] == md5[1][0])
    ok('compatibilité : audio identique', md5[0][1] != '' and md5[0][1] == md5[1][1])

# 2. le contrôle refuse les projets défectueux
fin = {"type":"fin","duree":2,"titre":["Fin"]}
cas = [('durée différente de la demande', {"duree_cible":30,"scenes":[fin]}, 'Durée'),
  ('fichier manquant', {"scenes":[{"type":"image","fichier":"absent.png"}]}, 'introuvable'),
  ('type inconnu', {"scenes":[{"type":"xyz"}]}, 'type inconnu'),
  ('champ manquant', {"scenes":[{"type":"chat"}]}, 'manquant'),
  ('palette inconnue', {"palette":"zzz","scenes":[fin]}, 'palette'),
  ('aucune scène', {"scenes":[]}, 'Aucune'),
  ('voix absente', {"voix":"rien.mp3","scenes":[fin]}, 'Voix off'),
  ('voix coupée', {"voix":"v.wav","scenes":[fin]}, 'coupée'),
  ('texte hors cadre', {"scenes":[dict(fin, bouton="x"*90)]}, 'hors cadre')]
for nom, v, mot in cas:
    p = make(ecrire('c.json', v), T/'c.mp4', '--controle')
    ok('refus : ' + nom, p.returncode != 0 and mot in p.stderr, p.stdout + p.stderr)

# 3. calage
c = ecrire('cal.json', {"voix":"v.wav","scenes":[dict(fin, narration="un deux trois") for _ in range(3)]})
p = make('--caler', c); v = json.loads(c.read_text(encoding='utf-8'))
d = [s['duree'] for s in v['scenes']]
ok('calage : coupures dans les silences', p.returncode == 0 and 1.5 <= d[0] <= 2.0 and 4.0 <= d[0]+d[1] <= 4.5, str(d) + p.stderr)
ok('calage : total couvre la voix', 6 <= sum(d) <= 7.2, str(d))
m = [t for s in v['soustitres'] for _, t in s['mots']]
ok('calage : mots dans l’ordre', m == sorted(m) and len(m) == 9, str(m))

# 4. storyboard
p = make(c, T/'s.md', '--storyboard'); t = (T/'s.md').read_text(encoding='utf-8') if p.returncode == 0 else ''
ok('storyboard : 8 rubriques par scène', all(t.count(x) == 3 for x in ['(', 'Composition','Caméra','Animation','Texte à l’écran','Voix off','Effets sonores','Transition'] if x != '('), p.stderr)

# 5. rendus complets
for nom, extra, dim in (('9:16', {}, '1080x1920'), ('16:9', {"format":"16:9"}, '1920x1080')):
    v = dict({"direction":"tech","voix":"v.wav","duree_cible":6.4,"scenes":[
      {"type":"produit","forme":"bouteille","fichier":"a.png","duree":3.2,"typo":"audio","titre":["Produit"]},
      {"type":"produit","forme":"telephone","marque":"X","duree":3.2,"titre":["Deux"]}]}, **extra)
    p = make(ecrire('r.json', v), T/'r.mp4')
    q = sh('ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=s=x:p=0',T/'r.mp4').stdout.strip()
    ok(f'rendu {nom} : 3D, voix, contrôle final', p.returncode == 0 and q == dim, p.stdout + p.stderr)

# 6. mouvement réel : deux instants d'un produit 3D diffèrent
sh('ffmpeg','-v','error','-y','-ss','1.2','-i',T/'r.mp4','-frames:v','1',T/'i1.png'); sh('ffmpeg','-v','error','-y','-ss','2.6','-i',T/'r.mp4','-frames:v','1',T/'i2.png')
ok('3D : l’image évolue dans le temps', (T/'i1.png').read_bytes() != (T/'i2.png').read_bytes())

# 7. les effets baissent sous la voix
sys.path.insert(0, str(R/'scripts')); import studio
sh('ffmpeg','-v','error','-y','-f','lavfi','-i','sine=f=1000:d=6',T/'bip.wav')
sh('ffmpeg','-v','error','-y','-i',T/'bip.wav','-i',T/'bip.wav','-i',T/'v.wav','-filter_complex',studio.MIX_AUTO+'[v]anullsink','-map','[s]',T/'duck.wav')
def niveau(a): 
    e = sh('ffmpeg','-ss',a,'-t','0.3','-i',T/'duck.wav','-af','volumedetect','-f','null','-').stderr
    return float(e.split('mean_volume:')[1].split()[0])
ok('mixage : effets atténués pendant la parole', niveau(1.0) < niveau(1.7) - 3, f'{niveau(1.0)} / {niveau(1.7)}')

shutil.rmtree(T)
print(f'\n{sum(resultats)}/{len(resultats)} tests réussis'); sys.exit(0 if all(resultats) else 1)
