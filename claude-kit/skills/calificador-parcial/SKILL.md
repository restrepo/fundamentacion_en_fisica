---
name: calificador-parcial
description: Genera y publica el artefacto Calificador de un examen (modo profesor que califica fotos con rúbrica y modo estudiante con guía para Claude) a partir del LaTeX o PDF del examen con soluciones, pegado en el mensaje, adjunto o en un repositorio.
---

# Calificador de parciales (profesor + estudiante)

Usa esta skill siempre que el usuario envíe un examen o parcial con solución y pida un calificador, una aplicación para calificar fotos de exámenes, retroalimentación para estudiantes o «el artefacto del profesor y del estudiante», aunque no nombre la skill. El examen puede venir como LaTeX pegado en el mensaje, como un archivo adjunto (`.tex`, `.zip` de Overleaf o `.pdf`) o en un repositorio. Úsala también cuando pregunten por ejemplos de cómo los estudiantes usan el calificador en Claude, Gemini o ChatGPT (sección 6), o pidan calificar una tanda de exámenes recibidos por el formulario del curso (sección 7).

Produce una página publicada como artefacto con dos modos:

- **Profesor** (enlace sin `#` o con `#profesor`): se suben las fotos de las páginas del examen resuelto: una ranura por cada página impresa y, con «+ Agregar página», todas las hojas adicionales o respaldos que hagan falta, una por una (hasta 16 en total). Si hay más fotos que imágenes por consulta permite la cuenta, la página une hojas consecutivas lado a lado en una sola imagen y le dice a Claude qué hoja va en cada lado. Si falta una página impresa, igual se puede calificar: lo que no aparece vale 0 y el comentario lo dice. Claude lee las respuestas y asigna puntos por apartado según la rúbrica, con lo que escribió el estudiante y una frase de justificación. El profesor corrige cualquier puntaje y la nota se recalcula. Cada calificación se agrega sola a un listado con el nombre y la identificación leídos de la página 1. El listado se copia como tabla para la hoja de notas.
- **Estudiante** (enlace con `#estudiante`): una guía de cinco pasos. El estudiante copia unas instrucciones que traen los enunciados, las soluciones, la rúbrica y los estándares de LaTeX del curso; las pega en un chat nuevo de claude.ai (o de ChatGPT o Gemini); adjunta sus fotos y conversa. Funciona con cuentas gratuitas. Si la cuenta que abre la página sí puede consultar a Claude desde artefactos, también aparece el análisis dentro de la página, con retroalimentación y un chat que renderiza las fórmulas con KaTeX.

Toda la lógica vive en una plantilla fija. Para cada examen solo cambia un JSON con los datos del examen. **No escribas la página a mano: genera el JSON y constrúyela con el script.**

## 0. Conseguir el kit

El kit (plantilla, scripts y un ejemplo) vive en el repositorio `restrepo/calificador-examenes`, en `.claude/skills/calificador-parcial/`. Ese repositorio también guarda, en `examenes/<examen>/`, el LaTeX o el JSON de cada examen; el examen nuevo puede llegar aparte (sección 1).

```
assets/plantilla.html           plantilla con marcadores __…__
scripts/construir.py            JSON del examen → página lista para publicar
scripts/verificar.py            prueba los dos modos con Playwright
scripts/calificaciones.py       notas por estudiante + fotos → página «Calificaciones» (sección 7)
assets/plantilla_calificaciones.html  plantilla de esa página
ejemplos/parcial-2-2025-2.json  ejemplo completo (Parcial 2, dinámica newtoniana)
```

Si trabajas dentro de un clon de ese repositorio, usa `KIT=.claude/skills/calificador-parcial` (haz `git pull` antes, para tener la plantilla más reciente). Si los archivos ya están junto a esta skill, úsalos. Si no, clona el repositorio:

```bash
git clone --depth 1 https://github.com/restrepo/calificador-examenes /tmp/ce
KIT=/tmp/ce/.claude/skills/calificador-parcial
```

