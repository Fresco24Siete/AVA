"""Panel del docente: quién está en el curso y cómo le va, servido por su propio contenedor.

Formgrader responde a «¿qué actividades tengo?» y a nada más. El docente no
tiene forma de ver quiénes son sus estudiantes, quién ha empezado, en qué punto
del ciclo está cada cuadernillo —generado, publicado, traído, entregado,
recogido, calificado— ni qué ejercicio cuesta, sin recorrer carpetas y bases.

Cuatro fuentes, cada una con lo suyo:

**El backend** (analítica y registro de estudiantes): quién entró y con qué
nombre —lo registra el Hub en cada ingreso LTI—, los intentos y errores de la
telemetría, y las notas subidas. Se pide con un token acotado a este curso.

**El servicio de intercambio** (nbexchange): qué está publicado, quién lo trajo
y quién lo entregó. Es el único que sabe quién ni siquiera ha abierto el
cuadernillo.

**El disco del docente**: `source/`, `release/`, `submitted/`, `autograded/` y el
libro de notas (en solo lectura: `Gradebook` escribe al abrirse y compite por
el lock con un Autograde en marcha).

Si una fuente no responde, su parte se marca como no disponible y el resto se
dibuja igual. Lo de disco es lo que el docente necesita para trabajar hoy y no
puede depender de que la analítica esté viva.

Habla el mismo idioma que el panel del alumno: «Esta semana», «a medias»,
«aún sin calificar». Si el profesor y el alumno miran cifras con nombres
distintos, la conversación en clase empieza por traducir.
"""
import html
import json
import logging
import os
import re
import sqlite3
import time
import urllib.parse
from datetime import datetime, timezone

from tornado import web
from tornado.httpclient import AsyncHTTPClient, HTTPRequest

try:
    from jupyter_server.base.handlers import JupyterHandler as _BaseHandler
except ImportError:                                   # notebook 6 clásico
    from notebook.base.handlers import IPythonHandler as _BaseHandler

log = logging.getLogger(__name__)

CURSO = os.environ.get("CURSO_ID", "curso_default")
RAIZ = os.environ.get("NBGRADER_BASE", "/srv/nbgrader") + f"/{CURSO}"

API = (os.environ.get("METRICS_API_BASE")
       or os.environ.get("STUDENT_METRICS_API_BASE")
       or "http://api_go:8080").rstrip("/")
# El token de docente, acotado a este curso, que el Hub acuña al arrancar el
# contenedor. METRICS_API_TOKEN queda como respaldo para un Hub anterior.
TOKEN_DOCENTE = (os.environ.get("METRICS_DOCENTE_TOKEN")
                 or os.environ.get("METRICS_API_TOKEN", ""))

AZUL, TINTA, GRIS, BORDE = "#1e40af", "#0f172a", "#526071", "#dde3ea"
VERDE, AMBAR, ROJO = "#15803d", "#b45309", "#dc2626"


# --- Lecturas de disco -------------------------------------------------------

def _carpetas(ruta):
    try:
        return sorted(d.name for d in os.scandir(ruta) if d.is_dir())
    except OSError:
        return []


def _entregas():
    """Qué hay en submitted/, leyendo solo nombres y fechas.

    No se abre ningún .ipynb: son ~350 KB cada uno y con 25 alumnos por 16
    semanas eso serían 140 MB de JSON por carga de página.
    """
    salida = []
    base = os.path.join(RAIZ, "submitted")
    for alumno in _carpetas(base):
        for tarea in _carpetas(os.path.join(base, alumno)):
            carpeta = os.path.join(base, alumno, tarea)
            cuando = tam = 0
            for f in os.scandir(carpeta):
                if f.name.endswith(".ipynb"):
                    try:
                        st = f.stat()
                        cuando = max(cuando, st.st_mtime)
                        tam += st.st_size
                    except OSError:
                        pass
            # La hora real de entrega la deja nbexchange en timestamp.txt; la
            # del archivo es la del Collect.
            entregada = _timestamp_txt(carpeta) or cuando
            salida.append({"alumno": alumno, "tarea": tarea,
                           "cuando": entregada, "recogida": cuando, "bytes": tam,
                           "calificada": _calificada(alumno, tarea, cuando)})
    salida.sort(key=lambda e: e["cuando"], reverse=True)
    return salida


def _timestamp_txt(carpeta):
    """La marca de entrega que nbexchange deja junto al notebook, en epoch."""
    try:
        with open(os.path.join(carpeta, "timestamp.txt"), encoding="utf-8") as f:
            return _epoch_exchange(f.read().strip())
    except OSError:
        return 0


def _calificada(alumno, tarea, recogida_en):
    """(bool calificada, bool reentregada_despues).

    Se compara la fecha del archivo recogido con la del calificado: si se
    volvió a recoger después de calificar, la nota ya no corresponde a lo
    último que mandó.
    """
    carpeta = os.path.join(RAIZ, "autograded", alumno, tarea)
    if not os.path.isdir(carpeta):
        return (False, False)
    calificada_en = 0
    try:
        for f in os.scandir(carpeta):
            if f.name.endswith(".ipynb"):
                calificada_en = max(calificada_en, f.stat().st_mtime)
    except OSError:
        pass
    return (True, bool(calificada_en and recogida_en > calificada_en + 2))


def _libro():
    """Lo que sabe el libro de notas, en solo lectura.

    Devuelve (tareas, notas) donde tareas es {nombre: puntos_maximos} y notas es
    {(alumno, tarea): (obtenidos, maximos)}. Si el libro no existe todavía
    —curso recién montado— devuelve vacíos, no revienta.
    """
    bd = os.path.join(RAIZ, "gradebook.db")
    if not os.path.isfile(bd):
        return {}, {}
    try:
        con = sqlite3.connect(f"file:{bd}?mode=ro", uri=True, timeout=2)
    except sqlite3.Error as err:
        log.warning("[panel-docente] no se pudo leer el libro de notas: %s", err)
        return {}, {}
    tareas, notas = {}, {}
    try:
        # nbgrader guarda las celdas con herencia de tabla unica: base_cell
        # tiene el notebook, y grade_cells —en plural— solo el puntaje, atada
        # por el mismo id.
        for nombre, maximos in con.execute("""
                SELECT a.name, COALESCE(SUM(gc.max_score), 0)
                  FROM assignment a
                  LEFT JOIN notebook n    ON n.assignment_id = a.id
                  LEFT JOIN base_cell b   ON b.notebook_id = n.id
                  LEFT JOIN grade_cells gc ON gc.id = b.id
                 GROUP BY a.name"""):
            tareas[nombre] = float(maximos or 0)
        # La nota de una celda es la manual si el docente la puso (más el
        # extra); si no, la automática. Sumar solo auto_score mostraba 80/80
        # donde formgrader y el backend decían 79/80.
        for alumno, tarea, obtenidos in con.execute("""
                SELECT s.id, a.name,
                       COALESCE(SUM(COALESCE(g.manual_score, g.auto_score, 0)
                                    + COALESCE(g.extra_credit, 0)), 0)
                  FROM grade g
                  JOIN submitted_notebook sn   ON sn.id = g.notebook_id
                  JOIN submitted_assignment sa ON sa.id = sn.assignment_id
                  JOIN student s               ON s.id = sa.student_id
                  JOIN assignment a            ON a.id = sa.assignment_id
                 GROUP BY s.id, a.name"""):
            notas[(alumno, tarea)] = (float(obtenidos or 0),
                                      tareas.get(tarea, 0.0))
    except sqlite3.Error as err:
        # Un libro de una versión distinta de nbgrader no debe dejar al docente
        # sin panel: se pierde la columna de notas, no la página.
        log.warning("[panel-docente] el libro de notas no se pudo leer entero: %s", err)
    finally:
        con.close()
    return tareas, notas


# --- El servicio de intercambio ----------------------------------------------

def _publicados():
    """Qué está liberado, con su ventana. Devuelve ({tarea: info}, pudo)."""
    try:
        from nbexchange_cliente import ava
        liberadas, _ = ava.liberados()
    except Exception as err:
        log.warning("[panel-docente] no se pudo consultar el intercambio: %s", err)
        return {}, False
    publicados = {}
    for tarea, info in liberadas.items():
        pub = ava.leer_publicacion(os.path.join(RAIZ, "release", tarea))
        publicados[tarea] = {
            "id": tarea,
            "timestamp": info["timestamp"],
            "abre": pub.get("abre"),
            "cierra": pub.get("cierra"),
            "activar": pub.get("activar", True),
        }
    return publicados, True


def _historial():
    """Quién trajo y quién entregó cada tarea. {} si el servicio no responde."""
    try:
        from nbexchange_cliente import ava
        return ava.historial(), True
    except Exception as err:
        log.warning("[panel-docente] no se pudo leer el historial del intercambio: %s", err)
        return {}, False


# --- El backend ----------------------------------------------------------------

async def _backend(ruta):
    """GET al backend con el token de docente. Devuelve (json, aviso)."""
    if not TOKEN_DOCENTE:
        return None, ("Esta parte no está configurada en el servidor: falta la "
                      "credencial con la que el panel consulta la analítica.")
    try:
        resp = await AsyncHTTPClient().fetch(HTTPRequest(
            f"{API}{ruta}",
            headers={"Authorization": f"Bearer {TOKEN_DOCENTE}"},
            request_timeout=4, connect_timeout=2))
        return json.loads(resp.body.decode("utf-8")), None
    except Exception as err:
        log.warning("[panel-docente] no se pudo consultar %s: %s", ruta, err)
        return None, ("No se pudo consultar la analítica del curso. Lo que sale "
                      "del disco y del intercambio está al día.")


async def _backend_post(ruta, cuerpo):
    """POST al backend con el token de docente. Devuelve (json, aviso)."""
    if not TOKEN_DOCENTE:
        return None, ("Esta parte no está configurada en el servidor: falta la "
                      "credencial con la que el panel habla con la analítica.")
    try:
        resp = await AsyncHTTPClient().fetch(HTTPRequest(
            f"{API}{ruta}", method="POST",
            body=json.dumps(cuerpo).encode("utf-8"),
            headers={"Authorization": f"Bearer {TOKEN_DOCENTE}",
                     "Content-Type": "application/json"},
            # Más holgado que los 4 s de la lectura: congelar un corte recorre a
            # todo el grupo, una consulta por persona. Con 16 alumnos sobra.
            request_timeout=30, connect_timeout=2))
        return json.loads(resp.body.decode("utf-8")), None
    except Exception as err:
        log.warning("[panel-docente] no se pudo enviar a %s: %s", ruta, err)
        return None, "No se pudo guardar. Inténtalo de nuevo en un momento."


# --- Tiempo ----------------------------------------------------------------------

def _epoch_exchange(ts):
    """'2026-08-22 21:10:00.123456 UTC' -> epoch. 0 si no se entiende."""
    try:
        base = str(ts).rsplit(" ", 1)[0]
        return datetime.strptime(base, "%Y-%m-%d %H:%M:%S.%f").replace(
            tzinfo=timezone.utc).timestamp()
    except (ValueError, AttributeError):
        return 0


