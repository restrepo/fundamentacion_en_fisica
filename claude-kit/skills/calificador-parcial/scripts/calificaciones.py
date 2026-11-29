#!/usr/bin/env python3
"""Página «Calificaciones» de un examen a partir de las notas por estudiante y sus fotos.

Uso:
    python3 -B calificaciones.py EXAMEN.json CARPETA -o calificaciones.html
        [--rotar e2-p2=180,e3-p1=90] [--fecha "26 de noviembre de 2026"]
        [--calificador https://claude.ai/artifact/…]

CARPETA (fuera del repositorio: tiene datos de estudiantes) contiene:
  notas_e1.txt, notas_e2.txt, …   una por estudiante, en el formato de abajo
  orig/e1-p1.jpg, orig/e1-p2.jpg, …   fotos originales (orig/e7-p2b.jpg = respaldo de la pág. 2)

Formato de notas_eN.txt (UTF-8, una línea por apartado, en el orden de la rúbrica):
    e1 Nombre Completo 1234567890 correo@udea.edu.co 26 nov 11:17
    nota_envio: (opcional) aviso sobre el envío: fotos faltantes, giradas, fuera de hora…
    1-a 12 lo que escribió el estudiante | comentario del puntaje
    1-b 11 … | …
    obs: una o dos frases generales para el estudiante

Los id de apartado y sus máximos salen de EXAMEN.json (el mismo del calificador).
--rotar gira las fotos indicadas (grados en sentido antihorario) para mostrarlas derechas.
"""
import argparse, base64, glob, html, io, json, os, re, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
esc = html.escape
fmt = lambda v, d=1: f"{v:.{d}f}".replace(".", ",")
fp = lambda v: fmt(v, 1) if v % 1 else str(int(v))
estado = lambda n: "ok" if n >= 3.5 else ("medio" if n >= 3 else "bajo")