Si el chat no tiene acceso a `calificador-examenes`, usa la copia sincronizada del repositorio público de las lecciones:

```bash
git clone --depth 1 https://github.com/restrepo/fundamentacion_en_fisica /tmp/ff
KIT=/tmp/ff/claude-kit/skills/calificador-parcial
```

Si no hay red hacia GitHub, lee con la herramienta Artifact (`action: "read"`) el calificador de referencia, `https://claude.ai/artifact/8KsdGx1KRHBtw24Gysxzm3`. Es la misma plantilla ya construida para el Parcial 2. Úsalo de base y cambia solo el bloque `<script type="application/json" id="examen">` y los textos que dependen del examen: título, etiqueta, número de páginas y total de puntos. Avísale al usuario que así se hizo.

## 1. Recibir y leer el examen

Primero guarda el examen como archivo en una carpeta de trabajo nueva, separada de los scripts. Puede llegar de cualquiera de estas formas:

- **LaTeX pegado en el mensaje:** guárdalo tal cual como `examen.tex`. Si es un fragmento sin `\documentclass`, complétalo solo para poder compilarlo, con la skill `completar-documento-latex` si está disponible o con un preámbulo mínimo (`article`, `babel` en español, `amsmath`, `siunitx`, `comment`, `tikz`).
- **Archivo `.tex` adjunto:** cópialo de los adjuntos de la conversación a la carpeta de trabajo.
- **Proyecto `.zip` (por ejemplo, exportado de Overleaf):** descomprímelo en su propia carpeta y usa como principal el `.tex` que tiene `\documentclass`. Las imágenes y los `\input` quedan junto a él.
- **Repositorio de GitHub o proyecto de Overleaf sincronizado:** clónalo en su propia carpeta y usa su archivo principal, normalmente `main.tex`.
- **PDF adjunto:** ver más abajo.

Si llegan varias piezas, por ejemplo el PDF del examen impreso y el LaTeX con soluciones, usa el LaTeX para el contenido y el PDF para las páginas y la distribución.

**Si llega LaTeX** (lo preferible):

- **Formato xsim (el del curso desde 2025-2):** cada problema es un `\begin{exercise}[ID=…, tags={…}, points=…]` con su `solution` debajo. Los problemas incluidos son los que tienen la etiqueta de `\xsimsetup{tags={…}}` del preámbulo; los de otra etiqueta (`banco`) no van. `points` da el puntaje del problema. `python3 -B .claude/skills/banco-examenes/scripts/banco.py listar examen.tex` muestra la tabla de problemas, cuáles se imprimen y sus puntos.
- **Formato antiguo:** son los ítems del `enumerate` principal que **no** están dentro de un entorno excluido. Revisa `\excludecomment{…}`, normalmente `comment`. Los ítems dentro de `\begin{comment}…\end{comment}` son el banco y no van.
- **Soluciones:** están en el entorno `solution`, aunque no se impriman (`\solucionesfalse` en xsim, `\excludecomment{solution}` en el formato antiguo). Léelas del fuente. Si el examen marca las soluciones de otra forma (otro entorno, un `\ifsolucion`, un archivo aparte), identifícala antes de seguir.
- **Identificadores:** cada problema trae `ID=…` (xsim) o `\label{item:xxx}` (antiguo). Úsalos para no confundir problemas.
- **Partes:** los subítems (`a)`, `b)`, `(I)`, `(II)`) son los apartados de la rúbrica. Dentro de un subítem puede haber partes comentadas que no se preguntaron. Excluye también su solución.
- **Páginas y distribución:** compila el examen tal como se imprime, sin soluciones, y cuenta las páginas con `pdfinfo`. Mira en qué página cae cada problema con `pdftotext -f N -l N`. Si falta `babel-spanish`, instala `texlive-lang-spanish`; si las fuentes salen en bits, instala `cm-super`.
- **Si no compila** (faltan imágenes, paquetes o archivos de `\input`): no te detengas. Estima la distribución con los `\newpage` o `\clearpage` del fuente y confírmala con el usuario, o pídele el PDF impreso.

