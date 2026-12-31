"""Recht gehabt? – Reel «Foto-Akte» (seit 31.12.2026, Entscheid Timo: echte Fotos, reale Emotionen, ohne Stimme).

  python3 pipeline/reel_foto.py posts/<datum>/post.json <out> [--audio musik.wav] [--nur-bilder]
Liest post["reel"] mit art «foto» (erzeugt fall_post.py aus texte.de.foto und bild.foto). Frage und A/B stehen ab dem
ersten Bild, die Auflösung kommt im selben Reel. Dauer 14,4 s, Musik 14,4 s schneiden (Geräusche mischt das Skript dazu).
Schreibt <out>/reel.mp4, cover.jpg, story.png und <out>/pruefung/foto_bogen.png. --nur-bilder: ohne Video (schnelle Probe).
Ablauf: 0 s Szene + Gesicht vorher + Frage · 2,2 s Zeile 2 · 4,7 s Gegenseite mit Sprechblase · 7,0 s Countdown ·
8,5 s Auflösung mit Gesicht nachher und Stempel · 12,3 s Aufruf · Schleife.
"""
import base64, html, json, pathlib, re, subprocess, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import werkstatt  # noqa: E402

BASIS = pathlib.Path(__file__).resolve().parent.parent
GILT = {"DE": "Gilt für Deutschland", "AT": "Gilt für Österreich", "CH": "Gilt für die Schweiz"}
Z = {"geg": 4.7, "count": 7.0, "auf": 8.5, "schluss": 12.3, "ende": 14.4}
BOX = {"bg1": (1080, 1230), "bg2": (1080, 1230), "f1": (528, 452), "f2": (408, 350), "f3": (708, 484)}
CSS = r"""*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:#0C1228;font-family:Inter;color:#fff}
.bg{position:absolute;left:0;top:0;width:1080px;height:1230px;overflow:hidden}.bg i{position:absolute;inset:0;background-repeat:no-repeat}
.v{position:absolute;left:0;right:0;top:0;height:1240px}
#v1{background:linear-gradient(180deg,#0C1228 0,#0C1228 215px,rgba(12,18,40,.55) 330px,rgba(12,18,40,.15) 640px,rgba(12,18,40,0) 960px,#18213A 1215px)}
.gut #v2{background:linear-gradient(180deg,rgba(9,40,34,.94) 0,rgba(9,40,34,.86) 480px,rgba(9,40,34,.25) 720px,rgba(24,33,58,0) 1000px,#18213A 1215px)}
.unten{position:absolute;left:0;right:0;top:1215px;bottom:0;background:#18213A}
.kopf{position:absolute;top:250px;left:80px;right:150px;display:flex;align-items:center}.fall{font-weight:800;font-size:32px;letter-spacing:.14em}
.p{font-weight:800;font-size:28px;border-radius:99px;padding:7px 22px;background:#C8372D;margin-left:auto}
.t{position:absolute;left:80px;right:100px;top:312px;font-family:'Source Serif 4';font-weight:900;font-size:116px;line-height:1.02;letter-spacing:-.035em;text-shadow:0 4px 24px rgba(0,0,0,.45)}
.t em{font-style:normal;background:#FFD34D;color:#18213A;padding:0 18px 6px;border-radius:14px;display:inline-block;text-shadow:none}
.ja{font-size:62px;color:#8FE3B4;white-space:nowrap}.schlecht .ja{color:#FFB4A8}.schlecht #v2{background:linear-gradient(180deg,rgba(52,14,18,.95) 0,rgba(52,14,18,.88) 480px,rgba(52,14,18,.3) 720px,rgba(24,33,58,0) 1000px,#18213A 1215px)}.schlecht .st{background:#C8372D}#ti{white-space:nowrap}.bet{font-size:150px;letter-spacing:-.045em;white-space:nowrap}.von{font-family:Inter;font-weight:700;font-size:42px;letter-spacing:0;margin-top:6px}
.foto{position:absolute;background:#FBF8F1;padding:16px 16px 0;box-shadow:0 26px 60px rgba(0,0,0,.6)}.foto i{display:block;background-repeat:no-repeat}.foto span{display:block;color:#18213A;font-weight:800;font-size:32px;text-align:center;line-height:62px}
.clip{position:absolute;top:-34px;width:34px;height:92px;border:7px solid #A9B0C2;border-radius:18px}
#f1{left:452px;top:606px;width:560px}#f1 i{height:452px}
#f2{left:44px;top:722px;width:440px}#f2 i{height:350px}
#f3{left:170px;top:612px;width:740px}#f3 span{line-height:30px}#f3 i{height:484px}
.blase{position:absolute;left:52px;top:594px;background:#fff;color:#18213A;font-weight:900;font-size:42px;line-height:1.08;padding:20px 28px;border-radius:26px;width:400px;box-shadow:0 14px 34px rgba(0,0,0,.45)}
.blase:after{content:'';position:absolute;left:236px;bottom:-30px;border:17px solid transparent;border-top-color:#fff}
.st{position:absolute;left:84px;top:1050px;font-weight:900;font-size:54px;letter-spacing:.03em;color:#fff;background:#2E8B57;border:6px solid #fff;border-radius:14px;padding:8px 26px;white-space:nowrap;box-shadow:0 14px 40px rgba(0,0,0,.45)}
.z{position:absolute;left:80px;right:150px;top:1194px;height:112px;display:flex;align-items:center;font-weight:700;font-size:48px;line-height:1.12;letter-spacing:-.015em}.z b{color:#FFD34D;font-weight:800;white-space:nowrap}
.o{position:absolute;top:1322px;height:172px;width:415px;border-radius:28px;display:flex;align-items:center;gap:22px;padding:0 24px;font-weight:800;font-size:44px;line-height:1.08}.o span{flex:none;width:98px;height:98px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:62px}
#oa{left:80px;background:#2457C5}#oa span{color:#2457C5}#ob{left:515px;background:#B9661A}#ob span{color:#B9661A}
.bk{position:absolute;left:80px;width:850px;top:1512px;height:14px;border-radius:7px;background:rgba(255,255,255,.18);overflow:hidden}.bk i{display:block;height:100%;background:#FFD34D}
.q{position:absolute;left:80px;right:150px;top:1512px;font-weight:500;font-size:27px;line-height:1.35;color:#C9CEDB}
#sl{position:absolute;left:80px;width:850px;top:1188px;height:308px;border-radius:32px;background:#C8372D;padding:36px 46px;box-shadow:0 20px 60px rgba(0,0,0,.5)}#sl .f{font-family:'Source Serif 4';font-weight:900;font-size:78px;line-height:1.02;letter-spacing:-.025em}#sl .k{margin-top:18px;font-weight:800;font-size:43px}#sl .y{margin-top:8px;font-weight:600;font-size:37px;color:#FFE7E3}
#w{position:absolute;inset:0;background:#fff}
#aufruf{position:absolute;left:80px;right:150px;top:1518px;font-weight:800;font-size:42px;color:#FFD34D;display:none}
"""
JS = r"""const $=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ein=(t,s,d)=>cl((t-s)/d),ease=x=>1-Math.pow(1-x,3),back=x=>x<=0?0:x>=1?1:1+2.9*Math.pow(x-1,3)+1.9*Math.pow(x-1,2);
const zoom=(i,z)=>{const e=$(i).firstElementChild;e.style.backgroundSize=(e.dataset.w*z)+'px auto'};
const op=(e,v)=>e.style.opacity=v,tf=(e,v)=>e.style.transform=v,euro=v=>{let x=v.toFixed(Number.isInteger(BETRAG)?0:2),[g,c]=x.split('.');if(g.length>4)g=g.replace(/\B(?=(\d{3})+$)/g,'’');return g+(c?','+c:'')+' '+WAEHRUNG};
window.render=T=>{let t=T;const loop=ein(T,Z.ende-.22,.18);if(T>=Z.ende-.04)t=0;
 const n=t>=Z.auf,g=ein(t,Z.geg,.3),e=ease(ein(t,Z.auf,.35)),cd=t>=Z.count&&!n;
 op($('bg1'),n?0:1);op($('v1'),n?0:1);op($('bg2'),n?1:0);op($('v2'),n?1:0);
 tf($('bg1').firstElementChild,`scale(${1+.012*t})`);tf($('bg2').firstElementChild,`scale(${1.08-.012*(t-Z.auf)})`);
 // entsetztes Gesicht: ab Bild 1 da, zuckt beim Stromausfall
 const im=.1*Math.exp(-t*5),z2=t>2.2&&!n?.09*Math.exp(-(t-2.2)*5):0,wz=t>2.2&&t<2.7?Math.sin(t*80)*7*(2.7-t)/.5:0;
 op($('f1'),n?0:1);tf($('f1'),`translate(${wz}px,${g?F2*ease(g)*14:0}px) rotate(${3+Math.sin(t*1.3)*.7}deg) scale(${1+im+z2+(cd?.02*Math.abs(Math.sin((t-Z.count)*6)):0)-.05*F2*ease(g)})`);
 zoom('f1',1+.012*t);
 op($('f2'),F2&&g>0&&!n?1:0);tf($('f2'),`translate(${(1-back(g))*-560}px,0) rotate(${-4+Math.sin(t*1.5)*.7}deg)`);
 const bl=back(ein(t,Z.geg+.3,.25));op($('bl'),F2&&bl>0&&!n?1:0);tf($('bl'),`scale(${bl})`);$('bl').style.transformOrigin='60% 120%';
 const h=back(ein(t,Z.auf,.35));op($('f3'),n?1:0);tf($('f3'),`rotate(${-2.5+Math.sin(t*1.5)*.6}deg) scale(${.72+.28*h})`);zoom('f3',1+.009*Math.max(0,t-Z.auf));
 const s=ein(t,Z.auf+.55,.2);op($('st'),s>0&&t<Z.schluss?1:0);tf($('st'),`rotate(${-6}deg) scale(${s<1?2.6-1.6*s:1+.1*Math.exp(-(t-Z.auf-.75)*9)*Math.cos((t-Z.auf-.75)*28)})`);
 op($('ti'),n?0:1);op($('er'),n?1:0);if(n)$('bet').textContent=BETRAG?euro(BETRAG*ease(ein(t,Z.auf+.05,.8))):GROSS;
 ZE.forEach((a,i)=>{const b=i+1<ZE.length?ZE[i+1]:Z.auf,q=i==0&&t<1?1:ease(ein(t,a,.25));op($('z'+i),t>=a&&t<b?q:0);tf($('z'+i),`translateY(${(1-q)*24}px)`)});
 op($('gr'),n&&t<Z.schluss?ease(ein(t,Z.auf+.7,.3)):0);
 const p=cd?1+.045*Math.abs(Math.sin((t-Z.count)*5.6)):1,ja=$(RICHTIG=='A'?'oa':'ob'),nein=$(RICHTIG=='A'?'ob':'oa');
 tf(ja,`scale(${p})`);tf(nein,`scale(${p*(1-.08*e)})`);op(nein,1-.72*e);op(ja,1);
 const jf=RICHTIG=='A'?'#2457C5':'#B9661A';ja.style.background=n?'#2E8B57':jf;ja.firstElementChild.style.color=n?'#2E8B57':jf;ja.firstElementChild.textContent=n?'✓':RICHTIG;
 op($('bk'),cd?1:0);$('bar').style.width=100*(1-cl((t-Z.count)/(Z.auf-Z.count)))+'%';op($('q'),n?e:0);
 op($('sl'),t>=Z.schluss?1:0);tf($('sl'),`translateY(${(1-back(ein(t,Z.schluss,.4)))*760}px)`);
 op($('w'),n&&t<Z.auf+.22?.6*(1-ein(t,Z.auf,.22)):0);document.body.style.opacity=T>=Z.ende-.04?1:1-.5*loop};
// Texte einpassen; Rest-Überlauf wird gemeldet
const enge=[];const fit=(e,ok,min)=>{let px=parseFloat(getComputedStyle(e).fontSize);while(!ok()&&px>min){px-=2;e.style.fontSize=px+'px'}if(!ok())enge.push(e.id||e.className)};
window.vorbereiten=()=>{fit($('ti'),()=>$('ti').scrollWidth<=$('ti').clientWidth+1,72);
 $('bet').textContent=BETRAG?euro(BETRAG):GROSS;fit($('bet'),()=>$('bet').scrollWidth<=900,70);fit($('ja'),()=>$('ja').scrollWidth<=900,40);
 document.querySelectorAll('.z').forEach(e=>fit(e,()=>e.firstElementChild.offsetHeight<=116&&e.firstElementChild.scrollWidth<=850,36));
 ['oa','ob'].forEach(i=>{const e=$(i),d=e.lastElementChild;fit(e,()=>d.offsetHeight<=156&&d.scrollWidth<=d.clientWidth+1,30)});
 fit($('bl'),()=>$('bl').offsetHeight<=140,30);fit($('sf'),()=>$('sf').offsetHeight<=84,50);fit($('sy'),()=>$('sy').offsetHeight<=48,26);fit($('st'),()=>$('st').offsetWidth<=660,34);return enge};
window.story=()=>{render(Z.count-.6);op($('aufruf'),1);$('aufruf').style.display='block';ZE.forEach((a,i)=>op($('z'+i),i==1?1:0));tf($('z1'),'none')};
render(0);
"""


