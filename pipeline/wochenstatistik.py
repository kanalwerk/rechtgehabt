#!/usr/bin/env python3
"""Recht gehabt? – Wochenstatistik (Sonntag). Drei Varianten zum Vergleich.

  python3 pipeline/wochenstatistik.py <woche.json> <out> [--variante 1|2|3|alle] [--audio musik.wav]

woche.json: {"woche": 49, "von": "30.11.", "bis": "05.12.",
             "faelle": [{"nr": "017", "stimmen": {"A": 0, "B": 1}}, ...]}
Titel, Land, richtige Antwort und Bild kommen aus faelle.json.

Variante 1 «Wochen-Zeugnis»: Karussell 1080×1350 (Titel, eine Folie pro Fall, Schluss).
Variante 2 «Wer hat euch reingelegt?»: Reel 1080×1920, Rangliste vom leichtesten zum schwersten Fall.
Variante 3 «Anzeigetafel»: eine Story 1080×1920 mit allen Fällen, Trefferquote und Ländern.
"""
import argparse, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import werkstatt as W  # noqa: E402

BASIS = pathlib.Path(__file__).resolve().parent.parent
D = W.lade(BASIS / "design.json")
F = D["farben"]
LAND = {"DE": "Deutschland", "AT": "Österreich", "CH": "Schweiz"}

CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:Inter,sans-serif;color:{F['dunkel']};-webkit-font-smoothing:antialiased}}
.serif{{font-family:'Source Serif 4',serif}}
.pill{{display:inline-block;border:2px solid currentColor;border-radius:99px;padding:4px 14px;font-weight:700;
  font-size:22px;letter-spacing:.06em;opacity:.55}}