**Si llega un PDF:** léelo con la skill de lectura de PDF. Si es escaneado (sin capa de texto), rasterízalo y lee las páginas como imágenes.

- Puede llegar un solo PDF con las soluciones o dos: el examen impreso y el solucionario. El del examen da el número de páginas y la distribución; el solucionario da las soluciones.
- Si solo hay un PDF con las soluciones intercaladas, pregunta cuántas páginas tiene el examen impreso y qué problemas van en cada una.
- Transcribe las fórmulas del PDF con cuidado y revisa que los valores numéricos de las soluciones sean coherentes con los enunciados.

**Si a un apartado le falta la solución:** resuélvelo tú, márcalo en el resumen final y pídele al usuario que lo verifique.

**Puntos por apartado:** usa los que diga el examen o el usuario. Si no hay, reparte unos 100 puntos en total, parecidos por problema. Dentro de cada problema, da más peso al planteamiento y al resultado principal que a las preguntas de cierre. Dile al usuario qué reparto usaste: puede cambiarlo después desde la página o pedirte otro.

## 2. Escribir el JSON del examen

Toma como molde `ejemplos/parcial-2-2025-2.json`:

```json
{
  "curso": "Fundamentación en Física",
  "codigo": "302133",
  "institucion": "Universidad de Antioquia",
  "examen": "Parcial 2",
  "tema": "dinámica newtoniana",
  "paginas": 4,
  "distribucion": ["problemas 1 y 2", "problema 3", "problema 4", "problemas 5 y 6"],
  "escala_max": 5,
  "problemas": [
    {"n": 1, "titulo": "Pluma y martillo en la Luna",
     "enunciado": "…texto completo de lo que se preguntó…",
     "solucion": "…solución de referencia, con los valores numéricos…",
     "partes": [{"id": "1-I", "txt": "(I) Elige c)", "max": 8},
                {"id": "1-II", "txt": "(II) Llegan al mismo tiempo, con justificación", "max": 8}]}
  ]
}
```

Reglas del JSON:

- **Curso y examen:** `curso`, `codigo`, `institucion`, `examen` y `tema` salen del encabezado del examen o de lo que diga el usuario. Si no aparecen, pregúntalos o usa los del ejemplo cuando sea el mismo curso.
- **Orden y numeración:** `n` es el número con que aparece el problema en el examen impreso. Los problemas van en ese orden.
- **Distribución:** `distribucion` tiene una entrada por página impresa, en orden.
- **Identificadores:** `id` es único y corto, con la forma `<n>-<parte>`: `3-a`, `6-II`.
- **Criterio del apartado:** `txt` dice qué se espera para dar el puntaje completo, incluido el valor numérico si lo hay.
- **Enunciado:** `enunciado` lleva todo lo que se preguntó. Si hay figura, describe en palabras los datos que trae: alturas, puntos, ángulos. El asistente no verá la figura.
- **Campos opcionales de las fichas aprobadas:**
  - `"tipo"` en un apartado: `"planteamiento"`, `"cálculo"`, `"justificación"` o `"cierre"` (ficha G09). El modo profesor lo usa como criterio y el modo estudiante muestra el puntaje por tipo de apartado.
  - `"acumulativo": true` en un problema de temas de capítulos anteriores (ficha G02): se marca en la rúbrica y en las instrucciones.
  - `"gemelo"` en un problema: el enunciado (texto, o `{"enunciado": …, "respuesta": …}` para que el asistente solo verifique), escrito por el profesor, de un problema gemelo para resolver sin ayuda al final de la corrección (ficha G08). Sin gemelo, el asistente no inventa uno.
  - `"fase2": {"problemas": [1, 3], "peso": 0.15}` en el examen (ficha G07): el modo profesor muestra la casilla de la nota de la fase en grupo y la nota final es la mayor entre la individual y $(1-\mathrm{peso})$ individual + peso grupal.