def m(t):  # [Klammern] = gelb, | = Zeilenumbruch
    return re.sub(r"\[([^\]]+)\]", r"<b>\1</b>", html.escape(t).replace("\u00ad", "&shy;")).replace("|", "<br>")


def bild(e, box):
    """e: {pixabay, pos, zoom} -> CSS (füllt den Rahmen, zoom >= 1) und Bildbreite in px"""
    from PIL import Image
    p = BASIS / "img" / f"{e['pixabay']}.jpg"
    w, h = Image.open(p).size
    bw, bh = BOX[box]
    breite = max(bw, bh * w / h) * max(1.0, float(e.get("zoom", 1)))
    b64 = base64.b64encode(p.read_bytes()).decode()
    return f"background-image:url(data:image/jpeg;base64,{b64});background-size:{breite:.0f}px auto;background-position:{e.get('pos', '50% 50%')}", breite


def seite(r):
    t, b = r["foto"], r["bilder"]
    f2 = bool(b.get("gegenseite"))
    st = {k: bild(v, k) for k, v in {"bg1": b["szene"], "bg2": b.get("szene2", b["szene"]), "f1": b["vorher"],
                                     "f2": b.get("gegenseite", b["vorher"]), "f3": b["nachher"]}.items()}
    from PIL import Image, ImageStat
    hell = lambda e: min(1, 88 / max(1, ImageStat.Stat(Image.open(BASIS / "img" / f"{e['pixabay']}.jpg").convert("L")).mean[0]))
    fl = {"bg1": f";filter:brightness({hell(b['szene']):.2f})", "bg2": ";filter:blur(7px)"}  # helle Szenen abdunkeln
    i = lambda k: f'<i data-w="{st[k][1]:.0f}" style="{st[k][0]}{fl.get(k, "")}"></i>'
    zl = [[0, t["zeilen"][0]], [2.2, t["zeilen"][1]], [Z["geg"], t["zeilen"][2]], [Z["count"], "Wie hat das Gericht entschieden?"]]
    z = "".join(f'<div class="z" id="z{n}"><span>{m(x[1])}</span></div>' for n, x in enumerate(zl))
    titel = f'{html.escape(t["titel"][0])}<br><em>{html.escape(t["titel"][1])}</em>'
    konst = (f"const Z={json.dumps(Z)},BETRAG={json.dumps(t.get('betrag'))},WAEHRUNG={json.dumps(t.get('waehrung', '€'))},"
             f"GROSS={json.dumps(t.get('gross', ''))},RICHTIG={json.dumps(r['richtig'])},F2={1 if f2 else 0},ZE={json.dumps([x[0] for x in zl])};")
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{t.get('ausgang', 'gut')}">
<div class="bg" id="bg1">{i('bg1')}</div><div class="v" id="v1"></div><div class="bg" id="bg2">{i('bg2')}</div><div class="v" id="v2"></div><div class="unten"></div>
<div class="kopf"><span class="fall">ECHTER FALL {r['nr']}</span><span class="p">{r['land']}</span></div>
<div class="foto" id="f1"><div class="clip" style="right:70px"></div>{i('f1')}<span>{html.escape(b['vorher'].get('name', ''))}</span></div>
<div class="foto" id="f2"><div class="clip" style="left:60px"></div>{i('f2')}<span>{html.escape(b.get('gegenseite', {}).get('name', ''))}</span></div><div class="blase" id="bl">{html.escape(t.get('blase', ''))}</div>
<div class="foto" id="f3"><div class="clip" style="left:90px"></div>{i('f3')}<span>&nbsp;</span></div><div class="st" id="st">{html.escape(t['stempel'])}</div>
<div class="t" id="ti">{titel}</div><div class="t" id="er"><div class="ja" id="ja">{html.escape(t['auftakt'])}</div><div class="bet" id="bet"></div><div class="von">{html.escape(t.get('unter', ''))}</div></div>
{z}<div class="z" id="gr"><span>{m(t['grund'])}</span></div><div class="o" id="oa"><span>A</span><div>{html.escape(t['a'])}</div></div><div class="o" id="ob"><span>B</span><div>{html.escape(t['b'])}</div></div>
<div class="bk" id="bk"><i id="bar"></i></div><div class="q" id="q">{html.escape(r['quelle'])}<br>{GILT[r['land']]} · Keine Rechtsberatung · Symbolfotos</div>
<div id="aufruf">Antworte mit A oder B – das Warum kommt per DM.</div>
<div id="sl"><div class="f" id="sf">Hattest du A oder B?</div><div class="k">Schreib's in die Kommentare 👇</div><div class="y" id="sy">{html.escape(t['teilen'])}</div></div><div id="w"></div>
<script>{konst}{JS}</script></body></html>"""


def ton(musik, ziel):
    """Musik (falls vorhanden) + eigene Geräusche: Zucken, Einblenden, Ticken, Auflösung, Stempel"""
    from scipy.io import wavfile
    sr = 48000
    n = int(sr * Z["ende"])
    fx, rs = np.zeros(n), np.random.RandomState(1)
    tt = lambda d: np.arange(int(d * sr)) / sr

    def leg(x, t):
        a = int(t * sr)
        x = x[:n - a]
        fx[a:a + len(x)] += x
    t = tt(.3)
    schlag = np.sin(2 * np.pi * (95 * t - 60 * t * t)) * np.exp(-t * 14) * .5
    leg(schlag, 2.25), leg(schlag, Z["auf"] + .74)
    t = tt(.18)
    for x in (Z["geg"] - .05, Z["auf"] - .1, Z["schluss"] - .05):
        leg(rs.randn(len(t)) * np.sin(np.pi * t / .18) * .09, x)
    t = tt(.09)
    for k, x in enumerate((7.05, 7.5, 7.95)):
        leg(np.sin(2 * np.pi * (1150 if k < 2 else 1500) * t) * np.exp(-t * 50) * .22, x)
    t = tt(.9)
    for k, f in enumerate((784, 988, 1319)):
        leg(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) * .13, Z["auf"] + k * .07)
    if musik:
        tmp = str(ziel) + ".m.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(musik), "-ac", "1", "-ar", str(sr), tmp], check=True)
        x = wavfile.read(tmp)[1].astype(float) / 32768
        pathlib.Path(tmp).unlink()
        x = np.pad(x[:n], (0, max(0, n - len(x))))
        fx += x / max(1e-6, np.sqrt(np.mean(x ** 2))) * .13 * np.minimum(1, (n - np.arange(n)) / sr / .15)
    roh = str(ziel) + ".roh.wav"
    wavfile.write(roh, sr, (np.stack([np.tanh(fx)] * 2, 1) * 32000).astype(np.int16))
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", roh, "-af", "loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000", str(ziel)], check=True)
    pathlib.Path(roh).unlink()


def main(a):
    from playwright.sync_api import sync_playwright
    post, out = json.loads(pathlib.Path(a[0]).read_text(encoding="utf-8")), pathlib.Path(a[1])
    (out / "pruefung").mkdir(parents=True, exist_ok=True)
    doc = seite(post["reel"])
    liste, fehler = [], []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.on("pageerror", lambda x: fehler.append(str(x)))
        pg.set_content(doc, wait_until="load")
        pg.wait_for_timeout(500)
        eng = pg.evaluate("vorbereiten()")
        for i, t in enumerate((0, 3.5, 5.8, 8, 10.5, 13.6)):
            pg.evaluate(f"render({t})")
            p = out / "pruefung" / f"foto_{i}.png"
            pg.screenshot(path=str(p))
            liste.append((p, f"{t} s"))
        pg.evaluate("story()")
        pg.screenshot(path=str(out / "story.png"))
        liste.append((out / "story.png", "Story"))
        b.close()
    werkstatt.kontaktbogen(liste, out / "pruefung" / "foto_bogen.png", breite=430, spalten=4)
    if fehler or eng:
        print("ACHTUNG", {"js_fehler": fehler, "text_zu_lang": eng})
    if "--nur-bilder" not in a:
        ton(a[a.index("--audio") + 1] if "--audio" in a else None, out / "ton.wav")
        r = werkstatt.rendere_video(doc, Z["ende"], out / "reel.mp4", audio=out / "ton.wav", cover=out / "cover.jpg", cover_t=1.0)
        print(f"Reel {r['dauer']} s · {out / 'reel.mp4'}")
    if fehler or eng:
        sys.exit(3)


if __name__ == "__main__":
    main(sys.argv[1:])