def foto_web(ruta, grados):
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    if grados:
        im = im.rotate(grados, expand=True)
    im.thumbnail((1400, 1400))
    b = io.BytesIO(); im.save(b, "JPEG", quality=72)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def leer_notas(f, rubrica):
    L = [l for l in Path(f).read_text(encoding="utf-8").strip().split("\n") if l.strip()]
    m = re.match(r"(e\d+) (.+?) (\d{6,}) (\S+@\S+) (.+)$", L[0])
    if not m:
        sys.exit(f"{f}: la primera línea debe ser «eN Nombre Identificación correo fecha»")
    e = dict(id=m.group(1), nombre=m.group(2), ident=m.group(3), correo=m.group(4),
             enviado=m.group(5), nota_envio="", p={}, obs="")
    for l in L[1:]:
        if l.startswith("nota_envio:"):
            e["nota_envio"] = l.split(":", 1)[1].strip(); continue
        if l.startswith("obs:"):
            e["obs"] = l.split(":", 1)[1].strip(); continue
        rid, pts, resto = l.split(" ", 2)
        lec, _, com = resto.partition(" | ")
        e["p"][rid] = (float(pts.replace(",", ".")), lec.strip(), com.strip())
    faltan = {r[0] for r in rubrica} - set(e["p"])
    if faltan:
        sys.exit(f"{f}: faltan los apartados {sorted(faltan)}")
    for rid, _, _, mx in rubrica:
        if not 0 <= e["p"][rid][0] <= mx:
            sys.exit(f"{f}: {rid} tiene {e['p'][rid][0]} puntos y el máximo es {mx}")
    return e


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("examen_json"); ap.add_argument("carpeta"); ap.add_argument("-o", default="calificaciones.html")
    ap.add_argument("--rotar", default=""); ap.add_argument("--fecha", default="")
    ap.add_argument("--calificador", default="")
    a = ap.parse_args()
    J = json.loads(Path(a.examen_json).read_text(encoding="utf-8"))
    RUB = [(x["id"], p["n"], x["txt"], x["max"]) for p in J["problemas"] for x in p["partes"]]
    PROB = {p["n"]: p["titulo"] for p in J["problemas"]}
    MAXP = {n: sum(m for _, p, _, m in RUB if p == n) for n in PROB}
    TOTAL = sum(m for *_, m in RUB)
    ESC = J.get("escala_max", 5)
    rot = {k: int(v) for k, v in (x.split("=") for x in a.rotar.split(",") if x)}
    C = Path(a.carpeta)
    EX = []
    for f in sorted(C.glob("notas_e*.txt"), key=lambda x: int(re.search(r"\d+", x.stem).group())):
        e = leer_notas(f, RUB)
        e["porprob"] = {n: sum(e["p"][r][0] for r, p, _, _ in RUB if p == n) for n in PROB}
        e["total"] = sum(e["porprob"].values())
        e["nota"] = round(e["total"] / TOTAL * ESC + 1e-9, 1)
        fotos = sorted(C.glob(f"orig/{e['id']}-p*.jpg"), key=lambda x: x.stem)
        e["fotos"] = [(x.stem.split("-p", 1)[1], foto_web(x, rot.get(x.stem, 0))) for x in fotos]
        EX.append(e)
    if not EX:
        sys.exit("No hay archivos notas_e*.txt en " + str(C))
    notas = [e["nota"] for e in EX]; prom = sum(notas) / len(notas)
    orden = sorted(EX, key=lambda x: x["nombre"])
    th = "".join(f'<th class="num" title="{esc(PROB[n])}">P{n}<span class="max">/{fp(MAXP[n])}</span></th>' for n in PROB)
    tb = "".join(f'<tr><td><a href="#{e["id"]}" class="enlace-est">{esc(e["nombre"])}</a></td><td class="num">{e["ident"]}</td>'
                 + "".join(f'<td class="num">{fp(e["porprob"][n])}</td>' for n in PROB)
                 + f'<td class="num fuerte">{fp(e["total"])}</td><td class="num"><span class="nota-chip {estado(e["nota"])}">{fmt(e["nota"])}</span></td></tr>'
                 for e in orden)
    tsv = "\t".join(["Estudiante", "Identificación", "Correo"] + [f"P{n}" for n in PROB] + ["Total", "Nota"]) + "\n" + "\n".join(
        "\t".join([e["nombre"], e["ident"], e["correo"]] + [fp(e["porprob"][n]) for n in PROB] + [fp(e["total"]), fmt(e["nota"])]) for e in orden)
    promp = "".join(f'<td class="num">{fmt(sum(e["porprob"][n] for e in EX) / len(EX))}</td>' for n in PROB)
    listado = f'''
<section class="vista" id="v-listado" data-vista="listado">
  <div class="resumen">
    <div><span class="etiqueta">Exámenes calificados</span><b>{len(EX)}</b></div>
    <div><span class="etiqueta">Nota promedio</span><b>{fmt(prom)}</b></div>
    <div><span class="etiqueta">Con 3,0 o más</span><b>{sum(n >= 3 for n in notas)} de {len(EX)}</b></div>
    <div><span class="etiqueta">Rango</span><b>{fmt(min(notas))} – {fmt(max(notas))}</b></div>
  </div>
  <div class="panel">
    <div class="fila-tit"><h2>Listado de la sesión</h2><button id="copiar" type="button">Copiar como tabla</button></div>
    <div class="marco"><table class="listado">
      <thead><tr><th>Estudiante</th><th class="num">Identificación</th>{th}<th class="num">Total<span class="max">/{fp(TOTAL)}</span></th><th class="num">Nota</th></tr></thead>
      <tbody>{tb}</tbody>
      <tfoot><tr><td>Promedio por problema</td><td></td>{promp}<td class="num">{fmt(sum(e["total"] for e in EX) / len(EX))}</td><td class="num">{fmt(prom)}</td></tr></tfoot>
    </table></div>
    <p class="nota-pie">Nota = puntos ÷ {fp(TOTAL)} × {fmt(ESC)}, redondeada a una décima. Las unidades solo se exigen en la respuesta final. La tabla copiada incluye el correo de cada estudiante y se pega directo en una hoja de cálculo.</p>
  </div>
</section>'''
    vistas = []
    for e in EX:
        bloques = []
        for n, tit in PROB.items():
            fr = []
            for rid, p, txt, mx in RUB:
                if p != n: continue
                pts, lec, com = e["p"][rid]
                cl = "lleno" if pts == mx else ("cero" if pts == 0 else "parcial")
                fr.append(f'<tr><td class="ap"><b>{rid}</b> {esc(txt)}<div class="lec">Escribió: {esc(lec)}</div><div class="com">{esc(com)}</div></td>'
                          f'<td class="num pts {cl}">{fp(pts)}<span class="max">/{fp(mx)}</span></td></tr>')
            bloques.append(f'<tr class="prob"><td>{n}. {esc(tit)}</td><td class="num">{fp(e["porprob"][n])}<span class="max">/{fp(MAXP[n])}</span></td></tr>' + "".join(fr))
        fotos = "".join(f'<button type="button" class="foto" data-src="{i}" aria-label="Ampliar página {lab}"><img src="{src}" alt="Página {lab} del examen de {esc(e["nombre"])}" loading="lazy">'
                        f'<span>Pág. {lab.replace("b", " (respaldo)")}</span></button>' for i, (lab, src) in enumerate(e["fotos"]))
        aviso = f'<p class="aviso">{esc(e["nota_envio"])}</p>' if e["nota_envio"] else ""
        vistas.append(f'''
<section class="vista" id="v-{e["id"]}" data-vista="{e["id"]}" hidden>
  <div class="cabeza">
    <div class="datos"><h2>{esc(e["nombre"])}</h2>
      <p class="meta">Identificación {e["ident"]} · {esc(e["correo"])} · enviado el {esc(e["enviado"])}</p></div>
    <div class="nota-grande"><span class="valor {estado(e["nota"])}">{fmt(e["nota"])}</span><span class="detalle">{fp(e["total"])} de {fp(TOTAL)} puntos</span></div>
  </div>
  {aviso}
  <div class="rejilla">
    <div class="panel"><div class="marco"><table class="rubrica"><thead><tr><th>Apartado, lo que escribió y comentario</th><th class="num">Puntos</th></tr></thead><tbody>{"".join(bloques)}</tbody></table></div>
      <p class="obs"><span class="etiqueta">Observaciones</span> {esc(e["obs"])}</p></div>
    <div class="panel fotos-panel"><h3>Páginas del examen</h3><div class="fotos" data-est="{e["id"]}">{fotos}</div></div>
  </div>
</section>''')
    def corto(nombre):
        w = nombre.split()
        primero = w[1] if w[0] in ("María", "Juan", "José", "Ana", "Luis") and len(w) > 3 else w[0]
        return f"{primero} {w[-2] if len(w) >= 3 else w[-1]}"
    pest = '<a href="#listado" data-ir="listado">Listado de la sesión</a>' + "".join(
        f'<a href="#{e["id"]}" data-ir="{e["id"]}">{esc(corto(e["nombre"]))}<span class="mini {estado(e["nota"])}">{fmt(e["nota"])}</span></a>' for e in EX)
    etiqueta = " · ".join(x for x in [J.get("curso", ""), J.get("codigo", ""), J.get("examen", ""), J.get("tema", "").capitalize(), a.fecha] if x)
    enlaces = (f'<p class="enlaces"><span class="etiqueta">Calificador del {esc(J.get("examen", ""))}</span> '
               f'<a href="{esc(a.calificador)}#profesor" target="_blank" rel="noopener">Modo profesor ↗</a> '
               f'<a href="{esc(a.calificador)}#estudiante" target="_blank" rel="noopener">Modo estudiante ↗</a></p>') if a.calificador else ""
    pl = (AQUI.parent / "assets" / "plantilla_calificaciones.html").read_text(encoding="utf-8")
    out = (pl.replace("__EXAMEN__", esc(J.get("examen", ""))).replace("__ETIQUETA__", esc(etiqueta)).replace("__TOTAL__", fp(TOTAL))
             .replace("__ENLACES__", enlaces).replace("__PESTANAS__", pest).replace("__VISTAS__", listado + "".join(vistas))
             .replace("__TSV__", json.dumps(tsv, ensure_ascii=False)))
    Path(a.o).write_text(out, encoding="utf-8")
    print(f"escrito {a.o} ({len(out) // 1024} KB): {len(EX)} exámenes, promedio {fmt(prom, 2)}")
    for e in orden:
        print(f"  {e['nombre']:40} {fp(e['total']):>5} {fmt(e['nota'])}")


if __name__ == "__main__":
    main()