- **Texto plano:** escribe `enunciado` y `solucion` en texto plano con Unicode (√, ×10^24, Δp, ≈), no en LaTeX. Usa coma decimal (`9,8`) y las convenciones del curso: «ley de la fuerza», «acción y reacción», energía potencial `U`. Las instrucciones de la página ya piden al asistente responder en LaTeX con los estándares del curso.

## 3. Construir y verificar

```bash
python3 $KIT/scripts/construir.py examen.json calificador-<examen>.html
python3 $KIT/scripts/verificar.py calificador-<examen>.html /tmp/caps-calificador
```

- **Construir:** `construir.py` valida el JSON y descarga KaTeX 0.16.9 con `npm pack`. Si ya tienes la carpeta `dist/` de KaTeX, pásala con `--katex DIR`. El script incrusta el CSS y las fuentes de KaTeX como `data:` (la plataforma no permite hojas de estilo de CDN) y reemplaza todos los marcadores.
- **Verificar:** `verificar.py` necesita `playwright` y debe terminar con código 0. Eso significa: sin errores de JavaScript, KaTeX renderiza, todos los problemas y apartados aparecen en las instrucciones para el asistente y no hay desborde horizontal a 420 px. Mira una vez las capturas de los dos modos.

## 4. Publicar

Publica el HTML con la herramienta Artifact:

- `capabilities: {"sample": {"images": true}}`;
- `icon: "check"`;
- una `description` de una frase que nombre el examen.

El título sale del `<title>` («Calificador Parcial 3», por ejemplo). Si el usuario pide actualizar un calificador ya publicado, republica en la misma URL.

Al entregar, dile al usuario en pocas líneas:

- **Compartir:** que el enlace para los estudiantes es el mismo con `#estudiante` al final, y que debe compartir el artefacto desde el menú **Compartir**, porque tú no puedes cambiar los permisos.
- **Cuentas gratuitas:** que no pueden consultar a Claude desde la página. Por eso el modo estudiante usa la guía de copiar y pegar en el chat de claude.ai, ChatGPT o Gemini.
- **Uso de Claude:** que cada calificación en el modo profesor gasta uso de su propia cuenta, y que la nota de Claude es una propuesta que debe revisar.
- **Listado:** que el listado de notas solo vive en su navegador y debe copiarlo a la hoja de notas al terminar.
- **Rúbrica y soluciones:** el reparto de puntos que usaste, cualquier solución que hayas tenido que completar tú y cualquier dato que hayas supuesto (páginas, distribución, encabezado).

## 5. Cambios a la plantilla

Si el usuario pide cambiar el comportamiento del calificador (textos de la guía, criterios de calificación, columnas del listado), cambia `assets/plantilla.html` en el repositorio `restrepo/calificador-examenes`, no solo la página publicada.

