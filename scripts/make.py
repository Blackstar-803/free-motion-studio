#!/usr/bin/env python3
"""make.py video.json sortie.mp4 [--forcer] | make.py video.json apercu.png --apercu | make.py --silences voix.mp3
make.py video.json storyboard.md --storyboard | make.py --caler video.json | make.py video.json --controle"""
import os, time, hashlib, shutil, sys, json, base64, re, subprocess, wave, tempfile, pathlib, mimetypes
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'scripts'))
import studio

def run(*a): return subprocess.run(a, check=True, capture_output=True, text=True)

if sys.argv[1] == '--silences':
    f = sys.argv[2]
    dur = float(run('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f).stdout)
    log = run('ffmpeg','-i',f,'-af','silencedetect=noise=-38dB:d=0.18','-f','null','-').stderr
    a = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
    b = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    seg = [(s, e) for s, e in zip([0] + b, a + [dur]) if e - s > .08]
    print('durée', round(dur, 2), '| parole', [(round(s, 2), round(e, 2)) for s, e in seg]); sys.exit()

if sys.argv[1] == '--caler':
    studio.caler(pathlib.Path(sys.argv[2]).resolve()); sys.exit()
if '--storyboard' in sys.argv:
    studio.storyboard(pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]); sys.exit()

try:
    import numpy as np
    from playwright.sync_api import sync_playwright
except ImportError as e:
    sys.exit(f'Module manquant : {e.name}. Installer : pip install playwright numpy && playwright install chromium')

src, out = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
V = studio.direction(json.loads(src.read_text(encoding='utf-8')))
err, avert = studio.controle_fichiers(V, src)
for m in avert: print('ATTENTION', m)
if err and ('--forcer' not in sys.argv or any('introuvable' in m or 'type inconnu' in m or 'manquant' in m for m in err)):
    sys.exit('CONTRÔLE ÉCHOUÉ\n- ' + '\n- '.join(err))
def data(n):
    p = src.parent / n
    return f"data:{mimetypes.guess_type(p.name)[0]};base64," + base64.b64encode(p.read_bytes()).decode()
for c in V['scenes']:
    for cle, dest in (('fichier','src'), ('logo','logo_src'), ('avant_fichier','src_avant'), ('apres_fichier','src_apres')):
        if c.get(cle): c[dest] = data(c[cle])
    if c.get('fichiers'): c['srcs'] = [data(n) for n in c['fichiers']]
    if c.get('faces'): c['faces_src'] = {k: data(n) for k, n in c['faces'].items()}
if V.get('voix') and any(c.get('typo', V.get('typo')) == 'audio' for c in V['scenes']):
    V['env'] = studio.enveloppe(src.parent / V['voix'], np)
W, H = (1920, 1080) if V.get('format') == '16:9' else (1080, 1920)
fonts = ''.join(f"@font-face{{font-family:I;font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode((ROOT/f'assets/fonts/inter-latin-{w}-normal.woff2').read_bytes()).decode()})}}" for w in (500, 800, 900))
html = (ROOT/'assets/template.html').read_text(encoding='utf-8').replace('/*FONTS*/', fonts).replace('/*DATA*/null', json.dumps(V).replace('</', '<\\/'))
html += (ROOT/'assets/studio.js').read_text(encoding='utf-8')
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp/'v.html').write_text(html, encoding='utf-8')

