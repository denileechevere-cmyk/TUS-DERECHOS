import streamlit as st
import streamlit.components.v1 as components

import base64
import json
import re
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageFilter

# Carga las imágenes del repositorio y las convierte en datos incrustados.
BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIRS = [BASE_DIR / "IMAGES", BASE_DIR]
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}

def _norm(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())

def _image_files():
    found = []
    seen = set()
    for folder in IMAGE_DIRS:
        if folder.exists():
            for file in folder.rglob("*"):
                if file.is_file() and file.suffix.lower() in IMAGE_EXTS and file not in seen:
                    found.append(file)
                    seen.add(file)
    return found

def _data_uri(path):
    """Prepara cada imagen con remuestreo de alta calidad sin perder el original."""
    ext = path.suffix.lower()
    mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".webp": "image/webp", ".gif": "image/gif"}[ext]
    raw = path.read_bytes()

    # No alterar animaciones. En imágenes fijas, suavizar el remuestreo y
    # ampliar las pequeñas hasta 2x (con un límite para no inflar la app).
    if ext != ".gif":
        try:
            with Image.open(BytesIO(raw)) as source:
                image = source.convert("RGBA" if "A" in source.getbands() else "RGB")
                width, height = image.size
                scale = min(2, 2400 / max(width, height))
                if scale > 1.02:
                    image = image.resize(
                        (round(width * scale), round(height * scale)),
                        Image.Resampling.LANCZOS
                    )
                image = image.filter(ImageFilter.UnsharpMask(radius=1.1, percent=115, threshold=3))
                output = BytesIO()
                if ext in (".jpg", ".jpeg"):
                    image.convert("RGB").save(output, format="JPEG", quality=95, optimize=True, progressive=True)
                elif ext == ".webp":
                    image.save(output, format="WEBP", quality=95, method=6)
                else:
                    image.save(output, format="PNG", optimize=True)
                raw = output.getvalue()
        except Exception:
            # Si un formato no puede procesarse, se entrega el archivo original.
            pass

    encoded = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{encoded}"

_FILES = _image_files()
_ASSETS = {}

def _find_image(*terms):
    # Primero busca coincidencias por nombre; admite nombres con espacios/guiones.
    for term in terms:
        key = _norm(term)
        for file in _FILES:
            if key and key in _norm(file.stem):
                return file
    return None

# Logotipos: se buscan por el nombre del archivo, no por una ruta del navegador.
_logo_derechos = _find_image("Logo_ Los derechos son tuyos", "logo derechos", "logo_derechos")
_logo_cpi = _find_image("logo_cpi", "logo cpi", "cpi logo", "LOGO")
_logo_ea = _find_image("logo_ea", "logo ea", "espacios abiertos logo")
for _key, _file in (("logo_derechos", _logo_derechos), ("logo_cpi", _logo_cpi), ("logo_ea", _logo_ea)):
    if _file:
        _ASSETS[_key] = _data_uri(_file)

# Imágenes de las siete tarjetas. Se priorizan Asset 1.png ... Asset 7.png;
# si no existen, se buscan nombres relacionados o se usan imágenes de IMAGES.
for _i in range(1, 8):
    # Correspondencia de las siete tarjetas con los archivos disponibles.
    # Participación política = Asset 6; justicia = Asset 8.
    _asset_number = {1: 1, 2: 2, 3: 5, 4: 6, 5: 8, 6: 7, 7: 9}[_i]
    _file = _find_image(f"Asset {_asset_number}", f"derecho {_i}", f"derechos {_i}")
    if _file is None:
        _file = _find_image(*([f"foto {_i}", f"imagen {_i}"]))
    if _file is None:
        _folder_images = [f for f in _FILES if BASE_DIR / "IMAGES" in f.parents]
        _used = {v for k, v in _ASSETS.items() if k.startswith("d")}
        _available = [f for f in _folder_images if f not in _used]
        if len(_available) >= _i:
            _file = _available[_i - 1]
    if _file:
        _ASSETS[f"d{_i}"] = _data_uri(_file)

st.set_page_config(page_title="Derechos son tuyos", layout="wide")

