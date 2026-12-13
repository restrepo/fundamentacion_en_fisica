# Instrucciones para Claude Code — Fundamentación en Física

Este repositorio (`restrepo/fundamentacion_en_fisica`) contiene las lecciones
interactivas en HTML generadas a partir del libro *Fundamentación en Física*.
Se publica con GitHub Pages en
<https://restrepo.github.io/fundamentacion_en_fisica/>.

Conversa con el usuario en **español de Colombia y Latinoamérica**.

## Estructura

| Ruta | Qué es |
|---|---|
| `fuentes/<slug>/leccion-fuente.html` | **Fuente editable** de cada lección. Solo se edita aquí. |
| `fuentes/lecciones.json` | Lista de lecciones: slug, archivo de salida y título. |
| `fuentes/_ds/` | Sistema de diseño compartido. |
| `lecciones/*.html` | **Generado.** Nunca se edita a mano; se regenera desde la fuente. |
| `index.html`, `README.md` | Portada del sitio y descripción del repositorio. |
| `claude-kit/skills/` | Skills canónicas: `leccion-a-deck` (construcción y marcado de las actividades), `metodologias-activas` (qué actividad poner y dónde, auditoría pedagógica de una lección, pruebas de entrada y salida y su análisis), `actualizar-repositorio`, `google-form-popup`, `calificador-parcial` (calificador de exámenes, modos profesor y estudiante; su copia canónica vive en el repositorio `restrepo/calificador-examenes`, y esta es una copia sincronizada). |
| `claude-kit/latex/` | Fragmentos LaTeX pendientes de pegar en `main.tex` del libro. |
| `skills/` | Copias empaquetadas (`.skill`) y el paquete `skills-lecciones-interactivas.zip`, que la portada ofrece con botones de descarga. Se regeneran con `python3 -B claude-kit/empaquetar_skills.py` cada vez que cambia una skill. |

Slugs y salidas de los capítulos:

| Capítulo | Slug | Salida |
|---|---|---|
| 0 | `estructura-de-la-materia` | `lecciones/capitulo-0-estructura-de-la-materia.html` |
| 1 | `preliminares` | `lecciones/capitulo-1-preliminares.html` |
| 2 | `relatividad-especial` | `lecciones/capitulo-2-relatividad-especial.html` |
| 3 | `dinamica-newtoniana` | `lecciones/capitulo-3-dinamica-newtoniana.html` |
| 4 | `electromagnetismo` | `lecciones/capitulo-4-electromagnetismo.html` |

El libro (`main.tex`, sincronizado desde Overleaf) está en otro repositorio:
`restrepo/Derivaci-n-de-las-transformaciones-de-Lorentz`.

## Preparar el entorno (una sola vez)

```bash
python3 -m pip install playwright pillow
python3 -m playwright install chromium
```

`playwright` solo hace falta para verificar. La construcción usa Python
estándar, y MathJax va incluido en la skill, así que no se necesita red.

## Flujo de trabajo

1. Edita `fuentes/<slug>/leccion-fuente.html`.
2. Regenera solo esa lección:
   ```bash
   python3 claude-kit/skills/actualizar-repositorio/scripts/regenerar.py . \
       --skill claude-kit/skills/leccion-a-deck --solo dinamica-newtoniana
   ```
3. Verifica:
   ```bash
   python3 claude-kit/skills/leccion-a-deck/scripts/verificar_html.py \
       lecciones/capitulo-3-dinamica-newtoniana.html /tmp/caps
   ```
   El resultado debe quedar así:
   - `errores_tex`, `falta_en_cromo` y `errores_pagina` vacíos.
   - `barra_desborda` en `false`, es decir, el botón ⛶ no se sale de la diapositiva.

   Las capturas van a `/tmp/caps`. No dejes PNG ni `__pycache__` dentro del repositorio.
4. Si cambió el número de diapositivas o el contenido de un capítulo,
   actualiza su descripción en `README.md`.
5. Haz commit y push directamente: `git add -A && git commit -m "…" && git push`.
   El flujo con zip de `actualizar-repositorio` solo se usa cuando no hay
   acceso de escritura, por ejemplo desde claude.ai.

Antes de editar, ejecuta `git pull`, porque el usuario también sube cambios desde claude.ai.