def _epoch_iso(ts):
    """'2026-08-23T03:57:50.639499Z' -> epoch. 0 si no viene."""
    if not ts:
        return 0
    try:
        return datetime.fromisoformat(str(ts).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0


def _hace(marca):
    """Un solo formato de tiempo relativo para todo el panel."""
    if not marca:
        return "—"
    seg = max(0, int(time.time() - marca))
    if seg < 90:
        return "hace un momento"
    if seg < 3600:
        return f"hace {seg // 60} min"
    if seg < 86400:
        h = seg // 3600
        return f"hace {h} hora" + ("" if h == 1 else "s")
    d = seg // 86400
    if d < 14:
        return f"hace {d} día" + ("" if d == 1 else "s")
    return f"hace {d // 7} semanas"


def _fecha_corta(marca):
    """'23/08 16:10' en hora de Colombia."""
    if not marca:
        return "—"
    from datetime import timedelta
    return datetime.fromtimestamp(marca, timezone(timedelta(hours=-5))).strftime("%d/%m %H:%M")


# --- Cruce: el ciclo de cada cuadernillo -------------------------------------------

def _ciclo(datos, historial):
    """En qué punto está cada cuadernillo, juntando las cuatro fuentes."""
    publicados, consulto = _publicados()
    try:
        import entregar_cuadernillo
        activo = entregar_cuadernillo.activo_de(publicados) if consulto else ""
    except Exception:
        activo = ""
    tareas_libro, _ = _libro()

    recogidas = {}
    for e in _entregas():
        d = recogidas.setdefault(e["tarea"], {"total": 0, "calificadas": 0, "recogida": {}})
        d["total"] += 1
        d["recogida"][e["alumno"]] = e["cuando"]
        if e["calificada"][0]:
            d["calificadas"] += 1

    # Alumnos con telemetría por cuadernillo: los que están trabajando. Y
    # cuántas notas de ese cuadernillo ya están en el backend.
    trabajando = {c.get("cuadernillo_id"): c.get("alumnos_con_actividad", 0)
                  for c in (datos or {}).get("cuadernillos", [])}
    notas_subidas = {c.get("cuadernillo_id"): c.get("notas_subidas", 0)
                     for c in (datos or {}).get("cuadernillos", [])}

    nombres = sorted(set(_carpetas(os.path.join(RAIZ, "source")))
                     | set(publicados) | set(tareas_libro))
    filas = []
    for n in nombres:
        generada = os.path.isdir(os.path.join(RAIZ, "release", n))
        pub = n in publicados
        ent = recogidas.get(n, {"total": 0, "calificadas": 0, "recogida": {}})
        entrada = publicados.get(n, {})
        h = historial.get(n, {"traido": {}, "entregado": {}}) if historial else None
        traido = len(h["traido"]) if h else None
        entregado = len(h["entregado"]) if h else None
        # Entregas en el servicio más nuevas que lo recogido (o sin recoger).
        sin_recoger = None
        if h:
            sin_recoger = sum(
                1 for alumno, ts in h["entregado"].items()
                if _epoch_exchange(ts) > ent["recogida"].get(alumno, 0) + 1)
        filas.append({
            "tarea": n,
            "generada": generada,
            "publicada": pub,
            "activa": n == activo,
            "abre": entrada.get("abre"),
            "cierra": entrada.get("cierra"),
            "puntos": tareas_libro.get(n),
            "trabajando": trabajando.get(n, 0),
            "traido": traido,
            "entregado": entregado,
            "recogidas": ent["total"],
            "sin_recoger": sin_recoger,
            "calificadas": ent["calificadas"],
            "siguiente": _siguiente_paso(generada, pub, ent, sin_recoger,
                                         trabajando.get(n, 0), entregado,
                                         notas_subidas.get(n, 0) if datos else None),
        })
    return activo, filas


def _siguiente_paso(generada, publicada, ent, sin_recoger, trabajando, entregado,
                    notas_subidas=None):
    """Qué le toca hacer al docente con este cuadernillo. Uno solo, el primero.

    notas_subidas: cuántas notas de este cuadernillo tiene ya el backend, o
    None si el backend no respondió (entonces no se afirma nada sobre ellas).
    """
    if not generada:
        return "Generar"
    if not publicada:
        return "Publicar (Release en formgrader o publicar-cuadernillo)"
    if sin_recoger:
        return "Recoger con Collect en formgrader"
    if ent["total"] and ent["calificadas"] < ent["total"]:
        return "Calificar (Autograde en formgrader; sube la nota solo)"
    if ent["total"] and ent["calificadas"] == ent["total"]:
        if notas_subidas is None:
            return "Calificado; el backend no respondió para saber si la nota subió"
        if notas_subidas < ent["calificadas"]:
            return (f"Subir notas: {ent['calificadas'] - notas_subidas} sin subir "
                    "(botón «Subir notas» en formgrader)")
        return "Al día: calificado y con las notas en el panel del alumno"
    if trabajando:
        return f"{trabajando} trabajando, sin entregas"
    return "Esperando que empiecen"


# --- Iconografía SVG consistente (1.75px stroke, sin emojis) -----------------

_ICONS = {
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "book": '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/><path d="M8 7h6"/><path d="M8 11h8"/>',
    "activity": '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "check-circle": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "inbox": '<polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "external": '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    "chevron-down": '<path d="m6 9 6 6 6-6"/>',
    "chevron-right": '<path d="m9 18 6-6-6-6"/>',
    "arrow-left": '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "circle-dashed": '<path d="M10.1 2.182a10 10 0 0 1 3.8 0"/><path d="M13.9 21.818a10 10 0 0 1-3.8 0"/><path d="M17.609 3.721a10 10 0 0 1 2.69 2.7"/><path d="M2.182 13.9a10 10 0 0 1 0-3.8"/><path d="M20.279 17.609a10 10 0 0 1-2.7 2.69"/><path d="M21.818 10.1a10 10 0 0 1 0 3.8"/><path d="M3.721 6.391a10 10 0 0 1 2.7-2.69"/><path d="M6.391 20.279a10 10 0 0 1-2.69-2.7"/>',
    "terminal": '<polyline points="4 17 10 11 4 5"/><line x1="12" x2="20" y1="19" y2="19"/>',
    "camera": '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/>',
    "star-full": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" fill="currentColor"/>',
    "star-empty": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
}


def _ico(nombre, size=15, cls=""):
    trazo = _ICONS.get(nombre, "")
    clase = f' class="ico {cls}"' if cls else ' class="ico"'
    return (f'<svg{clase} width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="1.75" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{trazo}</svg>')


# --- Presentación ------------------------------------------------------------

def _titulo(codigo):
    partes = codigo.split("_")
    if len(partes) == 2 and partes[1].isdigit():
        return f"{partes[0].capitalize()} {int(partes[1])}"
    return codigo


def _nombre(codigo):
    """Título legible + el identificador real debajo."""
    bonito = _titulo(codigo)
    if bonito == codigo:
        return f'<b class="titulo-cod">{html.escape(codigo)}</b>'
    return (f'<b class="titulo-cod">{html.escape(bonito)}</b>'
            f'<div class="mono tenue chico">{html.escape(codigo)}</div>')


def _persona(sid, nombres, raiz, con_enlace=True):
    """Nombre del estudiante (o su id si no se conoce), enlazado a su ficha."""
    nombre = (nombres or {}).get(sid, "")
    texto = f'<span class="persona-nom">{html.escape(nombre)}</span>' if nombre else f'<span class="mono">{html.escape(sid)}</span>'
    if nombre:
        texto += f'<div class="mono tenue chico">{html.escape(sid)}</div>'
    if not con_enlace:
        return texto
    return f'<a class="persona" href="{html.escape(raiz, quote=True)}/panel-docente/estudiante/{urllib.parse.quote(sid, safe="")}">{texto}</a>'


def _tamano(b):
    return f"{b / 1024:.0f} KB" if b < 1024 * 1024 else f"{b / 1048576:.1f} MB"


def _n(v, vacio="—"):
    return str(v) if v else f'<span class="tenue">{vacio}</span>'


# --- Competencias: código, nivel y chips -------------------------------------
#
# Por dentro la competencia es I1…I7 (clave primaria, mapeo, corte). Por fuera
# el docente conoce el código del microcurrículo (mCP17, mCC87, mCC103), que el
# backend manda como `codigo`. Aquí el oficial es la etiqueta y el I-código
# queda como secundario, para que las dos cosas sigan siendo la misma.

# Un color por nivel, el mismo en todas las pestañas, en la ficha y en el JS
# del despliegue: N3 verde (lo saca con soltura), N2 ámbar (lo saca pero le
# cuesta), N1 rojo (no le sale), sin evidencia gris (todavía no se sabe).
NIVEL_CLASE = {3: "n3", 2: "n2", 1: "n1"}
NIVEL_COLOR = {3: "var(--success)", 2: "var(--warning)", 1: "var(--danger)",
               None: "#cbd5e1"}
NIVEL_TEXTO = {3: "N3 · lo resuelve con soltura", 2: "N2 · lo resuelve, pero le cuesta",
               1: "N1 · no le sale todavía", None: "sin evidencia suficiente"}


def _codigo(c):
    """El código oficial (mCP17…), o el interno si el backend aún no lo manda."""
    return c.get("codigo") or c.get("competencia_id", "")


def _etiqueta_comp(c, interno=True):
    """«mCP17» en grande y «I1» al lado en pequeño, salvo que coincidan."""
    oficial, cod = _codigo(c), c.get("competencia_id", "")
    texto = f'<b>{html.escape(oficial)}</b>'
    if interno and cod and cod != oficial:
        texto += f' <span class="mono tenue chico">{html.escape(cod)}</span>'
    return texto


def _competencias_en_alcance(datos):
    """Las competencias que el panel mide, en el orden del catálogo."""
    comps = list((datos or {}).get("competencias") or [])
    if comps:
        return comps
    # Sin la sección del curso, se deducen del resumen por estudiante.
    vistas = {}
    for fila in (datos or {}).get("competencias_por_estudiante") or []:
        vistas.setdefault(fila.get("competencia_id", ""), fila)
    return [vistas[k] for k in sorted(vistas)]


def _niveles_por_estudiante(datos):
    """{student_id: {competencia_id: fila}} a partir del resumen del curso."""
    salida = {}
    for fila in (datos or {}).get("competencias_por_estudiante") or []:
        salida.setdefault(fila.get("student_id", ""), {})[fila.get("competencia_id", "")] = fila
    return salida


def _chip_nivel(comp, fila):
    """Una chip por competencia: código oficial + N1/N2/N3 + resueltos/vistos.

    Es lo que Bryan pidió ver sin clics: «solo se quería saber el avance por
    estudiante». Si no hay nivel, un guion con el motivo en el tooltip, que no
    es lo mismo que N1 y no puede parecerlo.
    """
    oficial = _codigo(comp)
    interno = comp.get("competencia_id", "")
    if not fila:
        titulo = f"{interno} · sin intentos reales todavía"
        return (f'<span class="chip-comp chip-sin" title="{html.escape(titulo)}">'
                f'<span class="chip-cod">{html.escape(oficial)}</span>'
                f'<span class="chip-niv">—</span></span>')
    nivel = fila.get("nivel")
    vistos = fila.get("ejercicios_vistos", 0)
    resueltos = fila.get("ejercicios_resueltos", 0)
    motivo = fila.get("motivo_nivel") or NIVEL_TEXTO[None]
    titulo = f"{interno} · {NIVEL_TEXTO.get(nivel, NIVEL_TEXTO[None])} · {motivo}"
    clase = NIVEL_CLASE.get(nivel, "sin")
    niv = f"N{nivel}" if nivel else "—"
    cuenta = f'<span class="chip-rv">{resueltos}/{vistos}</span>' if vistos else ""
    return (f'<span class="chip-comp chip-{clase}" title="{html.escape(titulo)}">'
            f'<span class="chip-cod">{html.escape(oficial)}</span>'
            f'<span class="chip-niv">{niv}</span>{cuenta}</span>')


def _leyenda_niveles():
    return ('<div class="leyenda" aria-label="Leyenda de niveles de competencia">'
            '<span><i class="cuadro" style="background:var(--success)"></i><b>N3</b> lo resuelve con soltura</span>'
            '<span><i class="cuadro" style="background:var(--warning)"></i><b>N2</b> lo resuelve, pero le cuesta</span>'
            '<span><i class="cuadro" style="background:var(--danger)"></i><b>N1</b> no le sale todavía</span>'
            '<span><i class="cuadro" style="background:#cbd5e1"></i><b>Sin evidencia</b> (&lt; 3 ejercicios intentados)</span>'
            '</div>')


# --- Gráficos: SVG generado aquí, sin librerías --------------------------------
#
# El panel corre dentro de JupyterHub, sin CDN y con lo que haya en el
# contenedor. Un SVG inline con rectángulos y líneas es suficiente para lo
# que se quiere ver de un vistazo, y no depende de nada.

def _svg_texto(x, y, texto, **at):
    extra = "".join(f' {k.replace("_", "-")}="{html.escape(str(v))}"' for k, v in at.items())
    return f'<text x="{x:g}" y="{y:g}"{extra}>{html.escape(str(texto))}</text>'


def _grafico_niveles(datos, estudiantes):
    """Barra apilada por competencia: cuántos están en N3, N2, N1 o sin evidencia.

    El ancho completo es el grupo entero, para que el hueco gris se lea como lo
    que es: gente de la que todavía no se sabe. Quien no tiene fila en el
    resumen (no ha intentado nada real) cuenta como sin evidencia.
    """
    comps = _competencias_en_alcance(datos)
    por_est = _niveles_por_estudiante(datos)
    ids = [e.get("student_id") for e in estudiantes]
    if not comps or not ids:
        return ""
    total = len(ids)
    ancho, x0, x1, alto_fila, arriba = 700, 120, 566, 38, 8
    alto = arriba + alto_fila * len(comps) + 8
    partes = [f'<svg viewBox="0 0 {ancho} {alto}" class="grafico" role="img" '
              f'aria-label="Distribución de niveles por competencia">']
    for i, comp in enumerate(comps):
        cid = comp.get("competencia_id", "")
        cuenta = {3: 0, 2: 0, 1: 0, None: 0}
        for sid in ids:
            fila = por_est.get(sid, {}).get(cid)
            nivel = fila.get("nivel") if fila else None
            cuenta[nivel if nivel in (1, 2, 3) else None] += 1
        y = arriba + i * alto_fila
        partes.append(_svg_texto(0, y + 20, _codigo(comp), font_size=13, font_weight=700,
                                 fill="var(--text-main)"))
        partes.append(_svg_texto(0, y + 33, cid, font_size=10.5, fill="var(--text-muted)",
                                 font_family="var(--font-mono)"))
        partes.append(f'<rect x="{x0}" y="{y + 6}" width="{x1 - x0}" height="24" '
                      f'fill="var(--surface-2)" rx="5"/>')
        x = x0
        for nivel in (3, 2, 1, None):
            n = cuenta[nivel]
            if not n:
                continue
            w = (x1 - x0) * n / total
            titulo = f"{_codigo(comp)}: {n} de {total} · {NIVEL_TEXTO[nivel]}"
            partes.append(f'<rect x="{x:.1f}" y="{y + 6}" width="{w:.1f}" height="24" '
                          f'fill="{NIVEL_COLOR[nivel]}" rx="4"><title>{html.escape(titulo)}</title></rect>')
            if w >= 26:
                etiqueta = f"{n}" if nivel is None else f"N{nivel} · {n}"
                if w < 54:
                    etiqueta = str(n)
                partes.append(_svg_texto(x + w / 2, y + 22, etiqueta, font_size=11.5,
                                         font_weight=600, text_anchor="middle",
                                         fill="#ffffff" if nivel else "var(--text-secondary)"))
            x += w
        con_nivel = cuenta[3] + cuenta[2] + cuenta[1]
        partes.append(_svg_texto(x1 + 10, y + 22, f"{con_nivel}/{total} con nivel", font_size=11.5,
                                 font_weight=600, fill="var(--text-muted)", text_anchor="start"))
    partes.append("</svg>")
    return ('<div class="caja grafico-caja">'
            '<div class="grafico-head"><div class="grafico-titulo">Distribución de niveles en el grupo</div>'
            f'<span class="tenue chico">{total} estudiantes en total</span></div>'
            f'{_leyenda_niveles()}{"".join(partes)}'
            '<p class="grafico-pie">Cada barra representa al grupo completo. '
            'A la derecha se indica cuántos estudiantes cuentan con evidencia suficiente (3 o más ejercicios intentados).</p></div>')


def _grafico_dificultad(items):
    """Barras horizontales por ejercicio: cuántos lo resolvieron y cuántos se
    quedaron atascados, sobre cuántos lo intentaron de verdad.

    Resolvieron + atascados = lo intentaron (quien escribió algo y pasó, o no
    pasó y no volvió a pasar). Ejecutar la celda vacía no está aquí.
    """
    items = [e for e in items if e.get("alumnos_que_lo_intentaron", 0) > 0]
    if not items:
        return ""
    mayor = max(e.get("alumnos_que_lo_intentaron", 0) for e in items) or 1
    ancho, x0, x1, alto_fila, arriba = 700, 206, 540, 28, 6
    alto = arriba + alto_fila * len(items) + 6
    partes = [f'<svg viewBox="0 0 {ancho} {alto}" class="grafico" role="img" '
              f'aria-label="Resueltos y atascados por ejercicio">']
    for i, e in enumerate(items):
        intentaron = e.get("alumnos_que_lo_intentaron", 0)
        resolvieron = e.get("alumnos_que_lo_resolvieron", 0)
        atascados = e.get("alumnos_atascados", 0)
        y = arriba + i * alto_fila
        nombre = e.get("exercise_id", "")
        if e.get("orden"):
            nombre += f' (c.{e["orden"]})'
        partes.append(_svg_texto(x0 - 10, y + 18, nombre, font_size=12, text_anchor="end",
                                 fill="var(--text-main)", font_family="var(--font-mono)"))
        partes.append(f'<rect x="{x0}" y="{y + 6}" width="{x1 - x0}" height="16" rx="4" '
                      f'fill="var(--surface-2)"/>')
        largo = (x1 - x0) * intentaron / mayor
        w_ok = largo * resolvieron / intentaron if intentaron else 0
        w_mal = largo - w_ok
        if w_ok > 0:
            partes.append(f'<rect x="{x0}" y="{y + 6}" width="{w_ok:.1f}" height="16" rx="4" '
                          f'fill="var(--success)"><title>{html.escape(nombre)}: {resolvieron} lo resolvieron</title></rect>')
        if w_mal > 0:
            partes.append(f'<rect x="{x0 + w_ok:.1f}" y="{y + 6}" width="{w_mal:.1f}" height="16" rx="4" '
                          f'fill="var(--danger)"><title>{html.escape(nombre)}: {atascados} atascados</title></rect>')
        texto = f"{resolvieron} de {intentaron}"
        if atascados:
            texto += f" · {atascados} atascado{'' if atascados == 1 else 's'}"
        partes.append(_svg_texto(x0 + largo + 10, y + 18, texto, font_size="11.5",
                                 font_weight=600 if atascados else 500,
                                 fill="var(--danger-ink)" if atascados else "var(--text-muted)"))
    partes.append("</svg>")
    return ('<div class="grafico-en-grupo">'
            '<div class="leyenda">'
            '<span><i class="cuadro" style="background:var(--success)"></i>Lo resolvieron</span>'
            '<span><i class="cuadro" style="background:var(--danger)"></i>Atascados (escribieron respuesta y no pasa)</span>'
            '<span class="tenue">El ancho total muestra cuántos lo intentaron</span></div>'
            + "".join(partes) + "</div>")


def _grafico_actividad(datos):
    """Línea de intentos reales por día. Dice si el grupo trabaja repartido en
    la semana o todo la víspera de la entrega."""
    dias = [d for d in (datos or {}).get("actividad_por_dia") or [] if d.get("dia")]
    if len(dias) < 2:
        return ""
    from datetime import date, timedelta
    try:
        inicio = date.fromisoformat(dias[0]["dia"])
        fin = date.fromisoformat(dias[-1]["dia"])
    except ValueError:
        return ""
    por_dia = {d["dia"]: d for d in dias}
    serie = []
    d = inicio
    while d <= fin and len(serie) < 400:
        fila = por_dia.get(d.isoformat(), {})
        serie.append((d, fila.get("intentos_reales", 0), fila.get("alumnos", 0)))
        d += timedelta(days=1)
    ancho, alto = 700, 196
    izq, der, arriba, abajo = 42, 16, 14, 30
    mayor = max(v for _, v, _ in serie) or 1
    paso = 10 ** max(0, len(str(mayor)) - 1)
    techo = ((mayor + paso - 1) // paso) * paso or 1
    w = ancho - izq - der
    h = alto - arriba - abajo

    def px(i):
        return izq + (w * i / max(1, len(serie) - 1))

    def py(v):
        return arriba + h - h * v / techo

    partes = [f'<svg viewBox="0 0 {ancho} {alto}" class="grafico" role="img" '
              f'aria-label="Intentos reales por día">']
    for k in range(0, 5):
        v = techo * k / 4
        y = py(v)
        partes.append(f'<line x1="{izq}" y1="{y:.1f}" x2="{ancho - der}" y2="{y:.1f}" '
                      f'stroke="var(--border-light)" stroke-width="1"/>')
        partes.append(_svg_texto(izq - 8, y + 4, f"{v:g}", font_size=10.5, text_anchor="end",
                                 fill="var(--text-muted)"))
    puntos = [(px(i), py(v)) for i, (_, v, _) in enumerate(serie)]
    linea = " ".join(f"{x:.1f},{y:.1f}" for x, y in puntos)
    partes.append(f'<polygon points="{izq},{py(0):.1f} {linea} {puntos[-1][0]:.1f},{py(0):.1f}" '
                  f'fill="var(--primary)" opacity="0.10"/>')
    partes.append(f'<polyline points="{linea}" fill="none" stroke="var(--primary)" '
                  f'stroke-width="2.25" stroke-linejoin="round" stroke-linecap="round"/>')
    cada = max(1, (len(serie) + 7) // 8)
    for i, (dia, v, alumnos) in enumerate(serie):
        x, y = puntos[i]
        if v:
            partes.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="var(--surface)" '
                          f'stroke="var(--primary)" stroke-width="2">'
                          f'<title>{dia.strftime("%d/%m")}: {v} intentos reales de {alumnos} '
                          f'estudiante{"" if alumnos == 1 else "s"}</title></circle>')
        if i % cada == 0 or i == len(serie) - 1:
            partes.append(_svg_texto(x, alto - 10, dia.strftime("%d/%m"), font_size=10.5,
                                     text_anchor="middle", fill="var(--text-muted)"))
    partes.append("</svg>")
    total = sum(v for _, v, _ in serie)
    pico = max(serie, key=lambda t: t[1])
    return ('<div class="caja grafico-caja">'
            '<div class="grafico-head"><div class="grafico-titulo">Intentos reales por día</div>'
            f'<span class="tenue chico">{total} intentos · pico {pico[1]} ({pico[0].strftime("%d/%m")})</span></div>'
            + "".join(partes) +
            f'<p class="grafico-pie">Entre el {inicio.strftime("%d/%m")} y el {fin.strftime("%d/%m")}. '
            f'El día de mayor actividad fue el {pico[0].strftime("%d/%m")} ({pico[1]} intentos de {pico[2]} '
            f'estudiante{"" if pico[2] == 1 else "s"}). Pasa el cursor sobre un punto para ver el detalle.</p></div>')


def _iniciales(nombre, sid):
    texto = (nombre or sid or "").strip()
    partes = texto.split()
    if len(partes) >= 2:
        return (partes[0][0] + partes[1][0]).upper()
    elif partes and len(partes[0]) >= 2:
        return partes[0][:2].upper()
    return "??"


def _avatar_color(sid):
    paleta = [
        ("#e8effd", "#1e40af"),  # Cobalto
        ("#fce7f3", "#9d174d"),  # Frambuesa
        ("#e0e7ff", "#3730a3"),  # Índigo
        ("#dcfce7", "#166534"),  # Esmeralda
        ("#fef3c7", "#92400e"),  # Ámbar
        ("#f3e8ff", "#6b21a8"),  # Violeta
        ("#ccfbf1", "#115e59"),  # Petróleo
    ]
    idx = sum(ord(c) for c in (sid or "x")) % len(paleta)
    return paleta[idx]


def _seccion_estudiantes(datos, historial, notas, raiz):
    lista = [e for e in (datos or {}).get("estudiantes", []) if e.get("rol") != "instructor"]
    docentes = [e for e in (datos or {}).get("estudiantes", []) if e.get("rol") == "instructor"]
    if datos is None:
        return ('<div class="caja vacia">El listado de estudiantes proviene de la analítica, '
                'que en este momento no respondió.</div>')
    if not lista:
        return ('<div class="caja vacia">Todavía no ha ingresado ningún estudiante. '
                'Aparecerán aquí automáticamente en cuanto entren desde Moodle con su nombre.</div>')

    entregadas = {}
    for tarea, h in (historial or {}).items():
        for sid in h.get("entregado", {}):
            entregadas[sid] = entregadas.get(sid, 0) + 1

    comps_alcance = _competencias_en_alcance(datos)
    niveles = _niveles_por_estudiante(datos)
    hay_niveles = "competencias_por_estudiante" in (datos or {})
    n_atascados_est = sum(1 for e in lista if e.get("ejercicios_atascados", 0) > 0)
    n_sin_act = sum(1 for e in lista if not (_epoch_iso(e.get("ultimo_intento")) or _epoch_iso(e.get("ultimo_ingreso"))))
    n_al_dia = sum(1 for e in lista if e.get("ejercicios_atascados", 0) == 0 and (_epoch_iso(e.get("ultimo_intento")) or _epoch_iso(e.get("ultimo_ingreso"))))
    n_sin_nivel = sum(1 for e in lista if max((f.get("nivel") or 0 for f in niveles.get(e["student_id"], {}).values()), default=0) == 0)

    boton_sin_nivel = (
        f'<button type="button" class="f-pill" data-filtro="sin_nivel" aria-pressed="false" '
        f'onclick="setFiltroEstudiantes(\'sin_nivel\', this)">{_ico("circle-dashed", 13)} '
        f'<span>Sin nivel</span> <span class="f-count">{n_sin_nivel}</span></button>'
    ) if hay_niveles else ""

    filas = ""
    for e in lista:
        sid = e["student_id"]
        safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", sid)
        nombre = e.get("nombre") or sid
        email = e.get("email") or ""
        ultimo_intento = _epoch_iso(e.get("ultimo_intento"))
        ultimo_ingreso = _epoch_iso(e.get("ultimo_ingreso"))
        ultimo = max(ultimo_intento, ultimo_ingreso)

        if e.get("ultimo_cuadernillo"):
            donde = (f'<span class="badge-cuad">{html.escape(_titulo(e["ultimo_cuadernillo"]))}</span>'
                     f'<div class="tenue chico">{_hace(ultimo_intento)}</div>')
        elif ultimo_ingreso:
            donde = '<span class="tenue chico">Entró, sin intentos</span>'
        else:
            donde = '<span class="tenue chico">Sin ingresos</span>'

        atascados = e.get("ejercicios_atascados", 0)
        badge_atascados = (f'<span class="pill pill-danger">{_ico("alert", 12)} <b>{atascados}</b></span>'
                           if atascados else '<span class="tenue">—</span>')

        bg_col, text_col = _avatar_color(sid)
        inics = _iniciales(nombre, sid)
        avatar = (f'<div class="avatar" style="background:{bg_col};color:{text_col}" aria-hidden="true">'
                  f'{html.escape(inics)}</div>')

        notas_alumno = [f"{ob:g}/{mx:g}" for (a, t), (ob, mx) in sorted(notas.items()) if a == sid]
        chips_notas = (f'<div class="notas-linea"><span class="badge-nota">{html.escape(" · ".join(notas_alumno))}</span></div>'
                       if notas_alumno else '<div class="tenue chico">sin notas</div>')

        n_entregas = entregadas.get(sid, 0)
        entregas_badge = (f'<span class="badge-entregas">{n_entregas} entr.</span>'
                          if n_entregas else '<span class="tenue chico">0 entr.</span>')

        resueltos_val = e.get("ejercicios_resueltos", 0)

        if not hay_niveles:
            chips = '<span class="tenue chico" title="El backend no devolvió el resumen por estudiante">no disponible</span>'
        elif comps_alcance:
            chips = "".join(_chip_nivel(c, niveles.get(sid, {}).get(c.get("competencia_id", "")))
                            for c in comps_alcance)
        else:
            chips = '<span class="tenue chico">—</span>'
        mejor_nivel = max((f.get("nivel") or 0 for f in niveles.get(sid, {}).values()), default=0)

        filas += f"""
        <tr class="fila-estudiante" id="fila-{safe_id}"
            data-sid="{html.escape(sid)}"
            data-safeid="{safe_id}"
            data-nombre-real="{html.escape(nombre)}"
            data-nombre="{html.escape(nombre.lower())}"
            data-email="{html.escape(email.lower())}"
            data-atascados="{atascados}"
            data-resueltos="{resueltos_val}"
            data-entregas="{n_entregas}"
            data-ultimo="{int(ultimo)}"
            data-ingreso="{1 if ultimo else 0}"
            data-nivel="{mejor_nivel}"
            onclick="toggleDesdeFila(this, event)">
          <td>
            <div class="estudiante-meta">
              {avatar}
              <div class="estudiante-texto">
                <div class="estudiante-nombre">{html.escape(nombre)}</div>
                <div class="estudiante-sub">{html.escape(email or sid)}</div>
              </div>
            </div>
          </td>
          <td><div class="tiempo-rel">{_hace(ultimo)}</div></td>
          <td>{donde}</td>
          <td class="celda-chips">{chips}</td>
          <td class="num"><span class="badge-resueltos"><b>{resueltos_val}</b></span></td>
          <td class="num">{badge_atascados}</td>
          <td class="num">{entregas_badge}{chips_notas}</td>
          <td class="col-accion">
            <button type="button" class="btn-desplegar" id="btn-toggle-{safe_id}"
              aria-expanded="false" aria-controls="det-row-{safe_id}"
              onclick="toggleDesdeFila(this.closest('tr'), event)">
              <span>Detalle</span> {_ico("chevron-down", 14, "arrow")}
            </button>
          </td>
        </tr>
        <tr class="fila-detalle" id="det-row-{safe_id}" hidden>
          <td colspan="8" class="celda-detalle" id="det-box-{safe_id}"></td>
        </tr>"""

    pie = ""
    if docentes:
        pie = ('<div class="docentes-lista"><span class="docentes-label">Docentes del curso:</span> '
               + ", ".join(html.escape(d.get("nombre") or d["student_id"]) for d in docentes)
               + "</div>")

    barra_herramientas = f"""
    <div class="toolbar-estudiantes">
      <div class="toolbar-top">
        <div class="search-box">
          <span class="search-icon">{_ico("search", 15)}</span>
          <label for="filtro-busqueda-est" class="sr-only">Buscar estudiante</label>
          <input type="text" id="filtro-busqueda-est" placeholder="Buscar por nombre, correo o código…" oninput="filtrarEstudiantes()" autocomplete="off">
          <button type="button" id="btn-limpiar-busqueda" class="search-clear" aria-label="Limpiar búsqueda" onclick="limpiarBusquedaEstudiantes()" hidden>{_ico("x", 13)}</button>
        </div>
        <div class="toolbar-right">
          <label class="sort-control" for="orden-estudiantes">
            <span class="sort-label">Ordenar:</span>
            <select id="orden-estudiantes" onchange="ordenarEstudiantes(this.value)">
              <option value="default">Orden original</option>
              <option value="atascados">Más atascados primero</option>
              <option value="actividad">Actividad más reciente</option>
              <option value="resueltos">Más ejercicios resueltos</option>
              <option value="nombre">Nombre (A–Z)</option>
            </select>
          </label>
          <span class="contador-visibles" id="contador-visibles-est" aria-live="polite">{len(lista)} de {len(lista)}</span>
        </div>
      </div>
      <div class="filter-pills" id="filtro-pills-est" role="group" aria-label="Filtrar estudiantes por estado">
        <button type="button" class="f-pill active" data-filtro="todos" aria-pressed="true" onclick="setFiltroEstudiantes('todos', this)">
          <span>Todos</span> <span class="f-count">{len(lista)}</span>
        </button>
        <button type="button" class="f-pill f-pill-danger" data-filtro="atascados" aria-pressed="false" onclick="setFiltroEstudiantes('atascados', this)">
          {_ico("alert", 13)} <span>Con atascados</span> <span class="f-count">{n_atascados_est}</span>
        </button>
        <button type="button" class="f-pill" data-filtro="al_dia" aria-pressed="false" onclick="setFiltroEstudiantes('al_dia', this)">
          {_ico("check-circle", 13)} <span>Al día</span> <span class="f-count">{n_al_dia}</span>
        </button>
        <button type="button" class="f-pill" data-filtro="sin_actividad" aria-pressed="false" onclick="setFiltroEstudiantes('sin_actividad', this)">
          {_ico("clock", 13)} <span>Sin actividad</span> <span class="f-count">{n_sin_act}</span>
        </button>
        {boton_sin_nivel}
      </div>
    </div>
    """
    leyenda = _leyenda_niveles() if hay_niveles and comps_alcance else ""

    return f"""
    <div class="caja table-container">
      {barra_herramientas}
      {leyenda}
      <div class="table-responsive">
        <table class="tabla-minimalista" id="tabla-estudiantes">
          <thead>
            <tr>
              <th>Estudiante</th>
              <th>Última actividad</th>
              <th>Va por</th>
              <th title="Código oficial de la competencia · nivel de hoy · ejercicios resueltos/intentados">Nivel por competencia</th>
              <th class="num">Resueltos</th>
              <th class="num">Atascados</th>
              <th class="num">Entregas / Notas</th>
              <th class="col-accion">Acción</th>
            </tr>
          </thead>
          <tbody id="tbody-estudiantes">
            {filas}
          </tbody>
        </table>
      </div>
      <div id="no-coincidencias-est" class="vacia vacia-busqueda" hidden>
        <p style="margin:0 0 10px">Ningún estudiante coincide con el filtro actual.</p>
        <button type="button" class="btn-sec" onclick="resetFiltrosEstudiantes()">Restablecer filtros</button>
      </div>
    </div>
    {pie}
    """


def _activo_actual():
    """Cuál es el cuadernillo de esta semana. "" si el intercambio no responde."""
    try:
        import entregar_cuadernillo
        publicados, consulto = _publicados()
        return entregar_cuadernillo.activo_de(publicados) if consulto else ""
    except Exception:
        return ""


def _grupos_por_cuadernillo(items, clave, activo):
    """Agrupa por cuadernillo y ordena: el de esta semana primero, y detrás los
    demás del más reciente al más antiguo.

    Con 16 semanas publicadas, repetir el nombre del cuadernillo en cada fila
    convierte estas tablas en un muro: el docente busca «cómo va la semana en
    curso» y tiene que leerlas enteras. Agrupadas, cada cuadernillo es un
    desplegable y solo el activo se abre solo.
    """
    grupos = {}
    for it in items:
        grupos.setdefault(str(it.get(clave, "") or ""), []).append(it)
    def orden(codigo):
        return (0, "") if codigo == activo else (1, _clave_descendente(codigo))
    return [(c, grupos[c]) for c in sorted(grupos, key=orden)]


def _clave_descendente(codigo):
    """Para ordenar semana_10 antes que semana_02 (y no al revés)."""
    numeros = re.findall(r"\d+", codigo)
    return (-int(numeros[-1]) if numeros else 0, codigo)


def _desplegables(grupos, activo, cabecera, cuerpo_de, resumen_de, antes_de=None):
    """Un <details> por cuadernillo. `cuerpo_de` y `resumen_de` reciben la lista.

    `antes_de`, si se da, recibe la lista y devuelve HTML que va dentro del
    desplegable, encima de la tabla: es donde entra el gráfico del grupo.
    """
    if not grupos:
        return ""
    bloques = ""
    for codigo, items in grupos:
        abierto = " open" if (codigo == activo or len(grupos) == 1) else ""
        marca = '<span class="marca">Esta semana</span>' if codigo == activo else ""
        encima = antes_de(items) if antes_de else ""
        bloques += (
            f'<details class="grupo"{abierto}>'
            f'<summary>'
            f'<span class="grupo-chev">{_ico("chevron-right", 14)}</span>'
            f'<span class="gtit">{html.escape(_titulo(codigo))}</span>'
            f'<span class="mono tenue gcod">{html.escape(codigo)}</span>{marca}'
            f'<span class="gres">{resumen_de(items)}</span>'
            f'</summary>'
            f'{encima}'
            f'<div class="gtabla"><table class="tabla-minimalista">'
            f'<thead>{cabecera}</thead><tbody>{cuerpo_de(items)}</tbody></table></div>'
            f'</details>')
    return f'<div class="caja grupos">{bloques}</div>'


def _seccion_entregas(entregas, notas, nombres, raiz, activo=""):
    if not entregas:
        return ('<div class="caja vacia">Todavía no has recogido ninguna entrega. '
                'Las que los alumnos envíen aparecen en «Sin recoger» arriba; '
                'al pulsar Collect en formgrader llegarán aquí.</div>')

    def cuerpo(items):
        filas = ""
        for e in items:
            calificada, reentregada = e["calificada"]
            if reentregada:
                estado = '<span class="pill pill-danger">Recogida de nuevo tras calificar</span>'
            elif calificada:
                nota = notas.get((e["alumno"], e["tarea"]))
                estado = (f'<span class="pill pill-success">Calificado</span> '
                          f'<span class="badge-nota">{nota[0]:g} / {nota[1]:g}</span>'
                          if nota else '<span class="pill pill-success">Calificado</span>')
            else:
                estado = '<span class="pill pill-warning">Aún sin calificar</span>'
            filas += (
                f'<tr><td>{_persona(e["alumno"], nombres, raiz)}</td>'
                f'<td><div class="tiempo-rel">{_hace(e["cuando"])}</div>'
                f'<div class="tenue chico">{_fecha_corta(e["cuando"])}</div></td>'
                f'<td class="num">{_tamano(e["bytes"])}</td>'
                f'<td>{estado}</td></tr>')
        return filas

    def resumen(items):
        pendientes = sum(1 for e in items
                         if not e["calificada"][0] or e["calificada"][1])
        texto = f'{len(items)} entrega{"" if len(items) == 1 else "s"}'
        if pendientes:
            texto += f' · <b class="pend">{pendientes} por calificar</b>'
        return texto

    return _desplegables(
        _grupos_por_cuadernillo(entregas, "tarea", activo), activo,
        '<tr><th>Estudiante</th><th>Entregado</th>'
        '<th class="num">Tamaño</th><th>Estado</th></tr>',
        cuerpo, resumen)


def _seccion_ciclo(filas, hay_historial):
    if not filas:
        return ('<div class="caja vacia">No hay ningún cuadernillo todavía. '
                'Aparecen aquí en cuanto los siembre el contenedor o los crees '
                'en formgrader.</div>')
    cuerpo = ""
    for f in filas:
        marca = '<span class="marca">Esta semana</span>' if f["activa"] else ""
        ventana = "sin fecha de cierre"
        if f["cierra"]:
            ventana = f'cierra {html.escape(str(f["cierra"])[:16])}'
        elif f["abre"]:
            ventana = f'abre {html.escape(str(f["abre"])[:16])}'
        puntos = f'{f["puntos"]:g}' if f["puntos"] else '<span class="tenue">—</span>'
        sig_txt = f["siguiente"]
        sig_cls = "badge-siguiente"
        if sig_txt.startswith("Al día"):
            sig_cls += " sig-ok"
        elif sig_txt.startswith(("Recoger", "Calificar", "Subir")):
            sig_cls += " sig-accion"
        cuerpo += (
            f'<tr><td><div class="cuad-celda">{_nombre(f["tarea"])} {marca}</div></td>'
            f'<td>{_paso(f["generada"])}</td>'
            f'<td>{_paso(f["publicada"])}<div class="tenue chico">{ventana}</div></td>'
            f'<td class="num">{puntos}</td>'
            f'<td class="num">{_quiza(f["traido"])}</td>'
            f'<td class="num">{_n(f["trabajando"])}</td>'
            f'<td class="num">{_quiza(f["entregado"])}</td>'
            f'<td class="num">{_pendientes(f["sin_recoger"])}</td>'
            f'<td class="num">{_n(f["recogidas"])}</td>'
            f'<td class="num">{_n(f["calificadas"])}</td>'
            f'<td class="sig"><span class="{sig_cls}">{html.escape(sig_txt)}</span></td></tr>')
    nota = ("" if hay_historial else
            '<p class="sub2 chico" style="margin-top:8px">El servicio de intercambio no respondió: las '
            'columnas «Lo trajeron» y «Entregaron» no están disponibles.</p>')
    return (f'<div class="caja table-responsive"><table class="tabla-minimalista">'
            '<thead><tr><th>Cuadernillo</th><th>Generada</th><th>Publicada</th>'
            '<th class="num">Puntos</th>'
            '<th class="num" title="Alumnos que lo recibieron en su carpeta">Lo trajeron</th>'
            '<th class="num" title="Alumnos con intentos registrados">Trabajando</th>'
            '<th class="num" title="Alumnos que pulsaron Entregar">Entregaron</th>'
            '<th class="num" title="Entregas que Collect aún no trajo">Sin recoger</th>'
            '<th class="num">Recogidas</th><th class="num">Calificadas</th>'
            '<th>Siguiente paso</th></tr></thead><tbody>'
            f'{cuerpo}</tbody></table></div>{nota}')


def _quiza(n):
    if n is None:
        return '<span class="tenue" title="El servicio de intercambio no respondió">?</span>'
    return _n(n)


def _pendientes(n):
    if n is None:
        return '<span class="tenue" title="El servicio de intercambio no respondió">?</span>'
    return f'<span class="pill pill-danger"><b>{n}</b></span>' if n else '<span class="tenue">—</span>'


def _paso(hecho):
    return ('<span class="pill pill-success">Sí</span>' if hecho
            else '<span class="pill pill-neutral">No</span>')


# Cómo se leen las respuestas del alumno. El orden de FRENOS_TEXTO es el mismo
# que ve el estudiante, para que el docente reconozca lo que le preguntaron.
TIEMPOS_TEXTO = {1: "menos de 1 h", 2: "1 a 2 h", 3: "2 a 4 h", 4: "más de 4 h"}
FRENOS_TEXTO = {
    "enunciado": "No entendían qué se pedía",
    "concepto": "No les quedó claro el tema de la clase",
    "sintaxis": "Sabían qué hacer, no cómo escribirlo",
    "error": "No entendían el error del corrector",
    "tiempo": "No les alcanzó el tiempo",
    "nada": "Les fluyó",
}
FRENOS_ACCION = {
    "enunciado": "reescribir el enunciado",
    "concepto": "retomarlo en clase",
    "sintaxis": "más ejemplos de código",
    "error": "mensajes de error más claros",
    "tiempo": "acortar el cuadernillo",
    "nada": "—",
}


def _estrellas_svg(promedio):
    llenas = max(0, min(5, int(round(float(promedio)))))
    iconos = "".join(_ico("star-full", 13) for _ in range(llenas))
    iconos += "".join(_ico("star-empty", 13) for _ in range(5 - llenas))
    return (f'<span class="estrellas" aria-label="{float(promedio):.1f} de 5">{iconos}</span> '
            f'<b class="num-val">{float(promedio):.1f}</b>')


def _seccion_valoraciones(datos, activo=""):
    """Lo que los alumnos dijeron de cada cuadernillo."""
    valoraciones = (datos or {}).get("valoraciones", [])
    if not valoraciones:
        return ('<div class="caja vacia">Todavía nadie ha valorado un cuadernillo. '
                '<span class="tenue">Al alumno se le pide en su panel, justo '
                'después de entregar.</span></div>')

    frenos = {}
    for f in (datos or {}).get("frenos", []):
        frenos.setdefault(f["cuadernillo_id"], []).append(f)
    comentarios = {}
    for c in (datos or {}).get("comentarios", []):
        comentarios.setdefault(c["cuadernillo_id"], []).append(c)

    def cuerpo(items):
        v = items[0]
        n = v.get("respuestas", 0)
        aprendizaje = v.get("aprendizaje")
        tiempo = v.get("tiempo_medio")

        estrellas = _estrellas_svg(aprendizaje) if aprendizaje is not None else '<span class="tenue">—</span>'

        if tiempo is not None:
            cerca = min(TIEMPOS_TEXTO, key=lambda k: abs(k - float(tiempo)))
            reloj = (f'<b>{TIEMPOS_TEXTO[cerca]}</b> '
                     f'<span class="tenue">({v.get("con_tiempo", 0)} de {n} contestaron)</span>')
        else:
            reloj = '<span class="tenue">nadie contestó</span>'

        quienes = []
        if v.get("de_entregas"):
            quienes.append(f'{v["de_entregas"]} que entregaron')
        if v.get("de_abandonos"):
            quienes.append(f'<b class="mal">{v["de_abandonos"]} que no entregaron</b>')

        filas = (
            f'<tr><td>Cuánto sienten que aprendieron</td>'
            f'<td class="num">{estrellas}</td></tr>'
            f'<tr><td>Tiempo que le dedicaron</td><td class="num">{reloj}</td></tr>'
            f'<tr><td>Quién respondió</td>'
            f'<td class="num">{" · ".join(quienes) or "—"}</td></tr>')

        for f in frenos.get(v["cuadernillo_id"], []):
            etiqueta = FRENOS_TEXTO.get(f["freno"], f["freno"])
            accion = FRENOS_ACCION.get(f["freno"], "")
            marca = "" if f["freno"] == "nada" else ' class="mal"'
            filas += (
                f'<tr><td>{html.escape(etiqueta)}'
                f'<div class="tenue chico">{html.escape(accion)}</div></td>'
                f'<td class="num"><b{marca}>{f["personas"]}</b> '
                f'<span class="tenue">de {n}</span></td></tr>')

        for c in comentarios.get(v["cuadernillo_id"], []):
            quien = ("" if c.get("entregado") is not False
                     else ' <span class="tenue">· no entregó</span>')
            filas += (
                f'<tr class="fila-comentario"><td colspan="2"><div class="tenue chico">Comentario{quien}'
                f'</div><div class="comentario-txt">{html.escape(c["comentario"])}</div></td></tr>')
        return filas

    def resumen(items):
        v = items[0]
        n = v.get("respuestas", 0)
        texto = f'{n} respuesta{"" if n == 1 else "s"}'
        if v.get("aprendizaje") is not None:
            texto += f' · aprendizaje {float(v["aprendizaje"]):.1f}/5'
        return texto

    return _desplegables(
        _grupos_por_cuadernillo(valoraciones, "cuadernillo_id", activo), activo,
        '<tr><th>Qué dijeron</th><th class="num">Cuántos</th></tr>',
        cuerpo, resumen)


def _seccion_dificultad(datos, activo=""):
    ejercicios = (datos or {}).get("ejercicios", [])
    if not ejercicios:
        return ('<div class="caja vacia">Todavía no hay intentos reales en '
                'ningún ejercicio. <span class="tenue">Ejecutar la celda vacía '
                'no cuenta: eso lo hace todo el mundo al recorrer el cuadernillo.'
                '</span></div>')

    def cuerpo(items):
        filas = ""
        for e in items:
            intentaron = e.get("alumnos_que_lo_intentaron", 0)
            resolvieron = e.get("alumnos_que_lo_resolvieron", 0)
            primera = e.get("alumnos_que_pasaron_al_primer_intento", 0)
            mediana = e.get("mediana_intentos_hasta_pasar")
            atascados = e.get("alumnos_atascados", 0)
            pct_primera = (f'{100 * primera // resolvieron}%' if resolvieron
                           else '<span class="tenue">—</span>')
            if mediana is None:
                cuesta = '<span class="tenue">—</span>'
            elif mediana <= 1:
                cuesta = '1'
            else:
                cuesta = f'<b>{mediana:g}</b>'
            orden = (f'<span class="tenue chico">celda {e["orden"]}</span>'
                     if e.get("orden") else "")
            atasc_html = f'<span class="pill pill-danger"><b>{atascados}</b></span>' if atascados else _n(0)
            filas += (
                f'<tr><td class="mono">{html.escape(e["exercise_id"])} {orden}</td>'
                f'<td class="num">{_n(e.get("puntos_maximos"))}</td>'
                f'<td class="num">{intentaron}</td>'
                f'<td class="num">{_n(resolvieron)}</td>'
                f'<td class="num">{pct_primera}</td>'
                f'<td class="num">{cuesta}</td>'
                f'<td class="num">{atasc_html}</td>'
                f'<td class="num">{_n(e.get("alumnos_a_medias", 0))}</td></tr>')
        return filas

    def resumen(items):
        atascados = sum(e.get("alumnos_atascados", 0) for e in items)
        texto = f'{len(items)} ejercicio{"" if len(items) == 1 else "s"}'
        if atascados:
            texto += f' · <b class="mal">{atascados} atascado{"" if atascados == 1 else "s"}</b>'
        return texto

    return _desplegables(
        _grupos_por_cuadernillo(ejercicios, "cuadernillo_id", activo), activo,
        '<tr><th>Ejercicio</th><th class="num">Puntos</th>'
        '<th class="num">Lo intentaron</th><th class="num">Lo resolvieron</th>'
        '<th class="num" title="De los que lo resolvieron, cuántos a la primera">A la primera</th>'
        '<th class="num" title="Mediana de intentos reales hasta pasar la prueba">Intentos hasta pasar</th>'
        '<th class="num">Atascados</th><th class="num">A medias</th></tr>',
        cuerpo, resumen, antes_de=_grafico_dificultad)


def _seccion_malentendidos(datos, activo=""):
    lista = [m for m in (datos or {}).get("malentendidos", [])
             if m.get("alumnos", 0) >= 1]
    if not lista:
        return ('<div class="caja vacia">Todavía no hay ningún error que se '
                'repita entre varias personas.</div>')

    def cuerpo(items):
        filas = ""
        for m in items[:8]:
            filas += (
                f'<tr><td class="num"><span class="pill pill-danger"><b>{m["alumnos"]}</b></span></td>'
                f'<td class="mono">{html.escape(m["exercise_id"])}</td>'
                f'<td><b class="error-inline">{html.escape(m["error_type"])}</b>'
                f'<div class="tenue mensaje">{html.escape(m["mensaje"])}</div></td></tr>')
        return filas

    def resumen(items):
        n = min(len(items), 8)
        return f'{n} error{"" if n == 1 else "es"} que se repite{"" if n == 1 else "n"}'

    return _desplegables(
        _grupos_por_cuadernillo(lista, "cuadernillo_id", activo), activo,
        '<tr><th class="num">Personas</th><th>Ejercicio</th>'
        '<th>Qué les sale</th></tr>',
        cuerpo, resumen)


def _guia_competencias(comps):
    if not comps:
        return ""
    filas = ""
    for c in sorted(comps, key=lambda x: x.get("competencia_id", "")):
        n = c.get("ejercicios_disenados", 0)
        cuantos = (f'{n} ejercicio{"" if n == 1 else "s"}' if n
                   else '<span class="tenue">sin ejercicios todavía</span>')
        filas += (f'<tr><td class="mono">{_etiqueta_comp(c)}</td>'
                  f'<td>{html.escape(c.get("descripcion", ""))}</td>'
                  f'<td class="num">{cuantos}</td></tr>')
    codigos = ", ".join(html.escape(_codigo(c)) for c in sorted(comps, key=lambda x: x.get("competencia_id", "")))
    return (f'<details class="caja guia"><summary>'
            f'<span class="grupo-chev">{_ico("chevron-right", 14)}</span>'
            f'<span>Qué mide cada competencia ({codigos})</span></summary>'
            f'<div class="table-responsive"><table class="tabla-minimalista">'
            f'<thead><tr><th>Competencia</th><th>Descripción del microcurrículo</th><th class="num">Cobertura</th></tr></thead>'
            f'<tbody>{filas}</tbody></table></div></details>')


def _seccion_competencias(datos, estudiantes=None):
    comps = (datos or {}).get("competencias", [])
    if not comps:
        return '<div class="caja vacia">Sin datos de competencias.</div>'
    grafico = _grafico_niveles(datos, estudiantes or [])
    con_datos, sin_datos, sin_ejercicios = [], [], []
    for c in comps:
        if not c.get("ejercicios_disenados"):
            sin_ejercicios.append(c)
        elif not c.get("alumnos_con_actividad"):
            sin_datos.append(c)
        else:
            con_datos.append(c)
    tarjetas = ""
    for c in con_datos:
        disenados = c.get("ejercicios_disenados", 0)
        alumnos = c.get("alumnos_con_actividad", 0)
        resolvieron = c.get("alumnos_que_resolvieron_alguno", 0)
        pct = int(100 * resolvieron / alumnos)
        color = VERDE if pct >= 70 else (AMBAR if pct >= 40 else ROJO)
        tarjetas += (
            f'<div class="comp"><div class="comp-top">'
            f'<div class="comp-id">{_etiqueta_comp(c)}</div>'
            f'<span class="pill pill-neutral">{disenados} ej.</span></div>'
            f'<div class="comp-e"><b>{resolvieron}</b> de {alumnos} '
            f'{"estudiante" if alumnos == 1 else "estudiantes"} resolvió alguno '
            f'<span class="comp-pct">({pct}%)</span></div>'
            f'<div class="barra"><div class="relleno" style="width:{pct}%;background:{color}"></div></div>'
            f'<div class="comp-d">{html.escape(c["descripcion"])}</div></div>')
    resto = ""
    if sin_datos:
        resto += ('<p class="sub2">Con ejercicios pero sin actividad todavía: '
                  + ", ".join(f'<b title="{html.escape(c["descripcion"])}">{html.escape(_codigo(c))}</b>'
                              f' ({c["ejercicios_disenados"]})' for c in sin_datos)
                  + '. <span class="tenue">Pasa el cursor para leer la descripción.</span></p>')
    if sin_ejercicios:
        resto += ('<p class="sub2">Sin ejercicios etiquetados todavía: '
                  + ", ".join(f'<b title="{html.escape(c["descripcion"])}">{html.escape(_codigo(c))}</b>'
                              for c in sin_ejercicios)
                  + '. <span class="tenue">Hasta que se etiqueten ejercicios con ella, nadie puede tener nivel ahí.</span></p>')
    if not tarjetas:
        return f'{grafico}<div class="caja vacia">Nadie ha trabajado aún ningún ejercicio etiquetado.</div>{resto}'
    return (f'{grafico}<h3 class="h3">Participación y resolución por competencia</h3>'
            f'<p class="sub2">Proporción del grupo con actividad que ya resolvió al menos un ejercicio de cada competencia. El nivel diagnóstico (N1–N3) se muestra arriba y en la fila de cada estudiante.</p>'
            f'<div class="comps">{tarjetas}</div>{resto}')


def _seccion_riesgo(datos, nombres, raiz):
    lista = (datos or {}).get("en_riesgo", [])
    if not lista:
        return ('<div class="caja vacia">Nadie aparece atascado en este momento. '
                '<span class="tenue">Aquí salen quienes escribieron respuestas '
                'que no pasan; quien aún no ha entrado no aparece, porque todavía '
                'no hay intentos que medir.</span></div>')
    filas = ""
    for a in lista[:8]:
        horas = a.get("horas_desde_ultima_actividad") or 0
        filas += (f'<tr><td>{_persona(a["student_id"], nombres, raiz)}</td>'
                  f'<td class="num">{a["ejercicios_resueltos"]}</td>'
                  f'<td class="num"><span class="pill pill-danger"><b>{a["ejercicios_atascados"]}</b></span></td>'
                  f'<td class="num">{_n(a.get("ejercicios_a_medias"))}</td>'
                  f'<td class="tenue">{_hace(time.time() - horas * 3600)}</td></tr>')
    return ('<div class="caja table-responsive"><table class="tabla-minimalista">'
            '<thead><tr><th>Estudiante</th><th class="num">Resueltos</th>'
            '<th class="num">Atascados</th><th class="num">A medias</th>'
            '<th>Última vez</th></tr></thead><tbody>'
            f'{filas}</tbody></table></div>')


def _seccion_salud(datos):
    s = (datos or {}).get("salud") or {}
    if not s:
        return ""
    sin = s.get("ejercicios_sin_competencia", 0)
    aviso = ""
    if sin:
        aviso = (f'<span class="pill pill-warning">{_ico("alert", 12)} {sin} ejercicio(s) sin competencia asignada</span>')
    return (f'<div class="salud-strip">'
            f'<span><b>{s.get("intentos_registrados", 0)}</b> intentos registrados</span>'
            f'<span class="sep" aria-hidden="true">·</span>'
            f'<span><b>{s.get("alumnos_con_telemetria", 0)}</b> estudiante(s) con telemetría</span>'
            f'<span class="sep" aria-hidden="true">·</span>'
            f'<span><b>{s.get("relaciones_competencia", 0)}</b> ejercicios etiquetados</span>'
            f'{aviso}</div>')


ESTILO = """
  :root {
    --font-sans: "IBM Plex Sans", "Source Sans 3", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    --font-mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    --bg-app: #f6f8fa;
    --surface: #ffffff;
    --surface-2: #f1f5f9;
    --surface-subtle: #f8fafc;
    --border: #dde3ea;
    --border-strong: #c5ced9;
    --border-light: #eef2f6;
    --text-main: #0f172a;
    --text-secondary: #334155;
    --text-muted: #526071;
    --text-subtle: #64748b;
    --primary: #1e40af;
    --primary-hover: #1d4ed8;
    --primary-light: #eff4ff;
    --primary-border: #c7d7fe;
    --success: #15803d;
    --success-ink: #15693a;
    --success-bg: #ecfdf3;
    --success-border: #b7ebc9;
    --warning: #b45309;
    --warning-ink: #92400e;
    --warning-bg: #fffbeb;
    --warning-border: #fde68a;
    --danger: #dc2626;
    --danger-ink: #b91c1c;
    --danger-bg: #fef2f2;
    --danger-border: #fecaca;
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 12px;
    --shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
    --shadow-sm: 0 2px 8px rgba(15, 23, 42, 0.05);
    --ease: cubic-bezier(0.22, 1, 0.36, 1);
  }
  *, *::before, *::after { box-sizing: border-box; }
  ::selection { background: #dbeafe; color: #0f172a; }
  html { -webkit-text-size-adjust: 100%; }
  body {
    margin: 0;
    padding: 24px 20px 76px;
    background: var(--bg-app);
    color: var(--text-main);
    font: 14.5px/1.55 var(--font-sans);
    -webkit-font-smoothing: antialiased;
    caret-color: var(--primary);
  }
  .sr-only {
    position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
    overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0;
  }
  .ico { display: inline-block; flex-shrink: 0; vertical-align: -0.15em; }
  .marco { max-width: 1240px; margin: 0 auto; }

  /* Foco visible accesible en todos los controles */
  a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, summary:focus-visible {
    outline: 2px solid var(--primary);
    outline-offset: 2px;
  }

  /* Cabecera operativa */
  .top-header {
    display: flex; justify-content: space-between; align-items: flex-end;
    gap: 16px; flex-wrap: wrap; margin-bottom: 18px;
  }
  h1 {
    font-size: 1.625rem; font-weight: 750; margin: 0 0 4px;
    color: var(--text-main); letter-spacing: -0.025em; line-height: 1.2;
    text-wrap: balance;
  }
  .curso-tag {
    font-weight: 600; color: var(--primary);
    font-family: var(--font-mono); font-size: 1.25rem; letter-spacing: -0.01em;
  }
  .sub { color: var(--text-muted); font-size: 13.5px; margin: 0; display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: center; }
  .sub-dot { color: var(--border-strong); }
  .btn-top-action {
    background: var(--surface); border: 1px solid var(--border-strong); color: var(--text-main);
    padding: 8px 14px; border-radius: var(--radius-sm); font-size: 13.5px; font-weight: 600;
    text-decoration: none; display: inline-flex; align-items: center; gap: 7px;
    box-shadow: var(--shadow-xs); cursor: pointer;
    transition: border-color 160ms var(--ease), color 160ms var(--ease), background-color 160ms var(--ease);
  }
  .btn-top-action:hover { border-color: var(--primary); color: var(--primary); background: var(--primary-light); text-decoration: none; }

  /* Banda de aviso analítica */
  .banda {
    display: flex; align-items: flex-start; gap: 10px;
    background: var(--warning-bg); border: 1px solid var(--warning-border); color: var(--warning-ink);
    padding: 12px 16px; border-radius: var(--radius-md); margin-bottom: 18px; font-size: 13.5px;
  }
  .banda .ico { margin-top: 2px; color: var(--warning); }

  /* Franja ejecutiva de indicadores (una sola superficie segmentada, sin tarjetas sueltas) */
  .resumen-strip {
    display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-lg); margin-bottom: 24px;
    box-shadow: var(--shadow-xs); overflow: hidden;
  }
  .metrica {
    padding: 16px 18px; display: flex; flex-direction: column; gap: 4px;
    border-right: 1px solid var(--border-light); position: relative;
    text-align: left; background: transparent; border-top: 0; border-bottom: 0; border-left: 0;
    font: inherit; color: inherit;
  }
  .metrica:last-child { border-right: none; }
  button.metrica {
    cursor: pointer;
    transition: background-color 150ms var(--ease);
  }
  button.metrica:hover { background: var(--surface-subtle); }
  .metrica-alerta { background: #fff9f9; }
  button.metrica-alerta:hover { background: var(--danger-bg); }
  .metrica-pendiente { background: #fffdf5; }
  button.metrica-pendiente:hover { background: var(--warning-bg); }
  .metrica-head {
    display: flex; justify-content: space-between; align-items: center; gap: 8px;
    color: var(--text-muted); font-size: 12px; font-weight: 600;
  }
  .metrica-ico { color: var(--text-subtle); }
  .metrica-alerta .metrica-ico { color: var(--danger); }
  .metrica-pendiente .metrica-ico { color: var(--warning); }
  .metrica-ok .metrica-ico { color: var(--success); }
  .metrica-val {
    font-size: 1.5rem; font-weight: 750; color: var(--text-main);
    line-height: 1.2; letter-spacing: -0.02em; font-variant-numeric: tabular-nums;
    margin-top: 2px;
  }
  .metrica-alerta .metrica-val { color: var(--danger-ink); }
  .metrica-unidad { font-size: 13px; font-weight: 500; color: var(--text-muted); }
  .metrica-sub { font-size: 12.5px; color: var(--text-muted); margin-top: 2px; line-height: 1.35; }
  .metrica-accion {
    font-size: 11.5px; font-weight: 600; color: var(--primary); margin-top: 4px;
    display: inline-flex; align-items: center; gap: 3px;
  }

  /* Pestañas principales */
  .tabs-nav {
    display: flex; gap: 4px; border-bottom: 1px solid var(--border);
    margin-bottom: 24px; overflow-x: auto; scrollbar-width: thin;
  }
  .tab-btn {
    background: none; border: none; padding: 10px 15px 11px; font-size: 14px;
    font-weight: 600; color: var(--text-muted); cursor: pointer;
    border-radius: var(--radius-sm) var(--radius-sm) 0 0;
    border-bottom: 2px solid transparent; margin-bottom: -1px;
    transition: color 150ms var(--ease), background-color 150ms var(--ease), border-color 150ms var(--ease);
    white-space: nowrap; display: inline-flex; align-items: center; gap: 8px;
  }
  .tab-btn:hover { color: var(--text-main); background: var(--surface-2); }
  .tab-btn.active { color: var(--primary); border-bottom-color: var(--primary); background: var(--surface); }
  .tab-count {
    background: var(--surface-2); color: var(--text-muted); font-size: 11.5px;
    padding: 1px 7px; border-radius: 999px; font-weight: 700; font-variant-numeric: tabular-nums;
  }
  .tab-btn.active .tab-count { background: var(--primary-light); color: var(--primary); }
  .tab-pane { display: none; }
  .tab-pane.active { display: block; animation: tabReveal 160ms var(--ease); }
  @keyframes tabReveal { from { opacity: 0; transform: translateY(3px); } to { opacity: 1; transform: translateY(0); } }

  /* Secciones, cajas y tipografía */
  .caja {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-md); overflow: hidden; margin-bottom: 22px;
    padding: 8px;
    box-shadow: var(--shadow-xs);
  }
  .vacia { padding: 20px 16px; color: var(--text-muted); font-size: 14px; }
  .vacia-busqueda { text-align: center; padding: 28px 20px; }
  h2 {
    font-size: 1.125rem; font-weight: 700; margin: 28px 0 4px;
    color: var(--text-main); letter-spacing: -0.015em; text-wrap: balance;
  }
  h2:first-child { margin-top: 0; }
  .h3 { font-size: 0.96rem; font-weight: 700; margin: 20px 0 4px; color: var(--text-main); }
  .sub2 { color: var(--text-muted); font-size: 13.5px; margin: 0 0 14px; line-height: 1.55; max-width: 78ch; }
  .chico { font-size: 12px; }
  a { color: var(--primary); text-decoration: none; font-weight: 600; text-underline-offset: 3px; }
  a:hover { text-decoration: underline; }
  .persona { color: var(--text-main); font-weight: 600; }
  .persona:hover .persona-nom { color: var(--primary); text-decoration: underline; }

  /* Tablas */
  .table-responsive { overflow-x: auto; -webkit-overflow-scrolling: touch; }
  .tabla-minimalista { width: 100%; border-collapse: collapse; font-size: 13.5px; }
  .tabla-minimalista th {
    text-align: left; font-size: 11.5px; color: var(--text-muted);
    text-transform: uppercase; letter-spacing: 0.04em; padding: 10px 14px;
    border-bottom: 1px solid var(--border); font-weight: 700;
    white-space: nowrap; background: var(--surface-subtle);
  }
  .tabla-minimalista td {
    padding: 11px 14px; border-bottom: 1px solid var(--border-light);
    vertical-align: middle; color: var(--text-main);
  }
  .tabla-minimalista tbody tr.fila-estudiante { cursor: pointer; transition: background-color 120ms var(--ease); }
  .tabla-minimalista tbody tr.fila-estudiante:hover { background-color: #f4f7fb; }
  .tabla-minimalista tbody tr.fila-estudiante.is-open { background-color: var(--primary-light); }
  .tabla-minimalista tbody tr:last-child td { border-bottom: none; }

  .num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .num-val { font-variant-numeric: tabular-nums; }
  .mono { font-family: var(--font-mono); font-size: 12.5px; }
  .tenue { color: var(--text-muted); }
  .bien { color: var(--success-ink); font-weight: 600; }
  .mal { color: var(--danger-ink); font-weight: 600; }
  .pend { color: var(--warning-ink); font-weight: 600; }
  .mensaje { font-size: 12.5px; margin-top: 2px; max-width: 68ch; word-break: break-word; }
  .error-inline { font-family: var(--font-mono); font-size: 12.5px; color: var(--danger-ink); }
  .comentario-txt { margin-top: 3px; color: var(--text-main); max-width: 72ch; }
  .fila-comentario td { background: var(--surface-subtle); }

  /* Pills y badges semánticos */
  .pill {
    display: inline-flex; align-items: center; gap: 4px;
    padding: 2px 8px; border-radius: 999px; font-size: 12px; font-weight: 600;
    line-height: 1.35; white-space: nowrap; font-variant-numeric: tabular-nums;
  }
  .pill-success { background: var(--success-bg); color: var(--success-ink); border: 1px solid var(--success-border); }
  .pill-warning { background: var(--warning-bg); color: var(--warning-ink); border: 1px solid var(--warning-border); }
  .pill-danger { background: var(--danger-bg); color: var(--danger-ink); border: 1px solid var(--danger-border); }
  .pill-neutral { background: var(--surface-2); color: var(--text-secondary); border: 1px solid var(--border); }

  .badge-cuad {
    background: var(--primary-light); color: var(--primary); border: 1px solid var(--primary-border);
    padding: 2px 8px; border-radius: var(--radius-sm); font-size: 12px; font-weight: 600;
    white-space: nowrap; display: inline-block; margin-bottom: 2px;
  }
  .badge-resueltos { font-variant-numeric: tabular-nums; color: var(--text-main); font-size: 13.5px; }
  .notas-linea { margin-top: 3px; }
  .badge-nota {
    font-family: var(--font-mono); font-size: 11.5px; background: var(--surface-subtle);
    border: 1px solid var(--border); padding: 1px 6px; border-radius: 4px;
    color: var(--text-secondary); font-variant-numeric: tabular-nums; display: inline-block;
  }
  .badge-entregas { font-size: 12.5px; font-weight: 600; color: var(--text-secondary); }
  .badge-siguiente {
    background: var(--surface-subtle); border: 1px solid var(--border);
    border-radius: var(--radius-sm); padding: 4px 9px; font-size: 12px;
    font-weight: 600; color: var(--text-secondary); display: inline-block; line-height: 1.35;
  }
  .badge-siguiente.sig-ok { background: var(--success-bg); border-color: var(--success-border); color: var(--success-ink); }
  .badge-siguiente.sig-accion { background: var(--primary-light); border-color: var(--primary-border); color: var(--primary); }
  .cuad-celda { display: flex; flex-direction: column; align-items: flex-start; gap: 3px; }
  .marca {
    background: var(--primary); color: #ffffff; font-size: 11px; padding: 2px 7px;
    border-radius: 999px; font-weight: 600; white-space: nowrap; display: inline-block;
  }

  /* Barra de herramientas de estudiantes */
  .toolbar-estudiantes {
    display: flex; flex-direction: column; gap: 12px;
    padding: 12px 14px; border: 1px solid var(--border-light);
    border-radius: var(--radius-sm); margin-bottom: 6px;
    background: var(--surface-subtle);
  }
  .toolbar-top {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
  }
  .toolbar-right { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
  .search-box {
    display: flex; align-items: center; gap: 8px; background: var(--surface);
    border: 1px solid var(--border-strong); border-radius: var(--radius-sm);
    padding: 6px 10px; min-width: 240px; flex: 1; max-width: 380px;
    transition: border-color 150ms var(--ease), box-shadow 150ms var(--ease);
  }
  .search-box:focus-within { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(30, 64, 175, 0.12); }
  .search-icon { color: var(--text-muted); display: inline-flex; }
  .search-box input {
    border: none; outline: none; font: inherit; font-size: 13.5px;
    width: 100%; background: transparent; color: var(--text-main);
  }
  .search-box input::placeholder { color: var(--text-subtle); }
  .search-clear {
    background: var(--surface-2); border: none; border-radius: 4px; color: var(--text-muted);
    width: 22px; height: 22px; display: inline-flex; align-items: center; justify-content: center;
    cursor: pointer; padding: 0;
  }
  .search-clear:hover { color: var(--text-main); background: var(--border); }

  .sort-control { display: inline-flex; align-items: center; gap: 6px; font-size: 12.5px; color: var(--text-muted); }
  .sort-control select {
    background: var(--surface); border: 1px solid var(--border-strong); border-radius: var(--radius-sm);
    padding: 6px 10px; font: inherit; font-size: 13px; color: var(--text-main); cursor: pointer;
  }
  .contador-visibles {
    font-size: 12.5px; font-weight: 600; color: var(--text-muted);
    font-variant-numeric: tabular-nums; white-space: nowrap;
  }

  .filter-pills { display: flex; gap: 6px; flex-wrap: wrap; }
  .f-pill {
    background: var(--surface); border: 1px solid var(--border-strong); border-radius: 999px;
    padding: 5px 11px; font-size: 12.5px; font-weight: 600; color: var(--text-secondary);
    cursor: pointer; display: inline-flex; align-items: center; gap: 5px;
    transition: border-color 140ms var(--ease), background-color 140ms var(--ease), color 140ms var(--ease);
  }
  .f-pill:hover { border-color: var(--primary); color: var(--primary); }
  .f-pill.active { background: var(--primary); border-color: var(--primary); color: #ffffff; }
  .f-pill-danger.active { background: var(--danger); border-color: var(--danger); color: #ffffff; }
  .f-count {
    font-size: 11px; font-variant-numeric: tabular-nums; opacity: 0.85;
    background: rgba(15, 23, 42, 0.06); padding: 0 6px; border-radius: 999px;
  }
  .f-pill.active .f-count { background: rgba(255, 255, 255, 0.22); opacity: 1; }

  /* Fila estudiante y avatar */
  .estudiante-meta { display: flex; align-items: center; gap: 11px; }
  .avatar {
    width: 34px; height: 34px; border-radius: 50%; display: flex;
    align-items: center; justify-content: center; font-size: 12px;
    font-weight: 700; flex-shrink: 0; letter-spacing: 0.02em;
  }
  .estudiante-nombre { font-weight: 650; color: var(--text-main); font-size: 13.5px; line-height: 1.3; }
  .estudiante-sub { color: var(--text-muted); font-size: 12px; font-family: var(--font-mono); }
  .tiempo-rel { font-size: 13px; color: var(--text-secondary); white-space: nowrap; }
  .btn-desplegar {
    background: var(--surface); border: 1px solid var(--border-strong); border-radius: var(--radius-sm);
    padding: 6px 10px; font-size: 12.5px; font-weight: 600; color: var(--text-secondary);
    cursor: pointer; display: inline-flex; align-items: center; gap: 5px;
    transition: all 140ms var(--ease); white-space: nowrap;
  }
  .btn-desplegar:hover { border-color: var(--primary); color: var(--primary); background: var(--primary-light); }
  .btn-desplegar.open { background: var(--primary); border-color: var(--primary); color: #ffffff; }
  .btn-desplegar .arrow { transition: transform 160ms var(--ease); }
  .btn-desplegar.open .arrow { transform: rotate(180deg); }
  .col-accion { text-align: right; width: 108px; }

  /* Acordeón / Drill-down de estudiante (sin barra lateral gruesa: borde completo + elevación suave) */
  .fila-detalle td {
    background: #eef3f9; border-bottom: 1px solid var(--border-strong);
    padding: 14px 16px;
  }
  .drilldown-wrapper {
    background: var(--surface); border: 1px solid var(--primary-border);
    border-radius: var(--radius-md); padding: 18px 20px; box-shadow: var(--shadow-sm);
  }
  .drilldown-header {
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid var(--border-light); padding-bottom: 12px;
    margin-bottom: 14px; flex-wrap: wrap; gap: 10px;
  }
  .drilldown-title { font-size: 15px; font-weight: 700; color: var(--text-main); }
  .drilldown-sid { font-size: 12px; color: var(--text-muted); margin-left: 8px; }
  .drilldown-actions { display: flex; gap: 8px; align-items: center; }
  .btn-link-out {
    font-size: 12.5px; font-weight: 600; color: var(--primary);
    padding: 5px 10px; border-radius: var(--radius-sm); text-decoration: none;
    display: inline-flex; align-items: center; gap: 5px;
    border: 1px solid var(--primary-border); background: var(--primary-light);
  }
  .btn-link-out:hover { background: #dbeafe; text-decoration: none; }
  .btn-close-det {
    background: var(--surface); border: 1px solid var(--border-strong); border-radius: var(--radius-sm);
    font-size: 12.5px; font-weight: 600; color: var(--text-secondary);
    padding: 5px 10px; cursor: pointer; display: inline-flex; align-items: center; gap: 4px;
  }
  .btn-close-det:hover { background: var(--surface-2); color: var(--text-main); }

  .sub-kpis {
    display: inline-flex; flex-wrap: wrap; background: var(--surface-subtle);
    border: 1px solid var(--border); border-radius: var(--radius-sm);
    margin-bottom: 16px; overflow: hidden;
  }
  .sub-kpi {
    padding: 7px 14px; font-size: 12.5px; color: var(--text-secondary);
    border-right: 1px solid var(--border-light); font-variant-numeric: tabular-nums;
  }
  .sub-kpi:last-child { border-right: none; }
  .sub-kpi .kpi-num { font-weight: 750; font-size: 14px; margin-right: 4px; color: var(--text-main); }
  .sub-kpi.kpi-alerta { background: var(--danger-bg); color: var(--danger-ink); }
  .sub-kpi.kpi-alerta .kpi-num { color: var(--danger-ink); }

  .subtabs-nav {
    display: flex; gap: 4px; border-bottom: 1px solid var(--border);
    margin-bottom: 16px; overflow-x: auto;
  }
  .subtab-btn {
    background: none; border: none; padding: 8px 13px; font-size: 13px;
    font-weight: 600; color: var(--text-muted); cursor: pointer;
    border-radius: var(--radius-sm) var(--radius-sm) 0 0;
    border-bottom: 2px solid transparent; margin-bottom: -1px;
    display: inline-flex; align-items: center; gap: 6px; white-space: nowrap;
  }
  .subtab-btn:hover { color: var(--text-main); background: var(--surface-subtle); }
  .subtab-btn.active { color: var(--primary); border-bottom-color: var(--primary); background: var(--primary-light); }

  /* Skeleton loader (en vez de spinner flotante) */
  .skeleton-wrap { display: flex; flex-direction: column; gap: 12px; padding: 18px 20px; background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-md); }
  .sk-line {
    height: 14px; border-radius: 6px;
    background: linear-gradient(90deg, #eef2f6 25%, #e2e8f0 50%, #eef2f6 75%);
    background-size: 200% 100%; animation: skPulse 1.2s ease-in-out infinite;
  }
  .sk-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 4px; }
  .sk-box { height: 76px; border-radius: 8px; background: linear-gradient(90deg, #eef2f6 25%, #e2e8f0 50%, #eef2f6 75%); background-size: 200% 100%; animation: skPulse 1.2s ease-in-out infinite; }
  @keyframes skPulse { 0% { background-position: 200% 0; } 100% { background-position: -200% 0; } }

  /* Subtab 1: Microcompetencias */
  .comps-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 12px; margin-bottom: 4px;
  }
  .comp-card-mini {
    background: var(--surface-subtle); border: 1px solid var(--border);
    border-radius: var(--radius-sm); padding: 13px 15px;
  }
  .comp-mini-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; gap: 8px; }
  .comp-mini-id { font-weight: 700; font-size: 14px; color: var(--text-main); }
  .comp-mini-reason { font-size: 12.5px; color: var(--text-secondary); line-height: 1.4; margin-bottom: 10px; min-height: 34px; }
  .comp-mini-bar-group { margin-bottom: 8px; }
  .comp-mini-stats { display: flex; justify-content: space-between; font-size: 12px; font-weight: 600; color: var(--text-secondary); margin-bottom: 4px; font-variant-numeric: tabular-nums; }
  .progress-bar-bg { background: var(--border); border-radius: 999px; height: 6px; overflow: hidden; }
  .progress-bar-fill { height: 100%; border-radius: 999px; }
  .comp-mini-meta { font-size: 11.5px; color: var(--text-muted); font-variant-numeric: tabular-nums; }
  .comp-mini-desc { font-size: 11.5px; color: var(--text-muted); margin-top: 6px; line-height: 1.4; }

  /* Subtab 3: Recorrido y Fallas */
  .ejerc-filter-bar { display: flex; gap: 6px; margin-bottom: 12px; flex-wrap: wrap; }
  .ejerc-f-btn {
    background: var(--surface); border: 1px solid var(--border-strong); border-radius: 999px;
    padding: 4px 11px; font-size: 12px; font-weight: 600; color: var(--text-secondary);
    cursor: pointer; display: inline-flex; align-items: center; gap: 5px;
  }
  .ejerc-f-btn.active { background: var(--text-main); color: #ffffff; border-color: var(--text-main); }
  .ejercicios-lista { display: flex; flex-direction: column; gap: 8px; }
  .ejercicio-item {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-sm); padding: 11px 14px;
  }
  .ejercicio-item.atascado { border-color: var(--danger-border); background: #fffafa; }
  .ejercicio-item.amedias { border-color: var(--warning-border); background: #fffdf7; }
  .ejercicio-item.resuelto { border-color: var(--border); }
  .ejercicio-header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; }
  .ejercicio-cod { font-weight: 700; font-size: 13px; color: var(--text-main); }
  .badge-semana { background: var(--surface-2); color: var(--text-secondary); font-size: 11.5px; padding: 2px 7px; border-radius: 4px; margin-left: 6px; font-weight: 600; }
  .ejercicio-meta { display: flex; align-items: center; gap: 10px; font-variant-numeric: tabular-nums; }
  .ejercicio-intentos { font-size: 12px; color: var(--text-muted); }

  .error-box {
    background: #0f172a; border-radius: var(--radius-sm); padding: 10px 12px;
    margin-top: 8px; font-family: var(--font-mono); font-size: 12px;
  }
  .error-type { color: #fca5a5; font-weight: 700; margin-bottom: 4px; display: flex; align-items: center; gap: 6px; }
  .error-code { color: #f1f5f9; margin: 0; white-space: pre-wrap; word-break: break-word; font-family: inherit; font-size: inherit; line-height: 1.45; }

  /* Desplegables de grupos */
  .grupos { overflow: visible; }
  .grupo { border-bottom: 1px solid var(--border); }
  .grupo:last-child { border-bottom: none; }
  .grupo > summary {
    cursor: pointer; padding: 12px 16px; display: flex; align-items: center;
    gap: 8px; flex-wrap: wrap; list-style: none; user-select: none;
    transition: background-color 120ms var(--ease);
  }
  .grupo > summary::-webkit-details-marker { display: none; }
  .grupo > summary:hover { background: var(--surface-subtle); }
  .grupo[open] > summary { border-bottom: 1px solid var(--border); background: var(--surface-subtle); }
  .grupo-chev { display: inline-flex; color: var(--text-muted); transition: transform 160ms var(--ease); }
  .grupo[open] > summary .grupo-chev, .guia[open] > summary .grupo-chev { transform: rotate(90deg); }
  .gtit { font-weight: 700; color: var(--text-main); font-size: 14px; }
  .gcod { font-size: 12px; }
  .gres { margin-left: auto; font-size: 13px; color: var(--text-muted); white-space: nowrap; font-variant-numeric: tabular-nums; }
  .gtabla { overflow-x: auto; }

  .estrellas { color: var(--warning); display: inline-flex; align-items: center; gap: 1px; vertical-align: -1px; margin-right: 4px; }
  .guia > summary {
    cursor: pointer; font-weight: 600; color: var(--primary); list-style: none;
    padding: 12px 16px; display: flex; align-items: center; gap: 8px;
  }
  .guia > summary::-webkit-details-marker { display: none; }
  .guia > summary:hover { background: var(--surface-subtle); }
  .guia[open] > summary { border-bottom: 1px solid var(--border); }

  /* Salud y Competencias */
  .salud-strip {
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px;
    font-size: 13px; color: var(--text-secondary); margin-bottom: 14px;
    font-variant-numeric: tabular-nums;
  }
  .salud-strip .sep { color: var(--border-strong); }
  .comps { display: grid; gap: 14px; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); margin-bottom: 16px; }
  .comp { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 15px 16px; box-shadow: var(--shadow-xs); }
  .comp-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 8px; }
  .comp-id { font-size: 14px; color: var(--text-main); }
  .comp-e { font-size: 13.5px; color: var(--text-main); margin-bottom: 8px; font-variant-numeric: tabular-nums; }
  .comp-pct { color: var(--text-muted); font-weight: 600; }
  .comp-d { font-size: 12.5px; color: var(--text-muted); margin-top: 10px; line-height: 1.45; }
  .barra { height: 7px; background: var(--surface-2); border-radius: 999px; overflow: hidden; }
  .relleno { height: 100%; border-radius: 999px; }

  .nivel-por { font-size: 12.5px; color: var(--text-secondary); margin: 0 0 10px; line-height: 1.45; }
  .semanas { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin: 0 0 16px; font-size: 13px; }
  .semanas a {
    display: inline-block; padding: 4px 11px; border: 1px solid var(--border-strong);
    border-radius: 999px; text-decoration: none; color: var(--text-secondary); background: var(--surface);
    font-weight: 600;
  }
  .semanas a:hover { border-color: var(--primary); color: var(--primary); text-decoration: none; }
  .semanas a.puesto { background: var(--primary); color: #ffffff; border-color: var(--primary); }

  /* Botones y formulario de corte */
  .btn {
    padding: 8px 16px; border: 1px solid var(--primary); border-radius: var(--radius-sm);
    background: var(--primary); color: #ffffff; font: inherit; font-size: 13.5px;
    font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 7px;
    transition: background-color 140ms var(--ease), opacity 140ms var(--ease);
  }
  .btn:hover { background: var(--primary-hover); }
  .btn:disabled { opacity: 0.55; cursor: not-allowed; }
  .btn-sec {
    padding: 7px 13px; border: 1px solid var(--border-strong); border-radius: var(--radius-sm);
    background: var(--surface); color: var(--text-main); font: inherit; font-size: 13px;
    font-weight: 600; cursor: pointer;
  }
  .btn-sec:hover { border-color: var(--primary); color: var(--primary); background: var(--primary-light); }

  .corte-form {
    padding: 18px 20px; display: flex; flex-wrap: wrap; align-items: flex-end; gap: 12px;
  }
  .corte-campo { display: flex; flex-direction: column; gap: 5px; flex: 1; min-width: 220px; max-width: 340px; }
  .corte-campo label { font-size: 13px; font-weight: 600; color: var(--text-main); }
  .corte-campo input {
    padding: 8px 12px; border: 1px solid var(--border-strong); border-radius: var(--radius-sm);
    font: inherit; font-size: 14px; color: var(--text-main); background: var(--surface);
  }
  .corte-campo input:focus { border-color: var(--primary); outline: none; box-shadow: 0 0 0 3px rgba(30, 64, 175, 0.12); }
  .corte-estado { font-size: 13px; font-weight: 600; min-height: 20px; align-self: center; }
  .corte-estado.ok { color: var(--success-ink); }
  .corte-estado.err { color: var(--danger-ink); }

  .volver {
    display: inline-flex; align-items: center; gap: 6px; margin-bottom: 14px;
    font-size: 13.5px; color: var(--text-secondary); font-weight: 600;
  }
  .volver:hover { color: var(--primary); }
  .docentes-lista { margin-top: 10px; font-size: 12.5px; color: var(--text-muted); }
  .docentes-label { font-weight: 600; color: var(--text-secondary); }

  /* Ficha cabecera estudiante */
  .ficha-header {
    display: flex; align-items: center; gap: 16px; flex-wrap: wrap;
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-lg); padding: 18px 20px; margin-bottom: 22px;
    box-shadow: var(--shadow-xs);
  }
  .ficha-meta { font-size: 13px; color: var(--text-muted); display: flex; gap: 8px 14px; align-items: center; flex-wrap: wrap; margin-top: 4px; }

  /* Chips de nivel por competencia */
  .celda-chips { min-width: 240px; }
  .chip-comp {
    display: inline-flex; align-items: center; gap: 6px; margin: 3px 6px 3px 0;
    padding: 4px 9px 4px 8px; border-radius: 999px; border: 1px solid var(--border); white-space: nowrap;
    background: var(--surface-subtle); font-size: 12px; line-height: 1.35; cursor: help;
  }
  .chip-cod { font-weight: 700; color: var(--text-main); letter-spacing: 0.01em; }
  .chip-niv { font-weight: 800; font-size: 11px; padding: 2px 7px; border-radius: 999px; color: #ffffff; background: #cbd5e1; }
  .chip-rv { color: var(--text-secondary); font-variant-numeric: tabular-nums; font-size: 11.5px; }
  .chip-n3 { background: var(--success-bg); border-color: var(--success-border); }
  .chip-n3 .chip-niv { background: var(--success); }
  .chip-n2 { background: var(--warning-bg); border-color: var(--warning-border); }
  .chip-n2 .chip-niv { background: var(--warning); }
  .chip-n1 { background: var(--danger-bg); border-color: var(--danger-border); }
  .chip-n1 .chip-niv { background: var(--danger); }
  .chip-sin .chip-niv { background: none; color: var(--text-muted); font-weight: 700; padding: 1px 2px; }
  .chip-sin .chip-cod { color: var(--text-muted); font-weight: 600; }

  .leyenda {
    display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 12px; color: var(--text-muted);
    margin: 0 0 10px; align-items: center;
  }
  .leyenda .cuadro { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; }
  .table-container > .leyenda { padding: 8px 12px 10px; margin: 0 0 4px; border-bottom: 1px solid var(--border-light); background: var(--surface); }

  /* Gráficos SVG inline */
  .grafico { display: block; width: 100%; height: auto; max-width: 820px; font-family: inherit; }
  .grafico-caja { padding: 16px 18px 14px; margin-bottom: 16px; }
  .grafico-head { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; flex-wrap: wrap; margin-bottom: 8px; }
  .grafico-titulo { font-size: 14px; font-weight: 700; color: var(--text-main); }
  .grafico-pie { font-size: 12.5px; color: var(--text-muted); margin: 10px 0 0; max-width: 76ch; }
  .grafico-en-grupo { padding: 14px 16px 8px; border-bottom: 1px solid var(--border-light); background: var(--surface-subtle); }

  /* Responsive */
  @media (max-width: 960px) {
    .resumen-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .metrica { border-bottom: 1px solid var(--border-light); }
    .metrica:nth-child(2n) { border-right: none; }
    .metrica:nth-last-child(-n+2) { border-bottom: none; }
    .sk-grid { grid-template-columns: 1fr; }
  }
  @media (max-width: 600px) {
    body { padding: 16px 12px 60px; }
    .resumen-strip { grid-template-columns: 1fr; }
    .metrica { border-right: none; border-bottom: 1px solid var(--border-light); }
    .metrica:last-child { border-bottom: none; }
    .search-box { max-width: none; min-width: 0; width: 100%; }
    .tabla-minimalista th, .tabla-minimalista td { padding: 9px 10px; }
    .drilldown-wrapper { padding: 14px; }
  }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important; }
  }
"""


def _pagina(titulo, cuerpo):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(titulo)}</title><style>{ESTILO}</style></head>
<body><div class="marco">{cuerpo}</div></body></html>"""


def _html_panel(base_url, datos=None, aviso=None):
    historial, hay_historial = _historial()
    activo, ciclo = _ciclo(datos, historial)
    entregas = _entregas()
    _, notas = _libro()
    nombres = (datos or {}).get("nombres") or {}
    ultima = max((e["cuando"] for e in entregas), default=0)
    raiz = base_url.rstrip("/")

    lista_estudiantes = [e for e in (datos or {}).get("estudiantes", []) if e.get("rol") != "instructor"]
    total_estudiantes = len(lista_estudiantes)
    activos_recientes = sum(1 for e in lista_estudiantes if _epoch_iso(e.get("ultimo_intento")) or _epoch_iso(e.get("ultimo_ingreso")))
    total_atascados = sum(e.get("ejercicios_atascados", 0) for e in lista_estudiantes)
    estudiantes_con_atascados = sum(1 for e in lista_estudiantes if e.get("ejercicios_atascados", 0) > 0)

    por_calificar = sum(1 for e in entregas if not e["calificada"][0] or e["calificada"][1])
    sin_recoger = sum(f.get("sin_recoger") or 0 for f in ciclo)
    total_pendientes_entrega = por_calificar + sin_recoger

    banda_analitica = (f'<div class="banda" role="alert">{_ico("alert", 16)}<div>{html.escape(aviso)}</div></div>'
                       if aviso else "")

    info_activo = next((f for f in ciclo if f["activa"]), None)
    if info_activo and info_activo.get("cierra"):
        sub_activo = f"Cierra {html.escape(str(info_activo['cierra'])[:16])}"
    elif info_activo and info_activo.get("abre"):
        sub_activo = f"Abre {html.escape(str(info_activo['abre'])[:16])}"
    elif activo:
        sub_activo = "Publicado sin fecha de cierre"
    else:
        sub_activo = "Ningún cuadernillo activo"

    cabecera = f"""
    <header class="top-header">
      <div>
        <h1>Panel docente <span class="curso-tag">{html.escape(CURSO)}</span></h1>
        <p class="sub">
          <span>Seguimiento de estudiantes, cuadernillos y competencias</span>
          <span class="sub-dot" aria-hidden="true">·</span>
          <span>Última entrega: {_hace(ultima)}</span>
        </p>
      </div>
      <div>
        <a class="btn-top-action" href="{html.escape(raiz, quote=True)}/formgrader">
          <span>Abrir formgrader</span> {_ico("external", 14)}
        </a>
      </div>
    </header>
    """

    clase_atencion = "metrica-alerta" if estudiantes_con_atascados > 0 else "metrica-ok"
    ico_atencion = _ico("alert", 16, "metrica-ico") if estudiantes_con_atascados > 0 else _ico("check-circle", 16, "metrica-ico")
    accion_atencion = ('<span class="metrica-accion">Filtrar en listado →</span>'
                       if estudiantes_con_atascados > 0 else '')

    clase_entregas = "metrica-pendiente" if total_pendientes_entrega > 0 else ""
    accion_entregas = ('<span class="metrica-accion">Ver cuadernillos →</span>'
                       if total_pendientes_entrega > 0 else '')

    resumen = f"""
    <section class="resumen-strip" aria-label="Resumen operativo del curso">
      <div class="metrica">
        <div class="metrica-head">
          <span>Esta semana</span>
          {_ico("book", 16, "metrica-ico")}
        </div>
        <div class="metrica-val">{html.escape(_titulo(activo)) if activo else '<span class="tenue">Sin activo</span>'}</div>
        <div class="metrica-sub">{sub_activo}</div>
      </div>

      <div class="metrica">
        <div class="metrica-head">
          <span>Estudiantes</span>
          {_ico("users", 16, "metrica-ico")}
        </div>
        <div class="metrica-val">{total_estudiantes}</div>
        <div class="metrica-sub"><b class="bien">{activos_recientes}</b> con actividad registrada</div>
      </div>

      <button type="button" class="metrica {clase_atencion}" onclick="irAAtascados()" title="Mostrar solo los estudiantes con ejercicios atascados">
        <div class="metrica-head">
          <span>Atención requerida</span>
          {ico_atencion}
        </div>
        <div class="metrica-val">{estudiantes_con_atascados} <span class="metrica-unidad">est.</span></div>
        <div class="metrica-sub">{total_atascados} ejercicio(s) con bloqueo activo</div>
        {accion_atencion}
      </button>

      <button type="button" class="metrica {clase_entregas}" onclick="switchMainTab('tab-cuadernillos')" title="Ir al ciclo de cuadernillos y entregas">
        <div class="metrica-head">
          <span>Entregas por gestionar</span>
          {_ico("inbox", 16, "metrica-ico")}
        </div>
        <div class="metrica-val">{total_pendientes_entrega}</div>
        <div class="metrica-sub">{por_calificar} por calificar · {sin_recoger} sin recoger</div>
        {accion_entregas}
      </button>
    </section>
    """

    tabs_nav = f"""
    <nav class="tabs-nav" role="tablist" aria-label="Secciones del panel docente">
      <button type="button" class="tab-btn active" id="btn-tab-estudiantes" data-tab="tab-estudiantes"
              role="tab" aria-selected="true" aria-controls="tab-estudiantes"
              onclick="switchMainTab('tab-estudiantes')">
        {_ico("users", 15)} <span>Estudiantes</span> <span class="tab-count">{total_estudiantes}</span>
      </button>
      <button type="button" class="tab-btn" id="btn-tab-cuadernillos" data-tab="tab-cuadernillos"
              role="tab" aria-selected="false" aria-controls="tab-cuadernillos"
              onclick="switchMainTab('tab-cuadernillos')">
        {_ico("book", 15)} <span>Cuadernillos y entregas</span> <span class="tab-count">{len(ciclo)}</span>
      </button>
      <button type="button" class="tab-btn" id="btn-tab-diagnostico" data-tab="tab-diagnostico"
              role="tab" aria-selected="false" aria-controls="tab-diagnostico"
              onclick="switchMainTab('tab-diagnostico')">
        {_ico("activity", 15)} <span>Diagnóstico y telemetría</span>
      </button>
      <button type="button" class="tab-btn" id="btn-tab-competencias" data-tab="tab-competencias"
              role="tab" aria-selected="false" aria-controls="tab-competencias"
              onclick="switchMainTab('tab-competencias')">
        {_ico("target", 15)} <span>Competencias y cortes</span>
      </button>
    </nav>
    """

    pane_estudiantes = f"""
    <section id="tab-estudiantes" class="tab-pane active" role="tabpanel" aria-labelledby="btn-tab-estudiantes">
      <h2>Listado de estudiantes</h2>
      <p class="sub2">Cada fila muestra el <b>nivel de hoy en cada competencia</b> (código oficial, N1–N3 y resueltos/intentados). Un guion significa «sin evidencia» (menos de 3 ejercicios intentados), distinto de N1. Selecciona cualquier fila para revisar cuadernillos y fallas celda por celda.</p>
      {_seccion_estudiantes(datos, historial, notas, raiz)}
    </section>
    """

    pane_cuadernillos = f"""
    <section id="tab-cuadernillos" class="tab-pane" role="tabpanel" aria-labelledby="btn-tab-cuadernillos">
      <h2>Estado del ciclo por cuadernillo</h2>
      <p class="sub2">Flujo operativo: Generar → Publicar → los alumnos lo traen, trabajan y entregan → Recoger → Calificar → subir notas. La columna <b>Siguiente paso</b> indica la acción pendiente.</p>
      {_seccion_ciclo(ciclo, hay_historial)}

      <h2>Entregas recogidas en disco</h2>
      <p class="sub2">Entregas que Collect ya trajo a tu carpeta para calificar, agrupadas por cuadernillo.</p>
      {_seccion_entregas(entregas, notas, nombres, raiz, activo)}
    </section>
    """

    grafico_actividad = (_grafico_actividad(datos) or
                         '<div class="caja vacia">Todavía no hay dos días con intentos '
                         'reales para dibujar la línea de actividad.</div>')
    pane_diagnostico = f"""
    <section id="tab-diagnostico" class="tab-pane" role="tabpanel" aria-labelledby="btn-tab-diagnostico">
      <h2>Ritmo de trabajo semanal</h2>
      <p class="sub2">Intentos reales por día (ejecutar la celda vacía no cuenta). Permite detectar si el grupo trabaja de forma distribuida o se concentra la víspera del cierre.</p>
      {grafico_actividad}

      <h2>Qué cuesta y dónde se atascan</h2>
      <p class="sub2">Por ejercicio: cuántos lo intentaron, cuántos lo resolvieron (verde) y cuántos quedaron atascados (rojo). «Atascado» es quien escribió una respuesta que no pasa y aún no logra aprobarla.</p>
      {_seccion_dificultad(datos, activo)}

      <h2>Malentendidos comunes</h2>
      <p class="sub2">Errores repetidos entre varios estudiantes en el mismo ejercicio; señalan conceptos clave para retomar en clase.</p>
      {_seccion_malentendidos(datos, activo)}

      <h2>Estudiantes que requieren acompañamiento</h2>
      <p class="sub2">Personas con alta concentración de fallos recientes que podrían estar bloqueadas.</p>
      {_seccion_riesgo(datos, nombres, raiz)}

      <h2>Valoraciones del cuadernillo</h2>
      <p class="sub2">Percepción de aprendizaje, tiempo dedicado, causas de freno reportadas por el grupo y comentarios abiertos.</p>
      {_seccion_valoraciones(datos, activo)}
    </section>
    """

    pane_competencias = f"""
    <section id="tab-competencias" class="tab-pane" role="tabpanel" aria-labelledby="btn-tab-competencias">
      <h2>Avance del grupo por competencia</h2>
      <p class="sub2">Cada estudiante recibe un nivel según lo intentado y resuelto: <b>N3</b> lo resuelve con soltura, <b>N2</b> lo resuelve pero le cuesta (2 o más fallos por ejercicio o lo deja a medias) y <b>N1</b> todavía no le sale. Con menos de 3 ejercicios intentados se reporta «sin evidencia». Los códigos corresponden al microcurrículo (mCP17, mCC87, mCC103).</p>
      {_seccion_salud(datos)}
      {_seccion_competencias(datos, lista_estudiantes)}
      {_guia_competencias((datos or {}).get('competencias', []))}

      <h2>Congelar un corte evaluativo</h2>
      <p class="sub2">Guarda una instantánea fechada de los niveles de hoy (por ejemplo, <b>pre</b>, <b>corte_1</b> o <b>post</b>) para comparar el progreso a lo largo del semestre. Repetir una etiqueta sobrescribe ese corte.</p>
      <div class="caja corte-form">
        <div class="corte-campo">
          <label for="corte-etiqueta">Nombre del corte</label>
          <input id="corte-etiqueta" type="text" maxlength="60" placeholder="Ej.: corte_1">
        </div>
        <button type="button" id="corte-btn" class="btn">{_ico("camera", 15)} <span>Congelar corte de hoy</span></button>
        <span id="corte-dice" class="corte-estado" role="status" aria-live="polite"></span>
      </div>
    </section>
    """

    iconos_js = json.dumps({
        "target": _ico("target", 14),
        "book": _ico("book", 14),
        "alert": _ico("alert", 14),
        "check": _ico("check-circle", 13),
        "external": _ico("external", 13),
        "x": _ico("x", 13),
        "terminal": _ico("terminal", 13),
    }, ensure_ascii=False).replace("</", "<\\/")
    raiz_js = json.dumps(raiz).replace("</", "<\\/")

    scripts = rf"""
<script>
(function() {{
  var raiz = {raiz_js};
  var ICO = {iconos_js};
  var cacheEstudiantes = {{}};
  window.currentFiltroEst = "todos";

  function esc(s) {{
    if (s === null || s === undefined) return "";
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }}

  // --- Navegación de pestañas principales (clic + teclado) ---
  var TABS = ["tab-estudiantes", "tab-cuadernillos", "tab-diagnostico", "tab-competencias"];

  window.switchMainTab = function(tabId) {{
    TABS.forEach(function(t) {{
      var pane = document.getElementById(t);
      var btn = document.querySelector('.tab-btn[data-tab="' + t + '"]');
      var activo = (t === tabId);
      if (pane) pane.classList.toggle("active", activo);
      if (btn) {{
        btn.classList.toggle("active", activo);
        btn.setAttribute("aria-selected", activo ? "true" : "false");
        btn.setAttribute("tabindex", activo ? "0" : "-1");
      }}
    }});
    if (history.replaceState) {{
      history.replaceState(null, null, "#" + tabId.replace("tab-", ""));
    }}
  }};

  var tablist = document.querySelector('.tabs-nav[role="tablist"]');
  if (tablist) {{
    tablist.addEventListener("keydown", function(e) {{
      var btns = Array.prototype.slice.call(tablist.querySelectorAll('[role="tab"]'));
      var idx = btns.indexOf(document.activeElement);
      if (idx === -1) return;
      var next = null;
      if (e.key === "ArrowRight") next = (idx + 1) % btns.length;
      else if (e.key === "ArrowLeft") next = (idx - 1 + btns.length) % btns.length;
      else if (e.key === "Home") next = 0;
      else if (e.key === "End") next = btns.length - 1;
      if (next !== null) {{
        e.preventDefault();
        btns[next].focus();
        window.switchMainTab(btns[next].getAttribute("data-tab"));
      }}
    }});
  }}

  // Acceso directo desde la franja superior
  window.irAAtascados = function() {{
    window.switchMainTab("tab-estudiantes");
    var btn = document.querySelector('#filtro-pills-est .f-pill[data-filtro="atascados"]');
    if (btn) window.setFiltroEstudiantes("atascados", btn);
    var tabla = document.getElementById("tabla-estudiantes");
    if (tabla) tabla.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
  }};

  // --- Filtro, búsqueda y ordenamiento en tabla de estudiantes ---
  window.filtrarEstudiantes = function() {{
    var input = document.getElementById("filtro-busqueda-est");
    var btnLimpiar = document.getElementById("btn-limpiar-busqueda");
    var txt = (input ? input.value : "").toLowerCase().trim();
    if (btnLimpiar) btnLimpiar.hidden = !txt;

    var filtroPill = window.currentFiltroEst || "todos";
    var filas = document.querySelectorAll(".fila-estudiante");
    var total = filas.length;
    var visibles = 0;

    filas.forEach(function(fila) {{
      var sid = (fila.getAttribute("data-sid") || "").toLowerCase();
      var safeId = fila.getAttribute("data-safeid") || "";
      var nombre = fila.getAttribute("data-nombre") || "";
      var email = fila.getAttribute("data-email") || "";
      var atascados = parseInt(fila.getAttribute("data-atascados") || "0", 10);
      var ingreso = fila.getAttribute("data-ingreso") === "1";
      var nivel = parseInt(fila.getAttribute("data-nivel") || "0", 10);
      var detRow = document.getElementById("det-row-" + safeId);

      var coincideTexto = !txt || nombre.indexOf(txt) !== -1 || email.indexOf(txt) !== -1 || sid.indexOf(txt) !== -1;
      var coincideFiltro = true;
      if (filtroPill === "atascados") coincideFiltro = atascados > 0;
      else if (filtroPill === "al_dia") coincideFiltro = atascados === 0 && ingreso;
      else if (filtroPill === "sin_actividad") coincideFiltro = !ingreso;
      else if (filtroPill === "sin_nivel") coincideFiltro = nivel === 0;

      if (coincideTexto && coincideFiltro) {{
        fila.hidden = false;
        visibles++;
      }} else {{
        fila.hidden = true;
        if (detRow) detRow.hidden = true;
        fila.classList.remove("is-open");
        var b = document.getElementById("btn-toggle-" + safeId);
        if (b) {{ b.classList.remove("open"); b.setAttribute("aria-expanded", "false"); }}
      }}
    }});

    var contador = document.getElementById("contador-visibles-est");
    if (contador) contador.textContent = visibles + " de " + total;
    var noRes = document.getElementById("no-coincidencias-est");
    if (noRes) noRes.hidden = (visibles > 0);
  }};

  window.limpiarBusquedaEstudiantes = function() {{
    var input = document.getElementById("filtro-busqueda-est");
    if (input) {{ input.value = ""; input.focus(); }}
    window.filtrarEstudiantes();
  }};

  window.resetFiltrosEstudiantes = function() {{
    var input = document.getElementById("filtro-busqueda-est");
    if (input) input.value = "";
    var btnTodos = document.querySelector('#filtro-pills-est .f-pill[data-filtro="todos"]');
    window.setFiltroEstudiantes("todos", btnTodos);
  }};

  window.setFiltroEstudiantes = function(filtro, btn) {{
    window.currentFiltroEst = filtro;
    var pills = document.querySelectorAll("#filtro-pills-est .f-pill");
    pills.forEach(function(p) {{
      var activo = (p === btn);
      p.classList.toggle("active", activo);
      p.setAttribute("aria-pressed", activo ? "true" : "false");
    }});
    window.filtrarEstudiantes();
  }};

  // Conserva orden original para restaurarlo
  var tbodyEst = document.getElementById("tbody-estudiantes");
  var ordenInicial = [];
  if (tbodyEst) {{
    ordenInicial = Array.prototype.slice.call(tbodyEst.querySelectorAll("tr.fila-estudiante"));
  }}

  window.ordenarEstudiantes = function(criterio) {{
    if (!tbodyEst) return;
    var pares = ordenInicial.map(function(fila) {{
      var safeId = fila.getAttribute("data-safeid");
      return {{ fila: fila, det: document.getElementById("det-row-" + safeId) }};
    }});
    if (criterio === "atascados") {{
      pares.sort(function(a, b) {{
        return parseInt(b.fila.getAttribute("data-atascados") || "0", 10) - parseInt(a.fila.getAttribute("data-atascados") || "0", 10);
      }});
    }} else if (criterio === "actividad") {{
      pares.sort(function(a, b) {{
        return parseInt(b.fila.getAttribute("data-ultimo") || "0", 10) - parseInt(a.fila.getAttribute("data-ultimo") || "0", 10);
      }});
    }} else if (criterio === "resueltos") {{
      pares.sort(function(a, b) {{
        return parseInt(b.fila.getAttribute("data-resueltos") || "0", 10) - parseInt(a.fila.getAttribute("data-resueltos") || "0", 10);
      }});
    }} else if (criterio === "nombre") {{
      pares.sort(function(a, b) {{
        return (a.fila.getAttribute("data-nombre") || "").localeCompare(b.fila.getAttribute("data-nombre") || "", "es");
      }});
    }}
    pares.forEach(function(p) {{
      tbodyEst.appendChild(p.fila);
      if (p.det) tbodyEst.appendChild(p.det);
    }});
  }};

  // --- Despliegue interactivo / Accordion por estudiante ---
  window.toggleDesdeFila = function(tr, evt) {{
    if (!tr) return;
    if (evt) {{
      if (evt.target && evt.target.closest("a")) return;
      evt.stopPropagation();
    }}
    var sid = tr.getAttribute("data-sid") || "";
    var safeId = tr.getAttribute("data-safeid") || "";
    var nombre = tr.getAttribute("data-nombre-real") || sid;
    toggleFilaEstudiante(sid, safeId, nombre, tr);
  }};

  function toggleFilaEstudiante(sid, safeId, nombre, tr) {{
    var row = document.getElementById("det-row-" + safeId);
    var btn = document.getElementById("btn-toggle-" + safeId);
    var fila = tr || document.getElementById("fila-" + safeId);
    if (!row) return;

    var abrir = row.hidden;
    row.hidden = !abrir;
    if (fila) fila.classList.toggle("is-open", abrir);
    if (btn) {{
      btn.classList.toggle("open", abrir);
      btn.setAttribute("aria-expanded", abrir ? "true" : "false");
    }}
    if (abrir) {{
      if (!cacheEstudiantes[sid]) {{
        window.cargarDetalleEstudiante(sid, safeId, nombre);
      }} else {{
        renderDetalleEstudiante(sid, safeId, nombre, cacheEstudiantes[sid]);
      }}
    }}
  }}

  window.cerrarDetalle = function(safeId) {{
    var fila = document.getElementById("fila-" + safeId);
    if (fila) {{
      toggleFilaEstudiante(fila.getAttribute("data-sid") || "", safeId, fila.getAttribute("data-nombre-real") || "", fila);
    }}
  }};

  window.cargarDetalleEstudiante = function(sid, safeId, nombre) {{
    var box = document.getElementById("det-box-" + safeId);
    if (!box) return;
    box.innerHTML =
      '<div class="skeleton-wrap" aria-busy="true" aria-label="Cargando detalle del estudiante">' +
      '  <div class="sk-line" style="width:38%"></div>' +
      '  <div class="sk-line" style="width:62%;height:11px"></div>' +
      '  <div class="sk-grid"><div class="sk-box"></div><div class="sk-box"></div><div class="sk-box"></div></div>' +
      '</div>';

    fetch(raiz + "/panel-docente/api/estudiante/" + encodeURIComponent(sid))
      .then(function(r) {{
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      }})
      .then(function(data) {{
        cacheEstudiantes[sid] = data;
        renderDetalleEstudiante(sid, safeId, nombre, data);
      }})
      .catch(function() {{
        box.innerHTML =
          '<div class="drilldown-wrapper" style="text-align:center">' +
          '<p class="mal" style="margin:0 0 10px">No se pudo cargar el detalle de ' + esc(nombre) + '.</p>' +
          '<button type="button" class="btn-sec" data-retry-safeid="' + esc(safeId) + '">Reintentar</button>' +
          '</div>';
        var retry = box.querySelector("[data-retry-safeid]");
        if (retry) {{
          retry.addEventListener("click", function() {{
            window.cargarDetalleEstudiante(sid, safeId, nombre);
          }});
        }}
      }});
  }};

  function renderDetalleEstudiante(sid, safeId, nombre, data) {{
    var box = document.getElementById("det-box-" + safeId);
    if (!box) return;

    var comps = data.competencias || [];
    var cuads = data.cuadernillos || [];
    var ejercs = data.ejercicios || [];

    var nAtascados = ejercs.filter(function(e){{ return !e.resuelto && !e.solo_ejecuto_vacio && !e.a_medias; }}).length;
    var nResueltos = ejercs.filter(function(e){{ return e.resuelto; }}).length;
    var nEntregados = cuads.filter(function(c){{ return c.entregado; }}).length;

    var h = '<div class="drilldown-wrapper">';
    h += '<div class="drilldown-header">';
    h += '  <div><span class="drilldown-title">' + esc(nombre) + '</span><span class="drilldown-sid mono">' + esc(sid) + '</span></div>';
    h += '  <div class="drilldown-actions">';
    h += '    <a class="btn-link-out" href="' + esc(raiz) + '/panel-docente/estudiante/' + encodeURIComponent(sid) + '" target="_blank" rel="noopener noreferrer">Ficha completa ' + ICO.external + '</a>';
    h += '    <button type="button" class="btn-close-det" onclick="cerrarDetalle(\'' + esc(safeId) + '\')">' + ICO.x + ' Cerrar</button>';
    h += '  </div>';
    h += '</div>';

    h += '<div class="sub-kpis">';
    h += '  <div class="sub-kpi"><span class="kpi-num">' + nResueltos + '</span> resueltos</div>';
    h += '  <div class="sub-kpi ' + (nAtascados > 0 ? 'kpi-alerta' : '') + '"><span class="kpi-num">' + nAtascados + '</span> atascados</div>';
    h += '  <div class="sub-kpi"><span class="kpi-num">' + nEntregados + '/' + cuads.length + '</span> cuadernillos entregados</div>';
    h += '</div>';

    h += '<div class="subtabs-nav" role="tablist">';
    h += '  <button type="button" class="subtab-btn active" role="tab" aria-selected="true" id="st-btn-comps-' + esc(safeId) + '" onclick="switchSubTab(\'' + esc(safeId) + '\', \'comps\')">' + ICO.target + ' Microcompetencias (' + comps.length + ')</button>';
    h += '  <button type="button" class="subtab-btn" role="tab" aria-selected="false" id="st-btn-cuads-' + esc(safeId) + '" onclick="switchSubTab(\'' + esc(safeId) + '\', \'cuads\')">' + ICO.book + ' Cuadernillos (' + cuads.length + ')</button>';
    h += '  <button type="button" class="subtab-btn" role="tab" aria-selected="false" id="st-btn-ejercs-' + esc(safeId) + '" onclick="switchSubTab(\'' + esc(safeId) + '\', \'ejercs\')">' + ICO.alert + ' Recorrido y fallas (' + ejercs.length + ')</button>';
    h += '</div>';

    // Subtab 1: Microcompetencias
    h += '<div class="subtab-pane" id="st-pane-comps-' + safeId + '">';
    if (!comps.length) {{
      h += '<div class="vacia" style="padding:10px 0">Sin datos de competencias registrados para este estudiante.</div>';
    }} else {{
      h += '<div class="comps-grid">';
      comps.forEach(function(c) {{
        var nivel = c.nivel;
        var badgeClass = nivel === 3 ? "pill-success" : (nivel === 2 ? "pill-warning" : (nivel === 1 ? "pill-danger" : "pill-neutral"));
        var nivelTexto = nivel ? ("Nivel " + nivel) : "Sin medir";
        var vistos = c.ejercicios_vistos || 0;
        var resueltos = c.ejercicios_resueltos || 0;
        var pct = vistos > 0 ? Math.round(100 * resueltos / vistos) : 0;
        var barColor = pct >= 70 ? "var(--success)" : (pct >= 40 ? "var(--warning)" : "var(--danger)");

        h += '<div class="comp-card-mini">';
        h += '  <div class="comp-mini-head">';
        h += '    <span class="comp-mini-id">' + esc(c.codigo || c.competencia_id) + (c.codigo && c.codigo !== c.competencia_id ? ' <span class="mono tenue chico">' + esc(c.competencia_id) + '</span>' : '') + '</span>';
        h += '    <span class="pill ' + badgeClass + '">' + nivelTexto + '</span>';
        h += '  </div>';
        h += '  <div class="comp-mini-reason">' + esc(c.motivo_nivel || 'Sin evidencia suficiente para dictaminar nivel') + '</div>';
        h += '  <div class="comp-mini-bar-group">';
        h += '    <div class="comp-mini-stats"><span>' + resueltos + ' de ' + vistos + ' resueltos</span><span>' + pct + '%</span></div>';
        h += '    <div class="progress-bar-bg"><div class="progress-bar-fill" style="width:' + pct + '%;background:' + barColor + '"></div></div>';
        h += '  </div>';
        h += '  <div class="comp-mini-meta">' + (c.intentos || 0) + ' intento(s) · ' + (c.abandonos || 0) + ' abandono(s)</div>';
        h += '  <div class="comp-mini-desc">' + esc(c.descripcion || '') + '</div>';
        h += '</div>';
      }});
      h += '</div>';
    }}
    h += '</div>';

    // Subtab 2: Cuadernillos
    h += '<div class="subtab-pane" id="st-pane-cuads-' + safeId + '" hidden>';
    if (!cuads.length) {{
      h += '<div class="vacia" style="padding:10px 0">No hay cuadernillos registrados en el curso.</div>';
    }} else {{
      h += '<div class="table-responsive"><table class="tabla-minimalista">';
      h += '<thead><tr><th>Cuadernillo</th><th>Descargado</th><th>Entregado</th><th class="num">Nota oficial</th><th>Estado</th></tr></thead><tbody>';
      cuads.forEach(function(q) {{
        var notaTxt = (q.nota_obtenida !== null && q.nota_maxima !== null)
          ? ('<b>' + esc(q.nota_obtenida) + '</b> / ' + esc(q.nota_maxima))
          : '<span class="tenue">—</span>';
        var estadoPill = '';
        if (q.reentregada) estadoPill = '<span class="pill pill-danger">Reentregado tras calificar</span>';
        else if (q.calificada) estadoPill = '<span class="pill pill-success">Calificado</span>';
        else if (q.entregado) estadoPill = '<span class="pill pill-warning">Aún sin calificar</span>';
        else if (q.traido) estadoPill = '<span class="pill pill-neutral">En progreso</span>';
        else estadoPill = '<span class="tenue chico">Sin abrir</span>';
        h += '<tr>';
        h += '  <td><b>' + esc(q.titulo) + '</b> <span class="mono tenue chico">(' + esc(q.tarea) + ')</span></td>';
        h += '  <td>' + (q.traido_hace ? esc(q.traido_hace) : '<span class="tenue">No</span>') + '</td>';
        h += '  <td>' + (q.entregado_hace ? esc(q.entregado_hace) : '<span class="tenue">Sin entregar</span>') + '</td>';
        h += '  <td class="num">' + notaTxt + '</td>';
        h += '  <td>' + estadoPill + '</td>';
        h += '</tr>';
      }});
      h += '</tbody></table></div>';
    }}
    h += '</div>';

    // Subtab 3: Recorrido y Fallas
    h += '<div class="subtab-pane" id="st-pane-ejercs-' + safeId + '" hidden>';
    if (!ejercs.length) {{
      h += '<div class="vacia" style="padding:10px 0">El estudiante aún no ha ejecutado ninguna prueba de código en sus cuadernillos.</div>';
    }} else {{
      var nFallas = ejercs.filter(function(e){{ return !e.resuelto && !e.solo_ejecuto_vacio; }}).length;
      h += '<div class="ejerc-filter-bar">';
      h += '  <button type="button" class="ejerc-f-btn active" onclick="filtrarEjercicios(\'' + esc(safeId) + '\', \'todos\', this)">Todos (' + ejercs.length + ')</button>';
      h += '  <button type="button" class="ejerc-f-btn" onclick="filtrarEjercicios(\'' + esc(safeId) + '\', \'fallas\', this)">' + ICO.alert + ' Fallas / a medias (' + nFallas + ')</button>';
      h += '  <button type="button" class="ejerc-f-btn" onclick="filtrarEjercicios(\'' + esc(safeId) + '\', \'resueltos\', this)">' + ICO.check + ' Resueltos (' + nResueltos + ')</button>';
      h += '</div>';

      h += '<div class="ejercicios-lista" id="ejerc-list-' + safeId + '">';
      ejercs.forEach(function(e) {{
        var tipoClass = e.resuelto ? "resuelto" : (e.a_medias ? "amedias" : (e.solo_ejecuto_vacio ? "vacio" : "atascado"));
        var pillClass = e.resuelto ? "pill-success" : (e.a_medias ? "pill-warning" : (e.solo_ejecuto_vacio ? "pill-neutral" : "pill-danger"));
        var estadoTexto = e.resuelto ? "Resuelto" : (e.a_medias ? "A medias" : (e.solo_ejecuto_vacio ? "Celda vacía" : "Atascado"));

        h += '<div class="ejercicio-item ' + tipoClass + '" data-estado="' + tipoClass + '">';
        h += '  <div class="ejercicio-header">';
        h += '    <div><span class="mono ejercicio-cod">' + esc(e.exercise_id) + '</span><span class="badge-semana">' + esc(e.cuadernillo_titulo) + '</span></div>';
        h += '    <div class="ejercicio-meta"><span class="pill ' + pillClass + '">' + estadoTexto + '</span><span class="ejercicio-intentos">' + (e.intentos || 0) + ' intento(s)</span><span class="tenue chico">' + esc(e.ultimo_intento_hace || '') + '</span></div>';
        h += '  </div>';

        if (!e.resuelto && (e.ultimo_error || e.ultimo_mensaje)) {{
          h += '<div class="error-box">';
          if (e.ultimo_error) h += '<div class="error-type">' + ICO.terminal + ' ' + esc(e.ultimo_error) + '</div>';
          if (e.ultimo_mensaje) h += '<pre class="error-code">' + esc(e.ultimo_mensaje) + '</pre>';
          h += '</div>';
        }}
        h += '</div>';
      }});
      h += '</div>';
    }}
    h += '</div>';

    h += '</div>';
    box.innerHTML = h;
  }}

  window.switchSubTab = function(safeId, tabKey) {{
    ["comps", "cuads", "ejercs"].forEach(function(k) {{
      var p = document.getElementById("st-pane-" + k + "-" + safeId);
      var b = document.getElementById("st-btn-" + k + "-" + safeId);
      var activo = (k === tabKey);
      if (p) p.hidden = !activo;
      if (b) {{
        b.classList.toggle("active", activo);
        b.setAttribute("aria-selected", activo ? "true" : "false");
      }}
    }});
  }};

  window.filtrarEjercicios = function(safeId, tipo, btn) {{
    var btns = btn.parentElement.querySelectorAll(".ejerc-f-btn");
    btns.forEach(function(b){{ b.classList.remove("active"); }});
    btn.classList.add("active");

    var list = document.getElementById("ejerc-list-" + safeId);
    if (!list) return;
    list.querySelectorAll(".ejercicio-item").forEach(function(item) {{
      var estado = item.getAttribute("data-estado");
      if (tipo === "todos") item.hidden = false;
      else if (tipo === "fallas") item.hidden = !(estado === "atascado" || estado === "amedias");
      else if (tipo === "resueltos") item.hidden = (estado !== "resuelto");
    }});
  }};

  // Congelar corte
  var btnCorte = document.getElementById("corte-btn");
  var diceCorte = document.getElementById("corte-dice");
  if (btnCorte) {{
    function xsrf() {{
      var m = document.cookie.match(/\b_xsrf=([^;]+)/);
      return m ? decodeURIComponent(m[1]) : "";
    }}
    btnCorte.addEventListener("click", function () {{
      var input = document.getElementById("corte-etiqueta");
      var etiqueta = (input ? input.value : "").trim();
      diceCorte.className = "corte-estado";
      if (!etiqueta) {{
        diceCorte.textContent = "Asigna un nombre al corte antes de guardar.";
        diceCorte.classList.add("err");
        if (input) input.focus();
        return;
      }}
      btnCorte.disabled = true;
      diceCorte.textContent = "Congelando corte…";
      fetch(raiz + "/panel-docente/corte", {{
        method: "POST",
        credentials: "same-origin",
        headers: {{"Content-Type": "application/json", "X-XSRFToken": xsrf()}},
        body: JSON.stringify({{etiqueta: etiqueta}})
      }}).then(function (r) {{ return r.json().then(function (j) {{ return {{ok: r.ok, cuerpo: j}}; }}); }})
        .then(function (res) {{
          btnCorte.disabled = false;
          if (res.ok) {{
            diceCorte.textContent = "Corte «" + etiqueta + "» guardado (" + res.cuerpo.filas + " filas).";
            diceCorte.classList.add("ok");
          }} else {{
            diceCorte.textContent = res.cuerpo.error || "No se pudo guardar el corte.";
            diceCorte.classList.add("err");
          }}
        }})
        .catch(function () {{
          btnCorte.disabled = false;
          diceCorte.textContent = "No se pudo guardar. Inténtalo de nuevo en un momento.";
          diceCorte.classList.add("err");
        }});
    }});
  }}

  // Activación por hash de URL
  window.addEventListener("DOMContentLoaded", function() {{
    var hash = (window.location.hash || "").replace("#", "");
    if (hash === "cuadernillos") window.switchMainTab("tab-cuadernillos");
    else if (hash === "diagnostico") window.switchMainTab("tab-diagnostico");
    else if (hash === "competencias") window.switchMainTab("tab-competencias");
    else window.switchMainTab("tab-estudiantes");
  }});
}})();
</script>
"""

    cuerpo = f"""
    {cabecera}
    {banda_analitica}
    {resumen}
    {tabs_nav}
    <main>
      {pane_estudiantes}
      {pane_cuadernillos}
      {pane_diagnostico}
      {pane_competencias}
    </main>
    {scripts}
    """
    return _pagina("Panel docente · " + CURSO, cuerpo)


# --- Ficha de un estudiante --------------------------------------------------------

def _html_ficha(base_url, sid, datos_panel, ficha, historial, aviso, semana=""):
    raiz = base_url.rstrip("/")
    persona = next((e for e in (datos_panel or {}).get("estudiantes", [])
                    if e.get("student_id") == sid), {})
    nombre = persona.get("nombre") or sid
    _, notas = _libro()
    banda = (f'<div class="banda" role="alert">{_ico("alert", 16)}<div>{html.escape(aviso)}</div></div>'
             if aviso else "")

    bg_col, text_col = _avatar_color(sid)
    inics = _iniciales(nombre, sid)
    avatar = (f'<div class="avatar" style="width:46px;height:46px;font-size:15px;background:{bg_col};color:{text_col}" '
              f'aria-hidden="true">{html.escape(inics)}</div>')

    moodle_pill = ('<span class="pill pill-success">Devolución Moodle activa</span>'
                   if persona.get("devolucion_moodle_posible") else
                   '<span class="pill pill-neutral">Moodle sin casilla de nota</span>')

    datos_persona = f"""
    <header class="ficha-header">
      {avatar}
      <div>
        <h1 style="margin:0; font-size:1.45rem;">{html.escape(nombre)}</h1>
        <div class="ficha-meta">
          <span>{html.escape(persona.get("email", "") or "sin correo")}</span>
          <span class="mono">ID: {html.escape(sid)}</span>
          <span>Último ingreso {_hace(_epoch_iso(persona.get("ultimo_ingreso")))} ({persona.get("ingresos", 0)} accesos)</span>
          {moodle_pill}
        </div>
      </div>
    </header>
    """

    filas_c = ""
    for tarea, h in sorted((historial or {}).items()):
        traido = h.get("traido", {}).get(sid, "")
        entregado = h.get("entregado", {}).get(sid, "")
        nota = notas.get((sid, tarea))
        filas_c += (f'<tr><td>{_nombre(tarea)}</td>'
                    f'<td>{_hace(_epoch_exchange(traido)) if traido else "<span class=tenue>no lo ha traído</span>"}</td>'
                    f'<td>{_hace(_epoch_exchange(entregado)) if entregado else "<span class=tenue>sin entregar</span>"}</td>'
                    f'<td class="num">{f"<b>{nota[0]:g}</b> / {nota[1]:g}" if nota else "<span class=tenue>aún sin calificar</span>"}</td></tr>')
    cuadernillos = (f'<div class="caja table-responsive"><table class="tabla-minimalista"><thead><tr><th>Cuadernillo</th><th>Lo trajo</th>'
                    f'<th>Entregó</th><th class="num">Nota</th></tr></thead><tbody>{filas_c}</tbody></table></div>'
                    if filas_c else '<div class="caja vacia">Sin cuadernillos publicados.</div>')

    ejercicios = (ficha or {}).get("ejercicios", [])
    activo = _activo_actual()

    def cuerpo_recorrido(items):
        filas = ""
        for e in items:
            if e.get("resuelto"):
                estado = '<span class="pill pill-success">Resuelto</span>'
            elif e.get("solo_ejecuto_vacio"):
                estado = '<span class="pill pill-neutral">Celda vacía</span>'
            elif e.get("a_medias"):
                estado = '<span class="pill pill-warning">A medias</span>'
            else:
                estado = '<span class="pill pill-danger">Atascado</span>'
            err = ""
            if e.get("ultimo_error") and not e.get("resuelto"):
                err = (f'<div class="error-box"><div class="error-type">{_ico("terminal", 13)} {html.escape(e["ultimo_error"])}</div>'
                       f'<pre class="error-code">{html.escape(e.get("ultimo_mensaje", ""))}</pre></div>')
            filas += (
                f'<tr><td class="mono"><b>{html.escape(e["exercise_id"])}</b></td>'
                f'<td>{estado}</td>'
                f'<td class="num">{_n(e.get("intentos"))}</td>'
                f'<td>{_hace(_epoch_iso(e.get("ultimo_intento")))}</td>'
                f'<td>{err}</td></tr>')
        return filas

    def resumen_recorrido(items):
        resueltos = sum(1 for e in items if e.get("resuelto"))
        atascados = sum(1 for e in items
                        if not e.get("resuelto") and not e.get("solo_ejecuto_vacio")
                        and not e.get("a_medias"))
        texto = f'{resueltos} de {len(items)} resuelto{"" if len(items) == 1 else "s"}'
        if atascados:
            texto += f' · <b class="mal">{atascados} atascado{"" if atascados == 1 else "s"}</b>'
        return texto

    def _tarjetas_competencia(comps):
        con_actividad = [c for c in comps if c.get("ejercicios_vistos")]
        sin_tocar = [c for c in comps
                     if not c.get("ejercicios_vistos") and c.get("ejercicios_disenados")]
        donde = f" en {html.escape(semana.replace('_', ' '))}" if semana else ""
        if not con_actividad:
            if sin_tocar:
                return ('<div class="caja vacia">Todavía no ha intentado ningún '
                        f'ejercicio{donde}, así que no hay nada que medir por '
                        'competencia.</div>')
            return (f'<div class="caja vacia">Sin datos de competencias{donde}.'
                    '</div>')

        tarjetas = ""
        for c in con_actividad:
            vistos = c.get("ejercicios_vistos", 0)
            resueltos = c.get("ejercicios_resueltos", 0)
            intentos = c.get("intentos", 0)
            abandonos = c.get("abandonos", 0)
            faltan = c.get("ejercicios_disenados", 0) - vistos
            pct = int(100 * resueltos / vistos) if vistos else 0
            color = "var(--success)" if pct >= 70 else ("var(--warning)" if pct >= 40 else "var(--danger)")

            detalle = f'{intentos} intento{"" if intentos == 1 else "s"}'
            if abandonos:
                detalle += f' · <b class="mal">{abandonos} abandono{"" if abandonos == 1 else "s"}</b>'
            if faltan > 0:
                detalle += f' · <span class="tenue">{faltan} sin tocar</span>'

            nivel = c.get("nivel")
            motivo = html.escape(c.get("motivo_nivel", ""))
            if nivel:
                badge_cls = {3: "pill-success", 2: "pill-warning"}.get(nivel, "pill-danger")
                insignia = f'<span class="pill {badge_cls}">Nivel {nivel}</span>'
            else:
                insignia = '<span class="pill pill-neutral">Sin medir</span>'
                color = "#cbd5e1"

            tarjetas += (
                f'<div class="comp"><div class="comp-top">'
                f'<div class="comp-id">{_etiqueta_comp(c)}</div>'
                f'{insignia}</div>'
                f'<div class="nivel-por">{motivo}</div>'
                f'<div class="comp-e"><b>{resueltos}</b> de {vistos} '
                f'resuelto{"" if vistos == 1 else "s"} <span class="comp-pct">({pct}%)</span></div>'
                f'<div class="barra"><div class="relleno" style="width:{pct}%;background:{color}"></div></div>'
                f'<div class="comp-e" style="margin-top:8px;font-size:12.5px">{detalle}</div>'
                f'<div class="comp-d">{html.escape(c.get("descripcion", ""))}</div></div>')

        resto = ""
        if sin_tocar:
            resto = ('<p class="sub2">Sin tocar todavía: '
                     + ", ".join(f'<b title="{html.escape(c.get("descripcion", ""))}">{html.escape(_codigo(c))}</b>'
                                 for c in sin_tocar) + '.</p>')
        return f'<div class="comps">{tarjetas}</div>{resto}'

    competencias = _tarjetas_competencia((ficha or {}).get("competencias") or [])

    semanas = sorted({e.get("cuadernillo_id") for e in ejercicios if e.get("cuadernillo_id")})
    if semanas:
        enlace = f'{html.escape(raiz, quote=True)}/panel-docente/estudiante/{urllib.parse.quote(sid, safe="")}'
        fichas_semana = (f'<a href="{enlace}" '
                         f'class="{"" if semana else "puesto"}">Todo el curso</a>')
        for w in semanas:
            fichas_semana += (
                f'<a href="{enlace}?semana={urllib.parse.quote(w, safe="")}" '
                f'class="{"puesto" if semana == w else ""}">'
                f'{html.escape(w.replace("_", " "))}</a>')
        nota = ('' if not semana else
                '<span class="tenue chico">Una sola semana rara vez aporta evidencia suficiente para un nivel completo</span>')
        filtro_semana = f'<div class="semanas">{fichas_semana} {nota}</div>'
    else:
        filtro_semana = ""

    recorrido = (_desplegables(
        _grupos_por_cuadernillo(ejercicios, "cuadernillo_id", activo), activo,
        '<tr><th>Ejercicio</th><th>Estado</th><th class="num">Intentos</th>'
        '<th>Última vez</th><th>Último error</th></tr>',
        cuerpo_recorrido, resumen_recorrido)
        if ejercicios else
        '<div class="caja vacia">Todavía no ha ejecutado ninguna celda de prueba.</div>')

    cuerpo = f"""
    <a class="volver" href="{html.escape(raiz, quote=True)}/panel-docente">{_ico("arrow-left", 15)} <span>Volver al panel del curso</span></a>
    {datos_persona}
    {banda}
    <main>
      <h2>Sus cuadernillos</h2>
      {cuadernillos}
      <h2>Cómo va por competencia</h2>
      <p class="sub2">Ejercicios intentados y tasa de resolución por microcompetencia. Un <b>abandono</b> ocurre cuando se registran fallos sin validar la celda de prueba.</p>
      {filtro_semana}
      {competencias}
      {_guia_competencias((ficha or {}).get('competencias') or [])}
      <h2>Recorrido ejercicio por ejercicio</h2>
      <p class="sub2">Detalle de cada celda de prueba ejecutada, intentos y mensaje exacto del último fallo.</p>
      {recorrido}
    </main>
    """
    return _pagina(nombre + " · Ficha docente", cuerpo)


class PanelDocenteHandler(_BaseHandler):
    @web.authenticated
    async def get(self):
        datos, aviso = await _backend(f"/internal/curso/{urllib.parse.quote(CURSO, safe='')}/panel")
        self.set_header("Content-Type", "text/html; charset=utf-8")
        self.finish(_html_panel(self.settings.get("base_url", "/"), datos, aviso))


class FichaHandler(_BaseHandler):
    @web.authenticated
    async def get(self, sid):
        sid = urllib.parse.unquote(sid)
        curso = urllib.parse.quote(CURSO, safe="")
        semana = (self.get_argument("semana", "") or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", semana or "x"):
            semana = ""
        ruta = f"/internal/curso/{curso}/estudiante/{urllib.parse.quote(sid, safe='')}"
        if semana:
            ruta += "?cuadernillo=" + urllib.parse.quote(semana, safe="")
        datos, aviso = await _backend(f"/internal/curso/{curso}/panel")
        ficha, aviso2 = await _backend(ruta)
        historial, _ = _historial()
        self.set_header("Content-Type", "text/html; charset=utf-8")
        self.finish(_html_ficha(self.settings.get("base_url", "/"), sid, datos, ficha,
                                historial, aviso or aviso2, semana))


class EstudianteDetalleHandler(_BaseHandler):
    """GET /panel-docente/api/estudiante/<sid> — devuelve en JSON las métricas,
    microcompetencias, estado de cuadernillos y recorrido de ejercicios del alumno.
    Permite el despliegue interactivo en el panel sin recargar la página.
    """
    @web.authenticated
    async def get(self, sid):
        sid = urllib.parse.unquote(sid or "").strip()
        curso = urllib.parse.quote(CURSO, safe="")
        ruta = f"/internal/curso/{curso}/estudiante/{urllib.parse.quote(sid, safe='')}"
        ficha, aviso = await _backend(ruta)
        historial, _ = _historial()
        _, notas = _libro()
        entregas_disco = _entregas()
        publicados, _ = _publicados()

        todas_tareas = sorted(set(publicados.keys()) | {t for (a, t) in notas if a == sid}
                              | {e["tarea"] for e in entregas_disco if e["alumno"] == sid})
        cuadernillos_lista = []
        for t in todas_tareas:
            traido = (historial or {}).get(t, {}).get("traido", {}).get(sid, "")
            entregado = (historial or {}).get(t, {}).get("entregado", {}).get(sid, "")
            nota = notas.get((sid, t))
            recogida = next((e for e in entregas_disco if e["alumno"] == sid and e["tarea"] == t), None)
            cuadernillos_lista.append({
                "tarea": t,
                "titulo": _titulo(t),
                "traido": bool(traido),
                "traido_hace": _hace(_epoch_exchange(traido)) if traido else None,
                "entregado": bool(entregado),
                "entregado_hace": _hace(_epoch_exchange(entregado)) if entregado else None,
                "nota_obtenida": nota[0] if nota else None,
                "nota_maxima": nota[1] if nota else None,
                "calificada": bool(recogida["calificada"][0] if recogida else (nota is not None)),
                "reentregada": bool(recogida["calificada"][1] if recogida else False),
            })

        ejercicios_formateados = []
        for e in (ficha or {}).get("ejercicios", []):
            ejercicios_formateados.append({
                "exercise_id": e.get("exercise_id", ""),
                "cuadernillo_id": e.get("cuadernillo_id", ""),
                "cuadernillo_titulo": _titulo(e.get("cuadernillo_id", "")),
                "resuelto": bool(e.get("resuelto")),
                "a_medias": bool(e.get("a_medias")),
                "solo_ejecuto_vacio": bool(e.get("solo_ejecuto_vacio")),
                "intentos": e.get("intentos", 0),
                "ultimo_intento_hace": _hace(_epoch_iso(e.get("ultimo_intento"))),
                "ultimo_error": e.get("ultimo_error", ""),
                "ultimo_mensaje": e.get("ultimo_mensaje", ""),
            })

        self.set_header("Content-Type", "application/json; charset=utf-8")
        self.finish(json.dumps({
            "student_id": sid,
            "competencias": (ficha or {}).get("competencias", []),
            "ejercicios": ejercicios_formateados,
            "cuadernillos": cuadernillos_lista,
            "aviso": aviso,
        }, ensure_ascii=False))


class CorteHandler(_BaseHandler):
    """POST: congela el nivel del grupo tal y como está hoy.

    Es el primer POST de este panel, que hasta ahora solo leía. La protección
    es la misma que usa admin_bridge: @web.authenticated exige sesión, y el
    XSRF lo comprueba la clase base de Jupyter con la cabecera X-XSRFToken que
    manda el navegador. El token NO vale en el cuerpo: Jupyter mira la query y
    las cabeceras, nunca el JSON, y responde un 403 sin explicación.
    """

    @web.authenticated
    async def post(self):
        try:
            cuerpo = json.loads(self.request.body.decode("utf-8") or "{}")
        except ValueError:
            self.set_status(400)
            self.finish(json.dumps({"error": "no se entendió la petición"}))
            return
        # Un JSON válido que no sea un objeto (una lista, un número) reventaba
        # aquí con AttributeError y Tornado lo servía como un 500 con traza en
        # el log. Un error del cliente no debe leerse como un fallo del
        # servidor. Mismo criterio que metrics_bridge.py.
        if not isinstance(cuerpo, dict):
            self.set_status(400)
            self.finish(json.dumps({"error": "no se entendió la petición"}))
            return
        etiqueta = (cuerpo.get("etiqueta") or "").strip()
        if not etiqueta:
            self.set_status(400)
            self.finish(json.dumps({"error": "ponle un nombre al corte"},
                                   ensure_ascii=False))
            return

        curso = urllib.parse.quote(CURSO, safe="")
        datos, aviso = await _backend_post(f"/internal/curso/{curso}/corte",
                                           {"etiqueta": etiqueta})
        self.set_header("Content-Type", "application/json; charset=utf-8")
        if datos is None:
            self.set_status(502)
            self.finish(json.dumps({"error": aviso}, ensure_ascii=False))
            return
        self.finish(json.dumps(datos, ensure_ascii=False))


def load_jupyter_server_extension(nbapp):
    if getattr(nbapp, "log", None) is not None:
        globals()["log"] = nbapp.log
    if os.environ.get("ALUMNO_ROL", "estudiante") != "instructor":
        return
    raiz = nbapp.web_app.settings.get("base_url", "/").rstrip("/")
    nbapp.web_app.add_handlers(".*$", [
        (raiz + "/panel-docente", PanelDocenteHandler),
        (raiz + r"/panel-docente/estudiante/([^/]+)", FichaHandler),
        (raiz + r"/panel-docente/api/estudiante/([^/]+)", EstudianteDetalleHandler),
        (raiz + "/panel-docente/corte", CorteHandler),
    ])
    log.info("[panel_docente_bridge] listo: panel del curso en %s/panel-docente",
             raiz)


def _load_jupyter_server_extension(server_app):
    load_jupyter_server_extension(server_app)