HTML = r'''
<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#F6EEEE;--sf:#fff;--tx:#3d343c;--mt:#5d525c;--te:#2bbab6;--re:#bf4d4d;--gr:#a0d39c;--pk:#eccbcf;--mi:#a7d8bb;--ye:#f5eb89}
*{box-sizing:border-box}html{font-size:18px}
html,body{margin:0;height:100%;overflow:hidden;background:var(--bg);color:var(--tx);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;line-height:1.45}
#app{display:flex;flex-direction:column;height:100%}
header{display:flex;align-items:center;gap:.5rem;padding:.3rem .6rem;background:var(--sf);border-bottom:3px solid var(--mi)}
header .lg{flex:1;display:flex;justify-content:space-between;align-items:center;gap:1rem;padding:0 .4rem}header img{max-height:34px;max-width:110px}
.lt{font-weight:900;font-size:1.3rem}
main{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:1rem;width:100%;max-width:760px;margin:0 auto}
nav{display:flex;background:var(--mi);border-top:3px solid var(--te)}
nav button{flex:1;min-height:64px;border:0;background:transparent;color:var(--tx);font:inherit;font-size:.8rem;font-weight:800;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;cursor:pointer}
nav button.on{background:var(--te)}
h1{font-size:1.6rem;line-height:1.2;margin:.2rem 0 .6rem}h2{font-size:1.25rem;margin:.8rem 0 .4rem}p{margin:.5rem 0}
.b{display:inline-flex;align-items:center;justify-content:center;gap:.5rem;min-height:56px;padding:.5rem 1rem;border-radius:14px;border:3px solid var(--mt);background:var(--sf);color:var(--tx);font:inherit;font-weight:800;cursor:pointer;text-decoration:none;text-align:center}
.b.p{background:var(--te);border-color:var(--te)}.b.r{background:var(--re);border-color:var(--re);color:#fff}.b:disabled{opacity:.6}
button:focus-visible,a:focus-visible,textarea:focus-visible{outline:4px solid #1a1a1a;outline-offset:2px}
.col{display:flex;flex-direction:column;gap:.8rem;margin-top:.9rem}.row{display:flex;flex-wrap:wrap;gap:.5rem}
.dc{margin:0}
.dc .ph,.dc img{width:100%;height:200px;object-fit:cover;display:flex;flex-direction:column;align-items:center;justify-content:center}
.dc .bd{padding:.8rem 1rem 1rem}.lb{display:inline-block;padding:.2rem .8rem;font-weight:900;color:#2b2530;margin:-1.6rem 0 .4rem;position:relative}
.ph small{font-size:.7rem}
.box{background:var(--sf);border:3px solid var(--pk);border-radius:14px;padding:.7rem 1rem;margin:.7rem 0}
.tag{color:var(--re);font-weight:800}
.ws{display:grid;grid-template-columns:repeat(10,1fr);gap:2px;max-width:520px;margin:.8rem auto}
.cl{aspect-ratio:1;border:2px solid var(--mi);background:var(--sf);color:var(--tx);border-radius:6px;font:inherit;font-weight:800;font-size:.95rem;padding:0;display:flex;align-items:center;justify-content:center;cursor:pointer}
.cl.s{outline:4px solid var(--re);background:var(--pk)}.cl.h{outline:4px solid #e0a800;background:var(--ye)}
.chips{display:flex;flex-wrap:wrap;gap:.4rem}.chip{border:2px solid var(--mt);border-radius:999px;padding:.15rem .7rem;font-weight:800;font-size:.8rem;background:var(--sf)}.chip.fd{text-decoration:line-through;background:var(--gr);opacity:.8}
.pn{border:3px solid var(--mi);background:var(--sf);border-radius:14px;padding:.6rem 1rem;margin-bottom:.8rem;position:sticky;top:0;z-index:5}
.pn.ok{border-color:#2e9e6a;background:#e4f6ea}.pn.er{border-color:var(--re);background:#fbe9e9}.pn .b{margin-top:.5rem;width:100%}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:.6rem;margin:.8rem 0}
.cd{min-height:104px;border:3px solid var(--mt);border-radius:14px;padding:.3rem;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.2rem;text-align:center;font:inherit;font-size:.78rem;font-weight:800;background:var(--sf);color:var(--tx);cursor:pointer}
.cd.dn{background:var(--te);border-color:var(--te);font-size:1.2rem;font-weight:900}
.op{display:flex;flex-wrap:wrap;gap:.5rem}.op .b{flex:1 1 140px}.op .b.sel{background:var(--gr);border-color:#2e8f55}
#dr{position:fixed;inset:0;background:#0007;z-index:20;display:flex}#dr[hidden],#ts[hidden]{display:none}
#dp{background:var(--bg);width:min(88%,420px);height:100%;overflow-y:auto;padding:1rem}
#ts{position:fixed;top:.6rem;left:50%;transform:translateX(-50%);background:var(--te);color:#1a1a1a;font-weight:800;padding:.6rem 1.2rem;border-radius:14px;z-index:30}
#cf{position:fixed;inset:0;pointer-events:none;z-index:25}
.pw{position:relative;margin:0 0 2.4rem;border-radius:10px;overflow:hidden;background:#f6eeee}
/* Fotos en color, proporción original y suavizado de alta calidad */
.pw img{display:block;width:100%;height:auto;max-height:520px;object-fit:contain;object-position:center;filter:none;image-rendering:auto;}
.pw .ph{width:100%;min-height:210px;display:flex;flex-direction:column;align-items:center;justify-content:center}
.pw img,.strip img{backface-visibility:visible;transform:none}
.lb{position:absolute;left:50%;bottom:14px;transform:translateX(-50%);display:flex;margin:0;min-height:56px;max-width:92%;padding:.3rem 1.1rem;border:0;font:inherit;font-size:.85rem;font-weight:800;text-align:center;cursor:pointer;box-shadow:0 2px 6px #0004;align-items:center}
.lg0{text-align:center;margin:.2rem 0 .8rem}.lg0 img{max-width:92%;max-height:70px}
.strip{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:.5rem}
.strip img{width:100%;height:130px;object-fit:contain;object-position:center;background:#f6eeee;border-radius:10px;filter:none}
.pn{position:static!important}
.mp{background:var(--bg);border-radius:18px;padding:1rem;max-width:560px;width:100%;max-height:92%;overflow-y:auto}
#md{position:fixed;inset:0;background:#000a;display:flex;align-items:center;justify-content:center;padding:.8rem;z-index:22}#md[hidden]{display:none}
.vd{aspect-ratio:16/9;margin:.6rem 0}.vd iframe{width:100%;height:100%;border:0;border-radius:12px}
textarea{width:100%;font:inherit;border:3px solid var(--mi);border-radius:14px;padding:.7rem;color:var(--tx)}
</style></head><body>
<div id="app"><header><button class="b" style="min-width:56px;padding:0" onclick="dr(1)" aria-label="Menú: sobre nosotros"><svg width="28" height="28" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button><div class="lg" id="lg"></div></header>
<main id="m"></main>
<nav id="nv"></nav></div>
<div id="dr" hidden onclick="if(event.target==this)dr(0)"><div id="dp"></div></div><div id="md" hidden onclick="if(event.target==this)cm()"><div class="mp" id="mb"></div></div><div id="ts" hidden></div><canvas id="cf"></canvas>
<script>
/*ASSETS*/
const A=__ASSETS_JSON__,$=i=>document.getElementById(i);
const R=[
{n:"A tener derecho",c:"#bf4d4d",p:'<circle cx="12" cy="8" r="4"/><path d="M4 21c0-5 4-8 8-8s8 3 8 8z"/>',t:"Todas las personas tenemos derechos, sin importar la edad, el dinero o el lugar donde naciste.",k:"Tus derechos son tuyos. Nadie te los regala: ya los tienes.",u:"https://espaciosabiertos.org/derecho-a-tener-derechos-2/"},
{n:"A la educación",c:"#eccbcf",p:'<path d="M3 5h7a2 2 0 0 1 2 2v13a2 2 0 0 0-2-2H3zM21 5h-7a2 2 0 0 0-2 2v13a2 2 0 0 1 2-2h7z"/>',t:"Todas las personas pueden aprender, a cualquier edad. Aprender también es un derecho.",k:"Nunca es tarde para aprender.",u:""},
{n:"A la información",c:"#2bbab6",p:'<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',t:"Tienes derecho a saber y a recibir información clara, que puedas entender.",k:"Preguntar es tu derecho. Puedes pedir que te lo expliquen otra vez.",u:""},
{n:"A la participación política",c:"#f5eb89",p:'<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8 12l3 3 5-6"/>',t:"Puedes opinar y participar en las decisiones de tu comunidad y de tu país, por ejemplo votando.",k:"Tu voz cuenta.",u:""},
{n:"A la justicia",c:"#bf4d4d",p:'<path d="M12 3v17M6 20h12M4 7h16M4 7l-2.5 6a3 3 0 0 0 5 0zM20 7l-2.5 6a3 3 0 0 0 5 0z"/>',t:"Si te tratan de forma injusta, tienes derecho a pedir ayuda y a que alguien te escuche.",k:"No estás solo ni sola. Hay lugares donde pedir ayuda.",u:""},
{n:"Al trabajo",c:"#a0d39c",p:'<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V4h6v3M3 13h18"/>',t:"Trabajar en condiciones justas, con trato respetuoso y con un pago justo.",k:"Todo trabajo merece respeto y un pago justo.",u:""},
{n:"A la dignidad",c:"#a7d8bb",p:'<path d="M12 21s-8-5-8-11a4.5 4.5 0 0 1 8-3 4.5 4.5 0 0 1 8 3c0 6-8 11-8 11z"/>',t:"Todas las personas merecen respeto por el simple hecho de ser personas.",k:"Mereces respeto siempre, a cualquier edad.",u:""}];
const TX=["La idea de que toda persona tiene derecho a tener derechos se atribuye a la filósofa Hannah Arendt. Todas las personas tienen derechos humanos que deben ser reconocidos y respetados.","La Constitución de Puerto Rico dice que toda persona tiene derecho a una educación que desarrolle su personalidad y fortalezca el respeto a los derechos humanos. La enseñanza pública es gratuita en la escuela primaria y secundaria.","Todas las personas tienen derecho a conocer la información pública que está en manos del Gobierno. Conocerla nos permite opinar y participar en las decisiones.","En una democracia, las personas tienen derecho a participar y decidir cómo se gobierna el País. Participar es más que votar: es opinar y proponer sobre lo que nos afecta.","Es el derecho de todas las personas a usar las herramientas legales para que se reconozcan y protejan sus demás derechos, en igualdad de condiciones.","Toda persona puede escoger libremente su trabajo, recibir una paga digna y trabajar sin discriminación, en un ambiente seguro.","La dignidad es el valor que tienen todas las personas por el simple hecho de ser personas. Se respeta cuando valoramos por igual a todas."];
R.forEach((r,i)=>r.t=TX[i]);
const VD=[["rMizWVmnEZA","Derecho-FINAL","EA-DERECHOS-01-Derechos-BW"],["fMN7G4piQV0","Educacion-FINAL","EA-DERECHOS-02-Educacion-BW"],["1ZD-S44Y36E","Informacion-FINAL","EA-DERECHOS-03-Informacion-BW"],["KL3BpPgW2FY","Opinion-Politica-FINAL","EA-DERECHOS-04-PartPolitica-BW"],["YurWptHGE5M","Acceso-Justicia-FINAL","EA-DERECHOS-05-Justicia-BW"],["p4gJn6G36VM","Trabajo-FINAL","EA-DERECHOS-06-Trabajo-BW"],["yTGCsf9OpmA","Dignidad-FINAL","EA-DERECHOS-07-Dignidad-BW"]];
const WU="https://espaciosabiertos.org/wp-content/uploads/",ORG_EMAIL=""; /* [POR CONFIRMAR] correo de la organización */
const POOL="DERECHOS EDUCACION JUSTICIA TRABAJO DIGNIDAD VOTO IGUALDAD RESPETO LIBERTAD AYUDA LEY PAZ SALUD VOZ".split(" ");
const QS=[["¿Cuánto conoces tus derechos?",["1 Nada","2 Poco","3 Algo","4 Bastante","5 Mucho"]],["¿Cómo te sientes hoy al pensar en tus derechos?",["Tranquilo o tranquila","Con dudas","Con ganas de aprender","Preocupado o preocupada"]],["¿Alguna vez sentiste que no te respetaban un derecho?",["Sí","No","Prefiero no decir"]]];
const HELP=[["Emergencias","Si hay peligro ahora mismo.","911",0,"911"],["Línea PAS (apoyo emocional)","Primera ayuda psicológica en una crisis.","1-800-981-0023",1,"18009810023"],["Servicios Legales de Puerto Rico","Orientación legal para personas con pocos recursos.","1-800-981-5721",1,"18009815721"],["Procuraduría de las Personas de Edad Avanzada","Defiende los derechos de las personas mayores.","[POR CONFIRMAR]",1,""]];
const ic=(i,s=32,c)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c||"#3d343c"}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${R[i].p}</svg>`;
const B=(t,f,c="")=>`<button class="b ${c}" onclick="${f}">${t}</button>`;
const sh=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const K="ea_derechos_v2";let S={tab:0,fs:0,ans:{},seen:0};
try{S={...S,...JSON.parse(localStorage.getItem(K)||"{}")}}catch(e){}
const save=()=>{try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}};
const toast=t=>{const e=$("ts");e.textContent=t;e.hidden=false;clearTimeout(window._t);window._t=setTimeout(()=>e.hidden=true,4000)};
function conf(){const c=$("cf"),x=c.getContext("2d"),cl=["#bf4d4d","#2bbab6","#a0d39c","#f5eb89","#eccbcf"];c.width=innerWidth;c.height=innerHeight;const P=Array.from({length:120},()=>({x:Math.random()*c.width,y:-Math.random()*c.height*.5,v:2+Math.random()*3,s:6+Math.random()*6,c:cl[Math.random()*5|0],a:Math.random()*6}));let n=0;(function f(){x.clearRect(0,0,c.width,c.height);P.forEach(p=>{p.y+=p.v;p.x+=Math.sin(p.a+=.05);x.fillStyle=p.c;x.fillRect(p.x,p.y,p.s,p.s*.6)});if(++n<180)requestAnimationFrame(f);else x.clearRect(0,0,c.width,c.height)})()}
const fz=d=>{S.fs=Math.max(0,Math.min(4,S.fs+d));document.documentElement.style.fontSize=(18+S.fs*3)+"px";save()};
function dr(o){$("dr").hidden=!o;if(o)$("dp").innerHTML=`<h1>Sobre nosotros</h1><div class="row">${B("A−","fz(-1)")}${B("A+","fz(1)")}<span style="align-self:center">Tamaño de letra</span></div><div class="box"><h2>Espacios Abiertos (EA)</h2><p>Espacios Abiertos es una organización sin fines de lucro, independiente y no partidista que busca crear y fortalecer mecanismos de participación cívica para que las personas en Puerto Rico puedan incidir directa y efectivamente en los procesos sociales, políticos y económicos del país. Aspiramos a una sociedad abierta, transparente y participativa que sea más justa y equitativa para todas y todos en Puerto Rico.</p><a class="b" href="https://espaciosabiertos.org/sobre-nosotros/#mision" target="_blank" rel="noopener">Conocer más sobre EA</a></div><div class="box"><h2>Centro de Periodismo Investigativo (CPI)</h2><p>El Centro de Periodismo Investigativo es una entidad sin fines de lucro creada en 2007 por la periodista Omaya Sosa Pascual y el periodista y abogado Oscar J. Serrano, para fomentar el acceso a la información del pueblo de Puerto Rico mediante tres vías: el periodismo de investigación, la litigación y la formación periodística.</p><a class="b" href="https://periodismoinvestigativo.com/centro/" target="_blank" rel="noopener">Quiénes somos | CPI</a></div><div class="box"><h2>Sobre la serie</h2><p>“Derechos. Son tuyos. Defiéndelos.” es una serie de 7 videos y materiales complementarios, esfuerzo conjunto de Espacios Abiertos y el CPI, con el apoyo de Open Society Foundations y la Fundación Puertorriqueña de las Humanidades. Cada video fue producido por miembros de la Asociación de Documentalistas, convocados y coordinados por Karen Rossi y su compañía RokA Productions.</p></div><div class="col">${B("Cerrar","dr(0)","p")}</div>`}
const ph=(i,k)=>A[k]?`<img src="${A[k]}" alt="${R[i].n}">`:`<div class="ph" style="background:${R[i].c}55">${ic(i,64)}<small>[POR CONFIRMAR: foto]</small></div>`;
const lk0=(u,t)=>u?`<a class="b p" href="${u}" target="_blank" rel="noopener">${t}</a>`:`<button class="b" disabled>${t}: [POR CONFIRMAR]</button>`;
const cm=()=>$("md").hidden=true;
function info(i){const r=R[i],v=VD[i],lc=r.c=="#bf4d4d"?"#fff":"#2b2530";$("mb").innerHTML=`<div style="text-align:center">${ic(i,56)}</div><h2 style="background:${r.c};color:${lc};padding:.4rem .8rem;text-align:center">${i+1}. ${r.n}</h2><p>${r.t}</p><div class="box"><b>Idea clave:</b> ${r.k}</div><div class="vd"><iframe src="https://www.youtube.com/embed/${v[0]}" title="Video: ${r.n}" allowfullscreen></iframe></div><div class="col"><a class="b p" href="https://www.youtube.com/watch?v=${v[0]}" target="_blank" rel="noopener">Ver el video en YouTube</a><a class="b p" href="${WU}${v[1]}.pdf" target="_blank" rel="noopener">Material educativo (PDF)</a><a class="b" href="${WU}${v[2]}.pdf" target="_blank" rel="noopener">Formato libro, blanco y negro (PDF)</a><a class="b" href="https://espaciosabiertos.org/derecho-a-tener-derechos-2/" target="_blank" rel="noopener">Ver la serie completa</a>${B("Cerrar","cm()","r")}</div>`;$("md").hidden=false}
const pg=()=>`<div class="lg0">${A.logo_derechos?`<img src="${A.logo_derechos}" alt="Derechos. Son tuyos. Defiéndelos.">`:"<b>Derechos. Son tuyos. Defiéndelos.</b>"}</div>`+V[S.tab]();
function sm(){const t=$("msg").value.trim();if(!t)return toast("Escribe tu mensaje primero.");if(!ORG_EMAIL)return toast("Falta confirmar el correo de la organización.");window.open("mailto:"+ORG_EMAIL+"?subject="+encodeURIComponent("Mensaje desde la app Derechos")+"&body="+encodeURIComponent(t),"_blank")}
const V=[
()=>`<h1>Tus derechos</h1><p>Toca el nombre de cada derecho para ver su información, su video y sus PDF.</p>${R.map((r,i)=>`<div class="dc"><div class="pw">${ph(i,"d"+(i+1))}<button class="lb" style="background:${r.c};color:${r.c=="#bf4d4d"?"#fff":"#2b2530"}" onclick="info(${i})">${r.n.toUpperCase()}</button></div></div>`).join("")}`,
()=>`<h1>Juega</h1><p>Dos juegos para recordar tus derechos. Sin prisa y sin tiempo límite.</p><div class="box"><h2>1. Sopa de letras</h2>${V.s()}</div><div class="box"><h2>2. Juego de memoria</h2>${V.m()}</div>`,
()=>`<h1>Para mí</h1><h2>Para pensar</h2><p>No hay respuestas buenas ni malas. Tus respuestas se quedan solo en este aparato.</p>${QS.map((q,i)=>`<div class="box"><b>${q[0]}</b><div class="op" style="margin-top:.5rem">${q[1].map((o,j)=>`<button class="b ${S.ans[i]===j?"sel":""}" onclick="an(${i},${j})">${o}</button>`).join("")}</div></div>`).join("")}${Object.keys(S.ans).length?`<p><b>Gracias por pensar en esto. Tus derechos son tuyos.</b></p>`:""}<h2>Si sientes que no respetan tus derechos</h2><div class="box"><p>1. Anota qué pasó, cuándo y dónde.<br>2. Guarda papeles, mensajes o recibos.<br>3. Pide que te expliquen por escrito.<br>4. Busca orientación. No tienes que hacerlo solo o sola.</p><p class="tag">[POR CONFIRMAR: revisar este texto con la parte legal]</p></div><h2>Estamos para ayudarte, cuéntanos:</h2><div class="box"><textarea id="msg" rows="5" oninput="S.msg=this.value;save()" placeholder="Escribe aquí tu mensaje para la organización">${S.msg||""}</textarea><p style="font-size:.8rem">Por favor no escribas datos muy personales, como números de seguro social.</p><div class="col">${B("Enviar mensaje","sm()","p")}</div></div><h2>Teléfonos y recursos</h2><p>Los datos marcados <span class="tag">[POR VERIFICAR]</span> se están confirmando.</p>${HELP.map(h=>`<div class="box"><b>${h[0]}</b><br>${h[1]}<br><b>${h[2]}</b> ${h[3]?'<span class="tag">[POR VERIFICAR]</span>':""}${h[4]?`<br><a class="b" style="margin-top:.4rem" href="tel:${h[4]}">Llamar</a>`:""}</div>`).join("")}<h2>Fotografías</h2><div class="strip">${R.map((r,i)=>A["d"+(i+1)]?`<img src="${A["d"+(i+1)]}" alt="${r.n}">`:"").join("")}</div>`];
let G=null,M,W;
const IC=[["tabla","Tus derechos",'<path d="M12 3v17M6 20h12M4 7h16M4 7l-2.5 6a3 3 0 0 0 5 0zM20 7l-2.5 6a3 3 0 0 0 5 0z"/>'],["jue","Juega",'<rect x="2" y="7" width="20" height="11" rx="5"/><path d="M7 10v5M4.5 12.5h5M16 11h.01M18 14h.01"/>'],["mi","Para mí",'<path d="M12 21s-8-5-8-11a4.5 4.5 0 0 1 8-3 4.5 4.5 0 0 1 8 3c0 6-8 11-8 11z"/>']];
function nv(){$("nv").innerHTML=IC.map((t,i)=>`<button class="${S.tab==i?"on":""}" onclick="tb(${i})"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#3d343c" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${t[2]}</svg>${t[1]}</button>`).join("")}
function tb(i){S.tab=i;G=null;save();render()}
function render(){$("m").innerHTML=pg();$("m").scrollTop=0;nv()}
function rr(){const m=$("m"),t=m.scrollTop;m.innerHTML=pg();m.scrollTop=t}
function an(i,j){S.ans[i]=j;save();rr()}
V.g=()=>G=="s"?V.s():V.m();
function sopa(){const n=10,ws=sh(POOL).slice(0,10).sort((a,b)=>b.length-a.length),g=Array.from({length:n},()=>Array(n).fill("")),pl={},D=[[0,1],[1,0],[1,1]];for(const w of ws){let d0=0;for(let t=0;t<400&&!d0;t++){const d=D[Math.random()*3|0],r=Math.random()*n|0,c=Math.random()*n|0,L=w.length-1;if(r+d[0]*L>=n||c+d[1]*L>=n)continue;if([...w].every((ch,k)=>{const v=g[r+d[0]*k][c+d[1]*k];return !v||v==ch})){[...w].forEach((ch,k)=>g[r+d[0]*k][c+d[1]*k]=ch);pl[w]=[r,c];d0=1}}if(!d0)return sopa()}const L="ABCDEFGHIJLMNOPRSTUV";W={g:g.map(r=>r.map(v=>v||L[Math.random()*L.length|0])),ws,pl,f:{},s:null,h:null,t:"",m:"Selecciona la palabra escondida: toca su primera letra y luego su última letra."};if(M)rr()}
V.s=()=>{const cid=new Set(Object.values(W.f).flat().map(p=>p[0]*10+p[1])),n=Object.keys(W.f).length;return `<div class="pn ${W.t}" role="status">${W.m}</div>${n==W.ws.length?`<div class="col">${B("Otra vez","sopa()","p")}</div>`:""}<div class="ws">${W.g.map((row,i)=>row.map((ch,j)=>{const s=W.s&&W.s[0]==i&&W.s[1]==j,h=W.h&&W.h[0]==i&&W.h[1]==j;return `<button class="cl ${s?"s":""} ${h?"h":""}" style="${cid.has(i*10+j)?"background:#a0d39c":""}" onclick="tap(${i},${j})">${ch}</button>`}).join("")).join("")}</div><div class="chips">${W.ws.map(w=>`<span class="chip ${w in W.f?"fd":""}">${w}</span>`).join("")}</div><div class="col">${n<W.ws.length?B("Pista","hint()","p")+B("Reiniciar","sopa()"):""}</div>`};
function tap(i,j){if(!W.s){W.s=[i,j];W.h=null;W.t="";W.m="Muy bien. Ahora toca la última letra.";return rr()}const[a,b]=W.s;if(a==i&&b==j){W.s=null;W.m="Quitamos esa letra. Toca otra para empezar.";return rr()}if(a==i||b==j||Math.abs(i-a)==Math.abs(j-b)){const dr=Math.sign(i-a),dc=Math.sign(j-b),L=Math.max(Math.abs(i-a),Math.abs(j-b))+1,cs=Array.from({length:L},(_,k)=>[a+dr*k,b+dc*k]),s=cs.map(p=>W.g[p[0]][p[1]]).join(""),rv=[...s].reverse().join(""),w=W.ws.find(w=>!(w in W.f)&&(w==s||w==rv));if(w){W.f[w]=cs;W.s=null;W.h=null;W.t="ok";W.m=`¡Encontraste ${w}!`;if(Object.keys(W.f).length==W.ws.length){W.m="¡Felicidades! Encontraste todas las palabras. ¡Muy bien hecho!";conf()}return rr()}}W.s=null;W.t="er";W.m="Esas letras no forman una de las palabras. No pasa nada. Toca la primera letra y luego la última, o usa la Pista.";rr()}
function hint(){const w=W.ws.find(w=>!(w in W.f));W.h=W.pl[w];W.s=null;W.t="";W.m="Pista: una palabra empieza en la letra marcada. Tiene "+w.length+" letras.";rr()}
function memo(){M={c:sh([...R.keys()].flatMap(i=>[i,i])),o:[],d:[],p:null};rr()}
const cf=i=>ic(i,38,R[i].c=="#f5eb89"||R[i].c=="#eccbcf"?"#3d343c":R[i].c)+`<span>${R[i].n}</span>`;
V.m=()=>{const p=M.p,end=M.d.length==M.c.length;return `<div class="pn ${p?p.ok?"ok":"er":""}" role="status">${end?"¡Felicidades! Encontraste todas las parejas. ¡Muy bien hecho!":p?p.t+B(p.ok?"Seguir":"Entendido","nx()","p"):"Toca una carta. Busca su pareja: el mismo símbolo."}</div>${end?`<div class="col">${B("Otra vez","memo()","p")}</div>`:""}<div class="grid">${M.c.map((c,i)=>{const u=M.o.includes(i)||M.d.includes(i);return `<button class="cd ${u?"":"dn"}" style="${u?"border-color:"+R[c].c:""}" onclick="fl(${i})">${u?cf(c):"¡ea!"}</button>`}).join("")}</div>${end?"":B("Reiniciar","memo()")}`};
function fl(i){if(M.p||M.o.includes(i)||M.d.includes(i))return;M.o.push(i);if(M.o.length==2){const[a,b]=M.o.map(k=>M.c[k]);if(a==b){M.d.push(...M.o);M.p={ok:1,t:`¡Pareja! ${R[a].n}. ${R[a].k} `};if(M.d.length==M.c.length){M.p=null;conf()}if(M.p==null)M.o=[]}else M.p={ok:0,t:`Casi. Una carta es «${R[a].n}» y la otra es «${R[b].n}». No son iguales. Prueba con otras. `}}rr()}
function nx(){M.o=[];M.p=null;rr()}
if(S.seen)toast("¡Qué bueno verte!");S.seen=1;save();
document.documentElement.style.fontSize=(18+S.fs*3)+"px";
$("lg").innerHTML=(A.logo_cpi?`<img src="${A.logo_cpi}" alt="CPI">`:'<span class="lt">CPI</span>')+(A.logo_ea?`<img src="${A.logo_ea}" alt="¡ea!">`:'<span class="lt" style="color:#bf4d4d">¡ea!</span>');
sopa();memo();render();
</script></body></html>
'''

HTML = HTML.replace("__ASSETS_JSON__", json.dumps(_ASSETS))

components.html(HTML, height=900, scrolling=True)