## Reglas de construcción (`build_html`)

- Solo se conservan el **último** bloque `<style>` de la fuente y el contenido
  de cada `<section class="diapositiva">`. Los popups van **dentro** de la sección.
- Los colores se definen solo con variables CSS: `--panel`, `--tinta`, `--tinta2`,
  `--res`, `--res-50`, `--caso1`, `--caso1-50`, `--caso2`, `--caso2-50`, `--proy`,
  `--linea`, `--mal` y `--rejilla`. Los hex sueltos se remapean al construir.
- Las claves `FIG` del módulo «PRÁCTICA CONCEPTUAL» deben ser únicas.
- Los títulos y las ecuaciones largas deben caber en la diapositiva. Si algo se
  desborda, acorta el texto o parte la ecuación.

## Convenciones de las lecciones

- Español de Colombia y Latinoamérica: computador, celular, carro, etc.
- Leyes de Newton: solo «**ley de la fuerza**» ($F = \Delta p/\Delta t$) y
  «**acción y reacción**». Nunca se dice «segunda ley» ni «tercera ley».
- La energía potencial se escribe $U$, nunca $E_{\text{pot}}$ ni $E_p$.
- Macros matemáticas: `\vect`, `\qty`, `\abs` y `\resalta`.
  - Usa coma decimal: `9{,}8`.
  - Dentro de `\qty` escribe `2{,}36\times 10^{6}\,\mathrm{s}`, no notación `e`.
- Patrones de la lección:
  - **Popups:** estructura `.gl-dcl-fondo#id > .gl-dcl-caja > .gl-dcl-x`. Se
    cierran con ×, Escape, clic fuera y `slidechange`. Los pasos clicables llevan
    `ug-pasoclic` y `<span class="mt-mas">(ⓘ clic: …)</span>`.
  - **Pregunta puente:** `<p class="puente">→ …</p>`.
  - **Actividades de instrucción entre pares:** `pc-slide ac-slide`, con cuatro
    opciones `.pc-q[data-ok] .pr-opc[data-o]`. El formulario de Google
    `1_f4tDlfpjM18APUR145CmdcKjKXl5g40Zws70QzCX0k` va en
    `<dialog id="gform-…" class="gform-dlg">` y el botón lleva `data-gform-open`.
  - **Actividades individuales** (selección múltiple sin interacción con otro
    estudiante): `pc-slide ac-slide ac-individual`, ceja «… · Actividad individual».
  - **Actividades con entrega por captura:** `pc-slide ac-slide ac-captura`,
    ceja «… · Actividad con entrega»; botón «📷 …» de `boton-formulario`
    (formulario de entregas `https://forms.gle/WJXuYvppqsqQ5NWG8`). Las tablas
    de menús llevan el botón «✓ Comprobar». No se pide el nombre del
    estudiante: el formulario ya lo identifica.
  - Los tres tipos de actividad se crean con
    `claude-kit/skills/leccion-a-deck/scripts/nueva_actividad.py FUENTE spec.json`
    (ver `references/actividades.md`).
  - **Prácticas numéricas:** `pc-slide pq-slide`, con
    `.pc-q.pq-q[data-ok-num][data-tol]`, `.pq-fila`, `.pc-in`, `.pc-comprobar`,
    una pista y el popup «Solución completa» (`.pq-solbtn[data-pop]`).
- **Variables de las ecuaciones:** cada símbolo de una ecuación se explica en la
  misma diapositiva o en una ventana emergente «¿Qué es cada símbolo?» (tabla
  símbolo · significado · unidad), salvo que sea evidente (\(B\), \(t\)…) o ya
  esté definido antes en la lección (\(\varepsilon_0\), \(\mu_0\)…).
- **Siglas y acrónimos** («fem», «SI», «LHC», «EPM»…): siempre con ventana
  emergente que explica su significado. El build las marca solas con el
  diccionario de `claude-kit/skills/leccion-a-deck/assets/siglas.js`; las
  propias de una lección se definen en la fuente con
  `<dl class="siglas-def" hidden><dt>SIGLA</dt><dd><b>Nombre</b>: …</dd></dl>`.