- Mantén los marcadores `__EXAMEN_JSON__`, `__KATEX_CSS__`, `__ETIQUETA__`, `__EXAMEN__`, `__NPAL__`, `__LISTAPAG__`, `__TH_PROBLEMAS__`, `__ESCALA__` y `__TOTAL__`.
- Reconstruye el ejemplo con `construir.py` y verifícalo.
- Haz commit, y vuelve a empaquetar las skills con `python3 -B scripts/empaquetar_skills.py` (deja los `.skill` en `dist/`). Copia la skill a `claude-kit/skills/calificador-parcial/` del repositorio de las lecciones para mantener sincronizada la copia pública.
- Las convenciones de escritura matemática están en la constante `ESTANDAR_LATEX` de la plantilla: convenciones comunes del curso y una sección de delimitadores por asistente. Claude: `$...$` en línea y `$$...$$` solo en su propia línea, nunca dentro de oraciones, listas o tablas. Gemini: igual, con `$$` solo para ecuaciones complejas. ChatGPT: `<math>...</math>`. El chat dentro de la página renderiza `$...$`, `$$...$$` y `\[...\]`.
- Las instrucciones que copia el estudiante traen, solo para Gemini, reglas de evaluación rigurosa subordinadas a la rúbrica del examen.
- Las instrucciones que copia el estudiante piden al asistente, antes de evaluar cada problema, repetir la respuesta del estudiante reescrita en LaTeX de la forma más literal posible, porque al compartir la conversación las imágenes suelen perderse. En todas las evaluaciones las unidades solo se exigen en la respuesta final, no en los cálculos intermedios.
- Las instrucciones del estudiante no terminan con una oferta genérica («quedo disponible para sus preguntas»): el asistente invita a resolver juntos el examen, en orden, empezando por el primer error, con una pregunta concreta sobre él. Luego revisa cada corrección que proponga el estudiante sin resolverla por él, la da por buena si la solución queda completa y sin errores (unidades en el resultado final, datos en el SI, aritmética, signos), sin exigir una redacción exacta, y al final muestra el puntaje orientativo antes y después. El modelo es la autoevaluación de un estudiante del Parcial 3 (2025-2) en Claude, que corrigió los cuatro problemas en una sola conversación. El chat dentro de la página sigue la misma regla.
- **Metodologías aprobadas** en el registro de `restrepo/aprendizaje-activo-con-ia` (`capacitacion/registro.json`; solo se implementan las aprobadas) que ya están en la plantilla:
  - **E01 · Unidades SI:** el modo profesor nombra en el comentario el dato con prefijo que no se pasó al SI y su conversión; el estudiante pide que se revise.
  - **E02 · Justificación:** en los apartados que piden explicar, el comentario dice qué pieza falta (principio, condición o conclusión).
  - **G06 · Corrección de exámenes:** el modo profesor clasifica cada apartado sin puntaje completo en `"tipo"` (constante `TIPOS_ERROR`: concepto, planteamiento, unidades, aritmética, no terminó, no justificó, en blanco; `examen.json` puede reemplazarla con `"tipos_error"`), y el tipo aparece entre corchetes al final del comentario. Las instrucciones que copia el estudiante piden al final la **hoja de corrección** (apartado, puntos perdidos, tipo de error, «qué haré distinto» vacía), sin escribir la corrección por él, y revisar su corrección con un problema parecido. La versión impresa es `plantilla/hoja-correccion.tex`.
  - **E03 · Unidad de la respuesta final:** el comentario dice si falta la unidad o no corresponde a la magnitud.
  - **E04 · Interacciones:** se da crédito al planteamiento que identifica qué cuerpo hace la fuerza, sobre cuál y en qué dirección.
  - **E05 · Entrega completa:** al calificar, la página avisa qué páginas no tienen foto; lo que no aparece vale 0 y Claude lo dice en el comentario.
  - **E06 · Escala:** una respuesta completa usa la expresión simbólica y concluye el factor con una razón.
  - **G02, G03, G07, G08 y G09:** los campos opcionales del JSON (arriba). G03 además da la mayor parte del apartado al planteamiento correcto. G08 son las cuatro reglas del tutor, en el chat de la página y en las instrucciones que copia el estudiante: preguntar qué intentó, pistas en escalera (y ante «dame la respuesta», la pista siguiente), el gemelo del profesor solo para verificar y un resumen final de los tipos de error. `verificar.py` comprueba que estén.
  Antes de cambiar estas reglas o añadir otra metodología, revisa su estado en el registro.
- Las convenciones de lenguaje del curso están en `CLAUDE.md` de este repositorio y en `instructions.md` del repositorio de las lecciones (`restrepo/fundamentacion_en_fisica`).

## 6. Ejemplos de uso por estudiantes

Si preguntan cómo se ve el modo estudiante en cada asistente, comparte estas conversaciones reales. Un estudiante pegó las instrucciones del calificador del Parcial 2 (2025-2, dinámica newtoniana) y adjuntó las fotos de su examen:

