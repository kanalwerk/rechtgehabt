"""Recht gehabt? – Vorstellungs-Reel (zum Anheften im Profil, Ansichtsexemplar 01.12.2026).

  python3 pipeline/reel_vorstellung.py <out> [--audio musik.wav]
Ablauf (12 s): schnelle Bildfolge mit Stempeln · «Jeden Abend 18:15 ein echter Fall aus DE · AT · CH» ·
«Du tippst A oder B – wir sagen dir, ob du recht gehabt hast» · «Folge @rechtgehabt».
"""
import base64
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import werkstatt  # noqa: E402

BASIS = pathlib.Path(__file__).resolve().parent.parent
BILDER = [  # (Pixabay-ID, Hintergrund-Position, Verschiebung nach unten, Stempel, Stempel-Abstand von oben)
    (2357621, "50% 50%", 0, "KOPF AB!", 380),
    (2191104, "50% 35%", 0, "VERBOTEN!", 380),
    (3355958, "50% 30%", 320, "DOPPELT?!", 820),
    (5096691, "50% 50%", 0, "WURZEL-ALARM!", 380),
]

CSS = r"""
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#18213A;font-family:'Inter';color:#fff}
.s{position:absolute;inset:0;opacity:0}
.foto{position:absolute;left:-60px;right:-60px;background-size:cover;opacity:0}
.verlauf{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,19,36,.5) 0%,rgba(14,19,36,0) 24%,rgba(14,19,36,0) 44%,rgba(14,19,36,.92) 64%,#0e1324 100%)}
.stempel{position:absolute;right:130px;white-space:nowrap;font-weight:900;font-size:72px;letter-spacing:.04em;color:#fff;background:#C8372D;
  padding:12px 30px;border:6px solid #fff;border-radius:14px;box-shadow:0 14px 40px rgba(0,0,0,.45);opacity:0}
.hook{position:absolute;left:80px;right:150px;bottom:400px}
.vor{font-weight:800;font-size:46px;letter-spacing:.06em;text-transform:uppercase;color:#FFD34D;margin-bottom:18px}
.gross{font-family:'Source Serif 4';font-weight:900;font-size:124px;line-height:.98;letter-spacing:-.035em}
.mark{background:#FFD34D;color:#18213A;padding:0 14px;border-radius:10px;display:inline-block}
.mitte{position:absolute;left:80px;right:150px;top:520px}
.zeit{font-weight:900;font-size:150px;letter-spacing:-.03em;color:#FFD34D}
.txt{font-family:'Source Serif 4';font-weight:900;font-size:92px;line-height:1.02;letter-spacing:-.03em;margin-top:10px}
.laender{display:flex;gap:22px;margin-top:60px}
.p{font-weight:900;font-size:64px;letter-spacing:.08em;border:5px solid #fff;border-radius:999px;padding:12px 40px;background:#C8372D;border-color:#C8372D}
.ab{display:flex;gap:30px;margin-top:70px}
.k{width:200px;height:200px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:120px}
.s4{background:#F4EFE4;color:#18213A}
.folge{font-family:'Source Serif 4';font-weight:900;font-size:120px;line-height:1;letter-spacing:-.03em}
.folge b{display:block;color:#C8372D;font-size:104px;margin-top:20px}
.unter{margin-top:50px;font-weight:700;font-size:56px;line-height:1.2;color:#5A6378}
"""