.pill.an{{background:{F['akzent']};border-color:{F['akzent']};color:#fff;opacity:1}}
.gelb{{background:#FFD34D;color:{F['dunkel']};padding:0 .12em;border-radius:6px}}
"""


def daten(pfad):
    w = W.lade(pfad)
    alle = {f["nr"]: f for f in W.lade(BASIS / "faelle.json")["faelle"]}
    out = []
    for e in w["faelle"]:
        f = alle[e["nr"]]
        t = f["texte"]["de"]
        a, b = e["stimmen"].get("A", 0), e["stimmen"].get("B", 0)
        n = a + b
        richtig = f["richtig"]
        r = e["stimmen"].get(richtig, 0)
        out.append({
            "nr": f["nr"], "land": f["land"], "richtig": richtig, "titel": t["titel"].split(":")[0],
            "frage": t["frage"], "optionen": t["optionen"], "stempel": t.get("reel", {}).get("stempel", ""),
            "bild": BASIS / "img" / f"{f['bild']['pixabay']}.jpg", "pos": f["bild"].get("pos", "50% 40%"),
            "A": a, "B": b, "n": n, "r": r, "quote": (r / n) if n else None})
    n = sum(x["n"] for x in out)
    r = sum(x["r"] for x in out)
    laender = {}
    for x in out:
        l = laender.setdefault(x["land"], [0, 0])
        l[0] += x["r"]
        l[1] += x["n"]
    return w, out, {"n": n, "r": r, "quote": (r / n) if n else None, "laender": laender}


def pz(q):
    return "–" if q is None else f"{round(q * 100)} %"


OHNE_ZAHL = False  # --ohne-stimmenzahl (Wunsch Timo 19.12.2026): Anzahl Stimmen nirgends zeigen, nur Quoten


def stimmen(n):
    if OHNE_ZAHL:
        return ""
    return f"{n} Stimme" if n == 1 else f"{n} Stimmen"


def laender_pills(land):
    return "".join(f'<span class="pill{" an" if l == land else ""}">{l}</span>' for l in D["laender"])


# ------------------------------------------------------------------ Variante 1: Karussell «Wochen-Zeugnis»
def v1(w, faelle, summe, out):
    WD, HD = 1080, 1350
    css = CSS + f"""
.f{{width:{WD}px;height:{HD}px;position:relative;overflow:hidden}}
.dunkel{{background:{F['dunkel']};color:#fff}} .hell{{background:{F['hell']}}}
.raster{{position:absolute;inset:0;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(2,1fr);opacity:.28}}
.raster div{{background-size:cover;background-position:center}}
.verlauf{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(24,33,58,.35) 0%,rgba(24,33,58,.92) 55%,{F['dunkel']} 100%)}}
.inhalt{{position:absolute;left:80px;right:80px}}
.label{{font-weight:800;font-size:30px;letter-spacing:.16em;color:#FFD34D}}
.h1{{font-family:'Source Serif 4';font-weight:900;font-size:104px;line-height:1.1;letter-spacing:-.03em;margin-top:18px}}
.riesig{{font-family:'Source Serif 4';font-weight:900;font-size:300px;line-height:.9;color:#FFD34D;letter-spacing:-.04em}}
.unter{{font-size:38px;color:{F['ged_dunkel']};margin-top:16px;line-height:1.3}}
.wisch{{position:absolute;right:80px;bottom:70px;font-weight:800;font-size:34px;color:#fff}}
.foto{{position:absolute;left:0;right:0;top:0;height:560px;background-size:cover}}
.stempel{{position:absolute;right:60px;top:440px;background:{F['akzent']};color:#fff;font-weight:900;font-size:44px;
  padding:10px 26px;border-radius:12px;transform:rotate(-5deg);box-shadow:0 10px 30px rgba(0,0,0,.35);white-space:nowrap}}
.kopf{{position:absolute;left:80px;right:80px;top:600px;display:flex;align-items:center;gap:12px;font-weight:800;font-size:26px;letter-spacing:.12em}}
.kopf .lp{{margin-left:auto;display:flex;gap:8px}}
.titel{{position:absolute;left:80px;right:80px;top:650px;font-family:'Source Serif 4';font-weight:900;font-size:66px;line-height:1.05;letter-spacing:-.02em}}
.frage{{font-family:Inter;font-weight:600;font-size:36px;color:{F['ged_hell']};margin-top:14px;letter-spacing:0}}
.balken{{position:absolute;left:80px;right:80px;bottom:110px;display:flex;flex-direction:column;gap:22px}}
.b{{position:relative;height:118px;border-radius:20px;background:#fff;display:flex;align-items:center;padding:0 28px;gap:20px}}
.b .fill{{position:absolute;left:0;top:0;bottom:0;opacity:.18;border-radius:20px}}
.b .k{{position:relative;width:62px;height:62px;border-radius:50%;color:#fff;font-weight:900;font-size:34px;display:flex;align-items:center;justify-content:center;flex:none}}
.b .t{{position:relative;font-size:30px;font-weight:600;line-height:1.2;flex:1}}
.b .p{{position:relative;font-family:'Source Serif 4';font-weight:900;font-size:56px}}
.b.ok{{outline:6px solid {F['richtig']}}}
.ok-label{{position:absolute;right:20px;top:-20px;z-index:2;background:{F['richtig']};color:#fff;font-weight:800;font-size:22px;padding:4px 14px;border-radius:99px;letter-spacing:.06em}}
.fuss{{position:absolute;left:80px;right:80px;bottom:46px;font-size:24px;color:{F['ged_hell']};display:flex;justify-content:space-between}}
.land{{display:flex;align-items:center;gap:26px;margin-top:34px}}
.land .n{{width:110px;font-weight:900;font-size:44px}}
.land .bar{{flex:1;height:54px;border-radius:14px;background:{F['flaeche_dunkel']};overflow:hidden}}
.land .bar i{{display:block;height:100%;background:#FFD34D}}
.land .q{{width:170px;text-align:right;font-family:'Source Serif 4';font-weight:900;font-size:52px}}
.cta{{position:absolute;left:80px;right:80px;bottom:90px;background:{F['akzent']};border-radius:30px;padding:44px 48px}}
.cta b{{display:block;font-family:'Source Serif 4';font-size:84px;line-height:1}}
.cta span{{display:block;font-size:36px;margin-top:12px;color:#FFE7E3;line-height:1.3}}
"""
    folien = []
    raster = "".join(f'<div style="background-image:url({W.bild_uri(x["bild"])});background-position:{x["pos"]}"></div>' for x in faelle[:6])
    folien.append(f"""<div class="f dunkel"><div class="raster">{raster}</div><div class="verlauf"></div>
<div class="inhalt" style="top:120px"><div class="label">WOCHENSTATISTIK · {w['von']}–{w['bis']}</div>
<div class="h1">Wie oft hattet ihr <span class="gelb">recht</span>?</div></div>
<div class="inhalt" style="top:640px"><div class="riesig">{pz(summe['quote'])}</div>
<div class="unter">der Antworten waren richtig<br>{(stimmen(summe['n']) + ' · ') if not OHNE_ZAHL else ''}{len(faelle)} echte Fälle aus DE · AT · CH</div></div>
<div class="wisch">Alle Fälle →</div></div>""")
    for x in faelle:
        bars = ""
        for i, o in enumerate("AB"):
            q = (x[o] / x["n"]) if x["n"] else 0
            ok = o == x["richtig"]
            bars += (f'<div class="b{" ok" if ok else ""}"><div class="fill" style="width:{q*100:.0f}%;background:{F["option"][i]}"></div>'
                     f'<div class="k" style="background:{F["option"][i]}">{o}</div><div class="t">{W.esc(x["optionen"][o])}</div>'
                     f'<div class="p">{pz(q) if x["n"] else "–"}</div>{"<span class=ok-label>SO URTEILTE DAS GERICHT</span>" if ok else ""}</div>')
        info = ("" if OHNE_ZAHL else stimmen(x["n"])) if x["n"] else "Noch keine Stimmen"
        folien.append(f"""<div class="f hell"><div class="foto" style="background-image:url({W.bild_uri(x['bild'])});background-position:{x['pos']}"></div>
<div class="stempel">{W.esc(x['stempel'])}</div>
<div class="kopf">FALL {x['nr']}<span class="lp">{laender_pills(x['land'])}</span></div>
<div class="titel">{W.esc(x['titel'])}<div class="frage">{W.esc(x['frage'])}</div></div>
<div class="balken">{bars}</div><div class="fuss"><span>{info}</span><span>Keine Rechtsberatung · Mit KI erstellt</span></div></div>""")
    land = ""
    for l in D["laender"]:
        r, n = summe["laender"].get(l, [0, 0])
        q = r / n if n else None
        land += f'<div class="land"><div class="n">{l}</div><div class="bar"><i style="width:{(q or 0)*100:.0f}%"></i></div><div class="q">{pz(q)}</div></div>'
    folien.append(f"""<div class="f dunkel"><div class="inhalt" style="top:120px"><div class="label">TREFFERQUOTE NACH LAND</div>
<div class="h1" style="font-size:80px">Welches Recht kennt ihr am besten?</div>{land}</div>
<div class="cta"><b>Folge @rechtgehabt</b><span>Jeden Abend ein neuer echter Fall – und jeden Sonntag die Statistik.</span></div></div>""")
    auftraege = [{"html": f"<html><head><style>{css}</style></head><body>{f}</body></html>", "w": WD, "h": HD,
                  "datei": out / f"v1_folie_{i+1}.png"} for i, f in enumerate(folien)]
    W.rendere_bilder(auftraege)
    W.kontaktbogen([(a["datei"], f"Folie {i+1}") for i, a in enumerate(auftraege)], out / "v1_kontaktbogen.png", spalten=4)


# ------------------------------------------------------------------ Variante 2: Reel «Wer hat euch reingelegt?»
def v2(w, faelle, summe, out, audio=None):
    mit = [x for x in faelle if x["n"]]
    rang = sorted(mit, key=lambda x: (x["quote"], -int(x["nr"])), reverse=True)  # leichtester zuerst
    schwer = rang[-1]
    T0, SCHRITT = 2.6, 1.3
    END = T0 + SCHRITT * len(rang) + 0.6
    css = CSS + f"""
body{{width:1080px;height:1920px;background:{F['dunkel']};color:#fff;overflow:hidden}}
.s{{position:absolute;inset:0}}
.label{{font-weight:800;font-size:34px;letter-spacing:.16em;color:#FFD34D}}
.h1{{font-family:'Source Serif 4';font-weight:900;font-size:118px;line-height:.98;letter-spacing:-.03em;margin-top:20px}}
#s1{{padding:300px 80px 0}}
.mosaik{{position:absolute;left:60px;right:60px;top:720px;display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}
.mosaik div{{height:420px;border-radius:20px;background-size:cover;opacity:.9}}
.zeilen{{position:absolute;left:60px;right:60px;top:330px;display:flex;flex-direction:column;gap:22px}}
.z{{display:flex;align-items:center;gap:24px;background:{F['flaeche_dunkel']};border-radius:24px;padding:18px 26px 18px 18px;opacity:0}}
.z .bild{{width:150px;height:150px;border-radius:16px;background-size:cover;flex:none}}
.z .rang{{font-family:'Source Serif 4';font-weight:900;font-size:64px;width:60px;color:{F['ged_dunkel']}}}
.z .tx{{flex:1;font-family:'Source Serif 4';font-weight:800;font-size:44px;line-height:1.05}}
.z .tx small{{display:block;font-family:Inter;font-weight:700;font-size:24px;letter-spacing:.1em;color:{F['ged_dunkel']};margin-bottom:6px}}
.z .q{{text-align:right;font-family:'Source Serif 4';font-weight:900;font-size:62px}}
.z .q small{{display:block;font-family:Inter;font-weight:700;font-size:22px;color:{F['ged_dunkel']}}}
.z.gut .q{{color:#7BD69C}} .z.schlecht .q{{color:#FF8A7E}}
.titel2{{position:absolute;left:80px;right:80px;top:150px}}
#s3{{opacity:0}}
#s3 .foto{{position:absolute;inset:0;background-size:cover}}
#s3 .verl{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(24,33,58,.2) 0%,rgba(24,33,58,.3) 40%,{F['dunkel']} 70%)}}
#s3 .st{{position:absolute;left:50%;top:560px;transform:translate(-50%,0) rotate(-6deg);background:{F['akzent']};font-weight:900;font-size:110px;padding:14px 40px;border-radius:18px;white-space:nowrap;box-shadow:0 20px 60px rgba(0,0,0,.5)}}
#s3 .tx{{position:absolute;left:80px;right:80px;top:1080px}}
#s3 .tx .h1{{font-size:96px}}
#s3 .tx p{{font-size:40px;color:{F['ged_dunkel']};margin-top:22px;line-height:1.3}}
.folge{{position:absolute;left:50px;right:50px;bottom:120px;background:{F['akzent']};border-radius:32px;padding:40px 50px;opacity:0}}
.folge b{{display:block;font-family:'Source Serif 4';font-size:88px;line-height:1}}
.folge span{{display:block;font-size:40px;color:#FFE7E3;margin-top:10px}}
"""
    zeilen = ""
    for i, x in enumerate(rang):
        cls = "gut" if x["quote"] >= .5 else "schlecht"
        zeilen += (f'<div class="z {cls}" id="z{i}"><div class="rang">{len(rang)-i}</div><div class="bild" style="background-image:url({W.bild_uri(x["bild"])});background-position:{x["pos"]}"></div>'
                   f'<div class="tx"><small>FALL {x["nr"]} · {x["land"]}</small>{W.esc(x["titel"])}</div>'
                   f'<div class="q">{pz(x["quote"])}<small>richtig</small></div></div>')
    body = f"""
<div class="s" id="s1"><div class="label">WOCHENSTATISTIK · {w['von']}–{w['bis']}</div>
<div class="h1" style="font-size:104px">Welcher Fall hat euch <span class="gelb">reingelegt</span>?</div>
<div class="mosaik">{''.join(f'<div style="background-image:url({W.bild_uri(x["bild"])});background-position:{x["pos"]}"></div>' for x in faelle[:6])}</div></div>
<div class="s" id="s2" style="opacity:0"><div class="titel2"><div class="label">VOM LEICHTESTEN ZUM SCHWERSTEN</div></div>
<div class="zeilen">{zeilen}</div></div>
<div class="s" id="s3"><div class="foto" style="background-image:url({W.bild_uri(schwer['bild'])});background-position:{schwer['pos']}"></div><div class="verl"></div>
<div class="st">REINGELEGT!</div><div class="tx"><div class="label">DER HÄRTESTE FALL DER WOCHE</div>
<div class="h1">{W.esc(schwer['titel'])}</div><p>{'Niemand lag richtig.' if not schwer['r'] else 'Nur ' + pz(schwer['quote']) + ' lagen richtig.'} Das Gericht entschied: {schwer['richtig']} – {W.esc(schwer['optionen'][schwer['richtig']])}</p></div>
<div class="folge" id="folge"><b>Folge @rechtgehabt</b><span>Jeden Abend ein neuer echter Fall.</span></div></div>"""
    js = f"""
const $=i=>document.getElementById(i);const ein=(t,a,d)=>Math.max(0,Math.min(1,(t-a)/d));const ease=x=>1-Math.pow(1-x,3);
const N={len(rang)},T0={T0},S={SCHRITT},END={END};
window.render=t=>{{
 const a=ease(ein(t,0,.5));$('s1').style.opacity=t<T0-.3?a:1-ein(t,T0-.3,.3);$('s1').style.transform=`translateY(${{(1-a)*60}}px)`;
 $('s2').style.opacity=t<END?ein(t,T0-.2,.3):1-ein(t,END,.3);
 for(let i=0;i<N;i++){{const z=ease(ein(t,T0+i*S,.45));$('z'+i).style.opacity=z;$('z'+i).style.transform=`translateX(${{(1-z)*-120}}px)`;}}
 const c=ease(ein(t,END+.1,.45));$('s3').style.opacity=c;$('s3').querySelector('.st').style.transform=`translate(-50%,0) rotate(-6deg) scale(${{1+(1-ease(ein(t,END+.4,.35)))*1.4}})`;
 $('s3').querySelector('.st').style.opacity=ein(t,END+.4,.12);
 const f=ease(ein(t,END+2.4,.4));$('folge').style.opacity=f;$('folge').style.transform=`translateY(${{(1-f)*200}}px)`;
}};"""
    dauer = END + 5.2
    html_doc = f"<html><head><style>{css}</style></head><body>{body}<script>{js}</script></body></html>"
    W.rendere_video(html_doc, dauer, out / "v2_reel.mp4", audio=audio, cover=out / "v2_cover.jpg", cover_t=END + 1.5)
    zeiten = [0.8, T0 + 1.0, END - 0.3, END + 1.2, dauer - 0.3]
    bilder = []
    for i, t in enumerate(zeiten):
        p = out / f"v2_{i}.png"
        W.einzelbild(out / "v2_reel.mp4", t, p)
        bilder.append((p, f"{t:.1f} s"))
    W.kontaktbogen(bilder, out / "v2_kontaktbogen.png", spalten=5)


# ------------------------------------------------------------------ Variante 3: Story «Anzeigetafel»
def v3(w, faelle, summe, out):
    css = CSS + f"""
body{{width:1080px;height:1920px;background:{F['hell']};overflow:hidden;position:relative}}
.kopf{{position:absolute;left:70px;right:70px;top:150px}}
.label{{font-weight:800;font-size:30px;letter-spacing:.16em;color:{F['akzent']}}}
.h1{{font-family:'Source Serif 4';font-weight:900;font-size:92px;line-height:1;letter-spacing:-.03em;margin-top:14px}}
.score{{position:absolute;left:70px;right:70px;top:400px;background:{F['dunkel']};color:#fff;border-radius:32px;padding:36px 44px;display:flex;align-items:center;gap:40px}}
.score .gross{{font-family:'Source Serif 4';font-weight:900;font-size:170px;line-height:.9;color:#FFD34D}}
.score .rechts{{font-size:36px;line-height:1.35}} .score .rechts b{{font-size:46px}}
.score .rechts span{{color:{F['ged_dunkel']};font-size:30px}}
.raster{{position:absolute;left:70px;right:70px;top:720px;display:grid;grid-template-columns:repeat(3,1fr);gap:22px}}
.k{{position:relative;height:330px;border-radius:22px;overflow:hidden;background-size:cover;box-shadow:0 8px 24px rgba(24,33,58,.18)}}
.k .v{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(24,33,58,0) 35%,rgba(24,33,58,.92) 100%)}}
.k .t{{position:absolute;left:16px;right:16px;bottom:16px;color:#fff;font-family:'Source Serif 4';font-weight:800;font-size:28px;line-height:1.08}}
.k .t small{{display:block;font-family:Inter;font-size:19px;font-weight:700;letter-spacing:.1em;opacity:.8;margin-bottom:4px}}
.k .m{{position:absolute;right:12px;top:12px;width:78px;height:78px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:900;color:#fff;border:4px solid #fff}}
.k .q{{position:absolute;left:12px;top:14px;background:rgba(24,33,58,.85);color:#fff;font-weight:800;font-size:24px;padding:6px 12px;border-radius:10px}}
.laender{{position:absolute;left:70px;right:70px;top:1460px;display:flex;gap:22px}}
.l{{flex:1;background:#fff;border-radius:22px;padding:22px 26px}}
.l .n{{font-weight:800;font-size:24px;letter-spacing:.12em;color:{F['ged_hell']}}}
.l .q{{font-family:'Source Serif 4';font-weight:900;font-size:68px;line-height:1.05}}
.l .bar{{height:12px;border-radius:6px;background:#E6DFCF;margin-top:8px;overflow:hidden}} .l .bar i{{display:block;height:100%;background:{F['richtig']}}}
.fuss{{position:absolute;left:70px;right:70px;top:1680px;font-size:34px;line-height:1.35}}
.fuss b{{font-family:'Source Serif 4';font-size:46px}}
"""
    kacheln = ""
    for x in faelle:
        if not x["n"]:
            marke, farbe, q = "?", F["ged_hell"], "noch offen"
        else:
            gut = x["quote"] >= .5
            marke, farbe, q = ("✓", F["richtig"], pz(x["quote"])) if gut else ("✗", F["akzent"], pz(x["quote"]))
        kacheln += (f'<div class="k" style="background-image:url({W.bild_uri(x["bild"])});background-position:{x["pos"]}"><div class="v"></div>'
                    f'<div class="q">{q}</div><div class="m" style="background:{farbe}">{marke}</div>'
                    f'<div class="t"><small>FALL {x["nr"]} · {x["land"]}</small>{W.esc(x["titel"])}</div></div>')
    land = ""
    for l in D["laender"]:
        r, n = summe["laender"].get(l, [0, 0])
        q = r / n if n else None
        land += f'<div class="l"><div class="n">{LAND[l].upper()}</div><div class="q">{pz(q)}</div><div class="bar"><i style="width:{(q or 0)*100:.0f}%"></i></div></div>'
    body = f"""<div class="kopf"><div class="label">WOCHENSTATISTIK · {w['von']}–{w['bis']}</div>
<div class="h1">So oft hattet ihr recht</div></div>
<div class="score"><div class="gross">{pz(summe['quote'])}</div><div class="rechts">{("der Antworten richtig<br><span>" + str(len(faelle)) + " echte Fälle</span>") if OHNE_ZAHL else ("<b>" + str(summe['r']) + " von " + str(summe['n']) + "</b> Antworten richtig<br><span>" + stimmen(summe['n']) + " zu " + str(len(faelle)) + " Fällen</span>")}</div></div>
<div class="raster">{kacheln}</div><div class="laender">{land}</div>
<div class="fuss"><b>Und du?</b> Wie viele Fälle hättest du richtig gehabt? Heute um 18:15 kommt der nächste Fall.</div>"""
    W.rendere_bilder([{"html": f"<html><head><style>{css}</style></head><body>{body}</body></html>", "w": 1080, "h": 1920,
                       "datei": out / "v3_story.png"}])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("woche"), ap.add_argument("out")
    ap.add_argument("--variante", default="alle"), ap.add_argument("--audio")
    ap.add_argument("--ohne-stimmenzahl", action="store_true", help="Anzahl Stimmen nicht zeigen, nur Quoten")
    a = ap.parse_args()
    global OHNE_ZAHL
    OHNE_ZAHL = a.ohne_stimmenzahl
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    w, faelle, summe = daten(a.woche)
    if a.variante in ("1", "alle"):
        v1(w, faelle, summe, out)
    if a.variante in ("2", "alle"):
        v2(w, faelle, summe, out, a.audio)
    if a.variante in ("3", "alle"):
        v3(w, faelle, summe, out)
    print("ok", out)


if __name__ == "__main__":
    main()