- Claude: https://claude.ai/share/c8dca1b5-0535-426b-b8ad-3040762d40e1
- Gemini: https://share.gemini.google/Dw9IhLY834AC
- ChatGPT: https://chatgpt.com/share/6aed1be8-b290-83e8-a2e3-c76cd58fa384

Son ejemplos de uso, no una calibración: las tres se hicieron mientras se ajustaban las reglas de LaTeX y de evaluación, así que una versión posterior de las instrucciones puede dar resultados distintos.

## 7. Calificar una tanda de exámenes recibidos por formulario

Cuando el profesor pida calificar los exámenes que los estudiantes subieron con el formulario de Google del curso (https://bit.ly/fundamentacionenfisica20), el resultado es una página «Calificaciones» publicada como artefacto **privado**: un listado con la nota de cada uno y una pestaña por estudiante con lo que escribió, el puntaje de cada apartado con su justificación y las fotos de sus páginas.

**Todo lo de este paso tiene datos de estudiantes: trabaja en una carpeta fuera del repositorio** (el scratchpad) y nunca hagas commit de esas notas, fotos ni del HTML generado.

1. **Respuestas.** Lee la hoja de respuestas del formulario (Google Sheets o el CSV adjunto) y filtra por la fecha del examen. Cada fila trae nombre, identificación, correo, hora y los enlaces de Drive de las fotos.
2. **Fotos.** Descárgalas con el conector de Google Drive (`download_file_content`) y cópialas como `CARPETA/orig/eN-pK.jpg` (estudiante N, página K; `eN-p2b.jpg` para una foto repetida o de respaldo). Anota las que lleguen giradas para `--rotar`.
3. **Calificar.** Mira cada foto y califica cada apartado con la rúbrica de `examen.json` y los criterios del modo profesor: transcribe lo que escribió el estudiante, las unidades solo se exigen en la respuesta final y los criterios de aceptación del JSON (por ejemplo, 1591 o 1592 vueltas). Escribe `CARPETA/notas_eN.txt`:
   ```
   e1 Nombre Completo 1234567890 correo@udea.edu.co 26 nov 11:17
   nota_envio: (opcional) fotos faltantes, giradas, fuera de hora…
   1-a 12 lo que escribió | por qué ese puntaje [unidades]
   1-b 13 … | …
   obs: una o dos frases generales para el estudiante
   ```
   Una línea por cada `id` de la rúbrica; el script se detiene si falta uno o si un puntaje pasa del máximo.
   Si el apartado no tiene el puntaje completo, termina el comentario con el tipo de error entre corchetes (`[unidades]`, `[no justificó]`…; ficha G06). `resumen_apartados.py` de `restrepo/aprendizaje-activo-con-ia` cuenta los tipos para la evidencia del curso, sin nombres.
4. **Generar.**
   ```bash
   python3 -B $KIT/scripts/calificaciones.py examenes/<examen>/examen.json CARPETA \
       -o CARPETA/calificaciones-<examen>.html --rotar e2-p2=180,e3-p1=90 \
       --fecha "26 de noviembre de 2026" --calificador https://claude.ai/artifact/<id-del-calificador>
   ```
   Nota = puntos ÷ total × `escala_max`, redondeada a una décima. Las fotos van incrustadas (reducidas a 1400 px), así que la página es autónoma.
5. **Revisar y publicar.** Ábrela con Playwright (listado y una pestaña), publícala con Artifact (`icon: "check"`) **sin compartirla**, y envíale al profesor el enlace con el resumen: promedio, rango y los casos que necesitan su decisión (páginas que no llegaron, envíos fuera de hora, fotos ilegibles).
6. **Respaldo.** Si el profesor lo pide, sube las notas (`notas_eN.txt`) y el HTML a una carpeta de su Google Drive, nunca a un repositorio.

La nota es una propuesta: el profesor la revisa. Si corrige un puntaje, edita la línea en `notas_eN.txt`, regenera y republica en la misma URL.