def seite():
    fotos, stempel = "", ""
    for i, (pid, pos, y, st, sy) in enumerate(BILDER):
        b64 = base64.b64encode((BASIS / "img" / f"{pid}.jpg").read_bytes()).decode()
        fotos += (f'<div class="foto" id="f{i}" style="top:{-300 + y}px;bottom:{180 - y}px;'
                  f'background-image:url(data:image/jpeg;base64,{b64});background-position:{pos}"></div>')
        stempel += f'<div class="stempel" id="st{i}" style="top:{sy}px">{st}</div>'
    body = f"""
<div class="s" id="s1">{fotos}<div class="verlauf"></div>{stempel}
 <div class="hook"><div class="vor">Echte Urteile</div><div class="gross">Hättest <span class="mark">du</span> recht bekommen?</div></div></div>
<div class="s" id="s2"><div class="mitte"><div class="zeit" id="zeit">18:15</div>
 <div class="txt" id="t2">Jeden Abend ein echter Gerichtsfall.</div>
 <div class="laender" id="la"><span class="p" id="p0">DE</span><span class="p" id="p1">AT</span><span class="p" id="p2">CH</span></div></div></div>
<div class="s" id="s3"><div class="mitte"><div class="txt" id="t3">Du tippst auf A oder B.</div>
 <div class="ab"><span class="k" id="ka" style="background:#2457C5">A</span><span class="k" id="kb" style="background:#D9822B">B</span></div>
 <div class="txt" id="t3b" style="margin-top:70px">Wir sagen dir, ob du <span class="mark">recht gehabt</span> hast.</div></div></div>
<div class="s s4" id="s4"><div class="mitte"><div class="folge" id="fo">Folge<b>@rechtgehabt</b></div>
 <div class="unter" id="un">Wie oft liegst du richtig? Jeden Abend um 18:15 ein neuer Fall.</div></div></div>"""
    js = r"""
const $=id=>document.getElementById(id);const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ein=(t,s,d)=>cl((t-s)/d);const ease=x=>1-Math.pow(1-x,3);
const T=[0,3.2,6.4,9.6,12.5];
window.render=function(t){
 ['s1','s2','s3','s4'].forEach((id,i)=>$(id).style.opacity=(t>=T[i]&&t<T[i+1])?1:0);
 // Szene 1: alle 0,8 s ein neues Bild, Stempel knallt rein
 for(let i=0;i<4;i++){const s=i*0.8,e=s+0.8;const an=t>=s&&(t<e||i==3);
  $('f'+i).style.opacity=an?1:0;$('f'+i).style.transform=`scale(${1.04+0.06*cl((t-s)/0.8)})`;
  const st=ein(t,s+0.08,0.16);$('st'+i).style.opacity=an&&st>0?1:0;
  const pop=st<1?(2.8-1.8*st):(1+0.08*Math.exp(-(t-s-0.24)*10)*Math.cos((t-s-0.24)*30));
  $('st'+i).style.transform=`rotate(${-24+16*Math.min(st,1)}deg) scale(${pop})`;}
 // Szene 2
 const z=ease(ein(t,T[1],0.4));$('zeit').style.opacity=z;$('zeit').style.transform=`scale(${1.3-0.3*z})`;
 const a2=ease(ein(t,T[1]+0.5,0.45));$('t2').style.opacity=a2;$('t2').style.transform=`translateY(${(1-a2)*40}px)`;
 for(let i=0;i<3;i++){const p=ease(ein(t,T[1]+1.2+i*0.3,0.35));$('p'+i).style.opacity=p;$('p'+i).style.transform=`scale(${0.6+0.4*p})`;}
 // Szene 3
 const b3=ease(ein(t,T[2],0.4));$('t3').style.opacity=b3;
 const ka=ease(ein(t,T[2]+0.5,0.35)),kb=ease(ein(t,T[2]+0.75,0.35));
 $('ka').style.opacity=ka;$('ka').style.transform=`scale(${0.5+0.5*ka})`;$('kb').style.opacity=kb;$('kb').style.transform=`scale(${0.5+0.5*kb})`;
 const c3=ease(ein(t,T[2]+1.4,0.45));$('t3b').style.opacity=c3;$('t3b').style.transform=`translateY(${(1-c3)*40}px)`;
 // Szene 4
 const f=ease(ein(t,T[3],0.45));$('fo').style.opacity=f;$('fo').style.transform=`scale(${0.9+0.1*f})`;
 $('un').style.opacity=ease(ein(t,T[3]+0.8,0.45));
};render(0);"""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}<script>{js}</script></body></html>'


def main(a):
    out = pathlib.Path(a[0])
    audio = a[a.index("--audio") + 1] if "--audio" in a else None
    out.mkdir(parents=True, exist_ok=True)
    werkstatt.rendere_video(seite(), 12.5, out / "reel.mp4", audio=audio, cover=out / "cover.jpg", cover_t=0.3)
    zeiten = [0.0, 0.5, 1.3, 2.9, 4.6, 7.9, 10.6, 12.3]
    bilder = []
    for i, t in enumerate(zeiten):
        p = out / f"f_{i}.png"
        werkstatt.einzelbild(out / "reel.mp4", t, p)
        bilder.append((p, f"{t:.1f} s"))
    werkstatt.kontaktbogen(bilder, out / "kontaktbogen.png", spalten=4)
    print("ok", out / "reel.mp4")


if __name__ == "__main__":
    main(sys.argv[1:])