with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
    pg.goto((tmp/'v.html').as_uri()); pg.evaluate('document.fonts.ready')
    dur, ev = pg.evaluate('duration'), pg.evaluate('events')
    if '--apercu' not in sys.argv:
        pb = studio.controle_ecran(V, pg)
        # sans « --caler », un recouvrement de sous-titre ou une scène réduite restent de simples avertissements
        karaoke = any(x.get('mots') for x in V.get('soustitres', []))
        souples = [m for m in pb if 'scène trop chargée' in m or ('sous-titre superposé' in m and not karaoke)]
        for m in souples: print('ATTENTION', m)
        pb = [m for m in pb if m not in souples]
        if pb and '--forcer' not in sys.argv: sys.exit('CONTRÔLE ÉCHOUÉ\n- ' + '\n- '.join(pb))
        if '--controle' in sys.argv: print('OK contrôle avant rendu'); sys.exit()
        pg.reload(); pg.evaluate('document.fonts.ready')
    shot = lambda t: (pg.evaluate(f'renderAt({t})'), pg.screenshot(type='jpeg', quality=95))[1]
    if '--apercu' in sys.argv:
        t = 0; n = len(V['scenes'])
        for i, c in enumerate(V['scenes']):
            d = c.get('duree', 4); (tmp/f'{i:02}.jpg').write_bytes(shot(t + d - .35)); t += d
        run('ffmpeg','-y','-framerate','1','-i',str(tmp/'%02d.jpg'),'-vf',f'scale={480 if W > H else 270}:-2,tile={min(n,4)}x{(n+3)//4}:padding=8','-frames:v','1',out)
        sys.exit()
    # images gardées sur disque : relancer la même commande reprend le rendu
    cache = src.parent / ('.images_' + hashlib.md5(html.encode()).hexdigest()[:10])
    cache.mkdir(exist_ok=True)
    debut, total = time.time(), int(dur * 30)
    for i in range(total):
        f = cache / f'{i:05}.jpg'
        if f.exists(): continue
        if time.time() - debut > float(os.environ.get('BUDGET', 220)):
            print(f'À SUIVRE {i}/{total} : relancer exactement la même commande'); sys.exit(0)
        t = shot(i / 30); (cache / 'tmp').write_bytes(t); (cache / 'tmp').replace(f)
    br.close()
run('ffmpeg','-y','-framerate','30','-i',str(cache/'%05d.jpg'),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(tmp/'v.mp4'))
shutil.rmtree(cache)

SR = 48000; rng = np.random.default_rng(1); mix = np.zeros(int(dur * SR))
x = lambda d: np.arange(int(d * SR)) / SR
glide = lambda a, b, d: np.sin(2*np.pi*np.cumsum(np.linspace(a, b, len(x(d))))/SR)
S = {'whoosh': np.convolve(rng.standard_normal(len(x(.4))), np.ones(24)/24, 'same') * np.sin(np.pi*x(.4)/.4)**2,
     'pop': glide(720, 240, .12)*np.exp(-x(.12)*30)*.5, 'tick': glide(900, 1500, .07)*np.exp(-x(.07)*45)*.3,
     'clic': glide(2400, 1800, .018)*np.exp(-x(.018)*260)*.14, 'impact': glide(130, 45, .4)*np.exp(-x(.4)*9)*.55,
     'alerte': (np.sin(2*np.pi*880*x(.25))*np.sin(np.pi*x(.25)/.25))*.25}
S['montee'] = glide(220, 880, .5) * (x(.5)/.5)**2 * np.minimum(1, (.5 - x(.5))/.03) * .18
if V.get('sfx', True):
    for t, k in ev:
        i = int(t*SR); n = min(len(S[k]), len(mix)-i)
        if n > 0: mix[i:i+n] += S[k][:n]
mix /= max(1, np.abs(mix).max()/.9)
with wave.open(str(tmp/'s.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes())
cmd = ['ffmpeg','-v','error','-y','-i',str(tmp/'v.mp4'),'-i',str(tmp/'s.wav')]
if V.get('voix'):
    f = '[1]volume=0.3[s];[2]loudnorm=I=-16:TP=-1.5,aresample=48000[v];'
    if V.get('mix') == 'auto': f = studio.MIX_AUTO
    cmd += ['-i', str(src.parent/V['voix']), '-filter_complex', f + '[v][s]amix=inputs=2:duration=longest:normalize=0[a]', '-map','0:v','-map','[a]']
run(*cmd, '-c:v','copy','-c:a','aac','-b:a','192k','-t',str(dur), out)
pb = studio.controle_sortie(out, V, dur)
if pb: sys.exit('CONTRÔLE FINAL ÉCHOUÉ\n- ' + '\n- '.join(pb))
print('OK', out, f'{dur}s')