- **Notas del expositor** (`data-speaker-notes` de cada sección): respuesta,
  error que revela cada distractor y preguntas de predicción para hacer en voz
  alta. Se ven solo en la **vista de profesor**: el enlace con `?profesor` y la
  tecla N (`assets/notas.js` y `notas.css` de `leccion-a-deck`, incluidos por el
  build; `--sin-notas` los quita). «↗ Ventana aparte» las abre en otra ventana
  para la pantalla extendida.
- Línea de crédito: «Diseño de material de estudio · W. Alexander Flórez».

## Convenciones del LaTeX del libro

- Usa los mejores estándares de LaTeX.
  - Vectores con `\boldsymbol`; unidades con `siunitx` (`\SI`, `\num`).
  - El libro usa **punto** decimal (`es-nodecimaldot`).
- En las ecuaciones centradas, pon `\,` antes de la puntuación final, salvo
  que la ecuación termine en un signo de agrupación.
- Dentro de `\SI` no pongas palabras como unidades («años», «vueltas»).
  Escríbelas como texto: `$\num{5.0}$~vueltas por segundo`.
- Los fragmentos nuevos para `main.tex` se guardan en `claude-kit/latex/`
  como `.tex` y, si es posible, también como `.pdf` compilado.

## Metodologías activas

- Antes de añadir actividades a una lección, audítala:
  ```bash
  python3 -B claude-kit/skills/metodologias-activas/scripts/auditar_leccion.py fuentes/<slug>/leccion-fuente.html
  ```
  El informe lista las ideas previas sin actividad, los tramos sin actividad, los exploradores sin predicción, las ecuaciones con símbolos sin explicar y los problemas de las actividades. Es heurístico: confirma cada hallazgo en la diapositiva.
- Las pruebas de entrada y salida viven en `claude-kit/skills/metodologias-activas/assets/pruebas.json`. Los formularios se generan con `generar_formularios.py` y las respuestas se analizan con `analizar_pruebas.py`.
- Las respuestas de los estudiantes no se suben al repositorio.
- **Registro de metodologías:** solo se implementan las metodologías aprobadas en `capacitacion/registro.json` del repositorio `restrepo/aprendizaje-activo-con-ia`, cada una con su ficha en `capacitacion/fichas/`. Aprobadas e implementadas: E01 (rutina de unidades SI: actividades `ac-pasa-si` y `ac-u-si`), E02 (justificación en tres piezas: `"piezas": true` en `justificacion`, por defecto en las entregas nuevas), E03 (unidad en menú en las preguntas numéricas, «Antes de seguir»), E04 (tabla «¿Quién empuja a quién?»), E06 (predicción de escala), G01 (recuperación al inicio de cada sección), G02 (práctica intercalada), G03 (ejemplo resuelto → gemelo), G04, G05, G08 (reglas del tutor de IA, abajo) y G09 (capítulo 0 y `guia-de-estudio.html`). Rutinas en `claude-kit/skills/metodologias-activas/references/protocolos.md`. E05, G06 y G07 se implementan en `restrepo/calificador-examenes`.
- **Convenciones de las fichas aprobadas:** cada sección, salvo la primera y la de práctica, empieza con una actividad de recuperación «Recuerda sin mirar» (G01); los capítulos 1 a 4 cierran con una práctica intercalada (G02); cada sección con un procedimiento nuevo tiene un ejemplo resuelto seguido de un gemelo (G03); las preguntas numéricas piden la unidad aparte (E03).
- **Asistentes de IA en las lecciones (ficha G08):** si se agrega un asistente (por ejemplo, un botón «Pregúntale a Claude» en una práctica), sus instrucciones incluyen estas cuatro reglas: (1) antes de mostrar nada, pregunta qué intentó el estudiante y en qué paso se detuvo; (2) pistas en escalera, pregunta orientadora → principio que aplica → primer paso, nunca la solución completa en la primera respuesta, y si el estudiante pide «dame la respuesta», responde con la pista siguiente y le pide un intento; (3) al terminar, un problema gemelo escrito por el profesor (no inventado por el asistente) para resolver sin ayuda, y el asistente solo verifica; (4) al final, un resumen de los tipos de error para la hoja de corrección.

## Mantener el kit al día

Cuando cambie una convención, una skill o un fragmento LaTeX, actualiza este
archivo y lo que corresponda en `claude-kit/`. Así claude.ai y Claude Code
siguen usando las mismas reglas.
