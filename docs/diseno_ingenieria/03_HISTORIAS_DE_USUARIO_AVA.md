# Historias de Usuario y Gestión Ágil Scrum del AVA (Curso 41333)

**Proyecto:** Ambiente Virtual de Aprendizaje (AVA) sobre Moodle-UIS para *41333 — Algoritmos y Programación* (Ingeniería en Inteligencia Artificial, EISI — UIS).  
**Marco metodológico:** Scrum en **5 Sprints quincenales** (Semanas 1–11 del cronograma oficial `pg1435 §5.1`, cubriendo desde Fase 1 hasta el Hito F3: AVA funcional verificado de extremo a extremo).  
**Microcompetencias en alcance automático:** `mCC87` (`I3`), `mCP17` (`I1`), `mCC103` (`I4`) (`mCP88`/`I7` excluida en `migracion_v7.sql` por validez de constructo).

---

## 1. Mapa de Épicas, Sprints y Trazabilidad de Requerimientos

### 1.1 Distribución en 6 Épicas y 5 Sprints Quincenales

| Épica | Nombre de la Épica | Brechas cerradas | Historias de Usuario | Sprints |
|---|---|---|---|---|
| **`EP-01`** | Interoperabilidad LTI y Entorno Jupyter | `B1` | `HU-01`, `HU-02` | Sprint 1 (Sem. 1–2) |
| **`EP-02`** | Autoría, Distribución y Autocalificación | `B3` | `HU-07`, `HU-10`, `HU-11`, `HU-12`, `HU-16` | Sprints 2–4 (Sem. 3–8) |
| **`EP-03`** | Motor Pedagógico ABP, Pseudocódigo y Gamificación | `B2`, `B6` | `HU-03`, `HU-04`, `HU-05` | Sprints 2–3 (Sem. 3–6) |
| **`EP-04`** | Tutor IA Socrático | `B4` | `HU-06` | Sprint 4 (Sem. 7–8) |
| **`EP-05`** | Telemetría y Analítica de las 3 Microcompetencias | `B5`, `B6` | `HU-08`, `HU-09`, `HU-13`, `HU-14`, `HU-15` | Sprints 3–5 (Sem. 5–11) |
| **`EP-06`** | Despliegue Portátil y Seguridad Ley 1581/2012 | `B1`, `B3`, `B4`, `B5` | `HU-17`, `HU-18` | Sprint 1 y Sprint 5 (Sem. 1–2, 9–11) |

```mermaid
flowchart LR
    S1["Sprint 1 (Sem 1-2): EP-01 + EP-06 base (HU-01, HU-02, HU-18)"]
    S2["Sprint 2 (Sem 3-4): EP-02 + EP-03 base (HU-03, HU-10, HU-11)"]
    S3["Sprint 3 (Sem 5-6): EP-03 + EP-02 + EP-05 (HU-04, HU-05, HU-07, HU-08)"]
    S4["Sprint 4 (Sem 7-8): EP-04 + EP-02 (HU-06, HU-12, HU-16)"]
    S5["Sprint 5 (Sem 9-11): EP-05 + EP-06 cierre Hito F3 (HU-09, HU-13, HU-14, HU-15, HU-17)"]
    S1 --> S2 --> S3 --> S4 --> S5
```

### 1.2 Catálogo de Requerimientos Vinculados (`RF-01..14`, `RNF-01..10`, `RC-01..07`)

| Código | Tipo | Síntesis del requerimiento | HUs vinculadas |
|---|---|---|---|
| `RF-01` | Funcional | Autenticación SSO vía LTI 1.1 desde Moodle-UIS con asignación automática de rol y curso. | `HU-01` |
| `RF-02` | Funcional | Provisión de contenedor aislado y volumen persistente individual por usuario. | `HU-01`, `HU-02` |
| `RF-03` | Funcional | Compilación declarativa de cuadernillos y validación automatizada (`solución pasa / plantilla falla`). | `HU-10` |
| `RF-04` | Funcional | Publicación con ventana horaria, entrega incremental (`_v2`), respaldo previo y borrado seguro. | `HU-07`, `HU-11`, `HU-16` |
| `RF-05` | Funcional | Intérprete de pseudocódigo UIS con errores `PS01–PS14`, trazador de memoria, SVG y traductor a Python. | `HU-03` |
| `RF-06` | Funcional | Práctica ABP con quices, XP, insignias, 3 pistas, validación `revisar` (SHA-256) y `sin_usar` (AST). | `HU-04`, `HU-05` |
| `RF-07` | Funcional | Entrega y reentrega HTTP vía `nbexchange` con confirmación inmediata y recolección (incl. tardías). | `HU-07`, `HU-12` |
| `RF-08` | Funcional | Autocalificación con pruebas ocultas y registro automático de notas en PostgreSQL y paneles AVA. | `HU-12` |
| `RF-09` | Funcional | Monitoreo docente del ciclo semanal, dificultad, errores frecuentes y alumnos en riesgo en `/panel-docente`. | `HU-13` |
| `RF-10` | Funcional | Tutor IA Socrático en 5 pasos con bloqueo de `test_`/`assert`, cuota por cuadernillo y memoria de hilo. | `HU-06` |
| `RF-11` | Funcional | Micro-valoración estudiantil de 30 s (`rating`, `tiempo`, `freno`, comentario) y análisis docente de frenos. | `HU-09`, `HU-14` |
| `RF-12` | Funcional | Panel del estudiante (`/panel`) con cuadernillos, entregas, notas, feedback HTML y avance en competencias. | `HU-08` |
| `RF-13` | Funcional | Ficha individual por estudiante y cálculo de niveles `N1/N2/N3` en `mCC87`, `mCP17` y `mCC103`. | `HU-13`, `HU-14`, `HU-15` |
| `RF-14` | Funcional | Carga de mapeo ejercicio→competencia por `JOIN` retroactivo y congelación de cortes `pre`/`post`. | `HU-15` |
| `RNF-01` | No Funcional | Usabilidad sin fricción: ingreso sin cuentas adicionales y guía operativa embebida en `formgrader`. | `HU-01`, `HU-16` |
| `RNF-02` | No Funcional | Persistencia durable del trabajo estudiantil ante contenedores desechables y apagado por inactividad (`idle-culler`). | `HU-02` |
| `RNF-03` | No Funcional | Disponibilidad y latencia controlada del Tutor IA mediante pool concurrente y failover 500 ms en Gemini. | `HU-06` |
| `RNF-04` | No Funcional | Aislamiento de recursos de cómputo por contenedor (`MEM_LIMIT_ALUMNO=768M`, `INSTRUCTOR=1536M`, timeouts). | `HU-02`, `HU-18` |
| `RNF-05` | No Funcional | Segmentación de redes Docker (`backend_db_net internal: true`), sin puertos internos expuestos al host. | `HU-17`, `HU-18` |
| `RNF-06` | No Funcional | Autenticación interna con tokens HMAC-SHA256 verificados en tiempo constante e identidad inyectada en servidor. | `HU-18` |
| `RNF-07` | No Funcional | Segregación estricta de imágenes (`Dockerfile` vs `Dockerfile.docente`), volúmenes y cambio de rol seguro. | `HU-18` |
| `RNF-08` | No Funcional | Compatibilidad con Moodle-UIS (`CSP frame-ancestors`, cookies `SameSite=None; Secure`, ventana nueva, NTP ±30 s). | `HU-01` |
| `RNF-09` | No Funcional | Protección de datos personales (Ley 1581/2012), custodia en PostgreSQL local y barreras de privacidad en LLM. | `HU-06`, `HU-18` |
| `RNF-10` | No Funcional | Portabilidad operativa e instalación/diagnóstico idempotente en un comando (dominio público o túnel Tailscale). | `HU-17` |
| `RC-01` | Complementario | Carga cognitiva ABP acotada (~35 min por cuadernillo) verificada en tiempo de compilación. | `HU-04` |
| `RC-02` | Complementario | Regla pedagógica socrática: prohibición estricta de entregar código completo y tope de 5 preguntas por cuadernillo. | `HU-06` |
| `RC-03` | Complementario | Transición progresiva pseudocódigo UIS → Python alineada con el syllabus de algoritmia. | `HU-03` |
| `RC-04` | Complementario | Desacoplamiento total entre gamificación formativa (XP, insignias, pistas) y calificación sumativa. | `HU-04` |
| `RC-05` | Complementario | Validez de constructo en `mCC87`, `mCP17`, `mCC103` (`MinimoEvidencia=3`, filtro stub, `mCP88` fuera de alcance). | `HU-08`, `HU-13`, `HU-15` |
| `RC-06` | Complementario | Transparencia diagnóstica distinguiendo nota `nbgrader`, nota provisional y estado «sin evidencia suficiente». | `HU-08`, `HU-13` |
| `RC-07` | Complementario | Gobernanza del gradebook en experimento controlado: persistencia LTI lista sin sobrescribir libro compartido de Moodle. | `HU-12` |

---

## 2. Catálogo Detallado de Historias de Usuario (`HU-01` a `HU-18`)

### `HU-01` — Ingreso SSO desde Moodle-UIS sin cuentas adicionales
- **Épica:** `EP-01` | **Prioridad:** Crítica | **Sprint:** Sprint 1 (Sem. 1–2)
- **Requerimientos vinculados:** `RF-01`, `RF-02`, `RNF-01`, `RNF-08`
- **Enunciado:** **Como** estudiante (o docente) matriculado en el curso `41333` en Moodle-UIS, **quiero** ingresar al AVA haciendo clic en la actividad externa sin crear contraseñas ni cuentas adicionales, **para** acceder inmediatamente a mi espacio de trabajo con mi rol institucional asignado.
- **Criterios de aceptación:**
  1. **Dado** un usuario autenticado en `lms.uis.edu.co`, **cuando** abre la actividad LTI en «Ventana nueva» (o `iframe` autorizado), **entonces** Moodle envía un `POST` firmado OAuth 1.0a HMAC-SHA1 a `/hub/lti/launch` dentro de la ventana NTP ±30 s y el Hub autentica su correo `lis_person_contact_email_primary`.
  2. **Dado** el claim `roles` del lanzamiento LTI, **cuando** contiene `instructor`, `teachingassistant` o `admin`, **entonces** el Hub asigna `admin=True`, grupo `formgrade-<curso>` y `default_url='/formgrader'`; de lo contrario asigna `nbgrader-<curso>` y `default_url='/panel'`.
  3. **Dado** que el navegador opera embebido o tras TLS, **cuando** Caddy y JupyterHub responden, **entonces** incluyen `CSP frame-ancestors 'self' https://lms.uis.edu.co`, `X-Forwarded-Proto: https` en túnel y cookies `SameSite=None; Secure`.
- **Implementación real verificada en AVA (`graphify`):**
  - `hub_config/jupyterhub_config.py:83-135` (`LTIRoleAuthenticator.authenticate`, detección de `es_instructor`, asignación de grupos)
  - `hub_config/jupyterhub_config.py:172-183` (`LTI11Authenticator.consumers`, `username_key = 'lis_person_contact_email_primary'`, `enable_auth_state = True`)
  - `hub_config/jupyterhub_config.py:232-264,268-330,409-424` (`_registrar_ingreso`, `auth_state_a_env`, `default_url`)
  - `hub_config/jupyterhub_config.py:449-465` (`tornado_settings['cookie_options'] = {'SameSite': 'None', 'Secure': True}`)
  - `Caddyfile:11-16` y `servidor/Caddyfile.tunel:15-22`

---

### `HU-02` — Persistencia segura del trabajo en volumen propio entre sesiones
- **Épica:** `EP-01` | **Prioridad:** Crítica | **Sprint:** Sprint 1 (Sem. 1–2)
- **Requerimientos vinculados:** `RF-02`, `RNF-02`, `RNF-04`
- **Enunciado:** **Como** estudiante del AVA, **quiero** que mis cuadernillos modificados y archivos locales se guarden en un volumen propio persistente aunque mi contenedor se apague por inactividad o se recree al actualizar el sistema, **para** no perder nunca mi progreso entre sesiones.
- **Criterios de aceptación:**
  1. **Dado** un contenedor de estudiante en ejecución, **cuando** se apaga tras 3.600 s de inactividad (`idle-culler`) o se destruye (`remove = True`), **entonces** Docker elimina el contenedor efímero pero conserva íntegro el volumen `ava-trabajo-{username}` montado en `/home/jovyan/work`.
  2. **Dado** que un estudiante ejecuta un bucle infinito en Python, **cuando** el consumo de RAM alcanza `MEM_LIMIT_ALUMNO` (`768M`), **entonces** el límite de contenedor contiene la falla en su sesión sin afectar a los demás estudiantes ni a los servicios centrales.
- **Implementación real verificada en AVA (`graphify`):**
  - `hub_config/jupyterhub_config.py:71` (`c.DockerSpawner.remove = True`)
  - `hub_config/jupyterhub_config.py:347-360` (`volumen_trabajo = {'ava-trabajo-{username}': '/home/jovyan/work'}`)
  - `hub_config/jupyterhub_config.py:379-382` (`spawner.mem_limit`, defecto `'768M'` alumno / `'1536M'` instructor)
  - `hub_config/jupyterhub_config.py:490-523` (`jupyterhub_idle_culler --timeout=3600 --cull-every=300`)

---

### `HU-03` — Ejecución de pseudocódigo UIS con errores formativos `PS01–PS14`, trazas y diagramas SVG
- **Épica:** `EP-03` | **Prioridad:** Alta | **Sprint:** Sprint 2 (Sem. 3–4)
- **Requerimientos vinculados:** `RF-05`, `RC-03`
- **Enunciado:** **Como** estudiante de primer año, **quiero** escribir, ejecutar, trazar paso a paso y visualizar en diagrama de flujo mi algoritmo en pseudocódigo UIS antes de traducirlo a Python, recibiendo mensajes claros en español cuando cometo errores, **para** comprender la lógica algorítmica sin chocar con *tracebacks* crípticos.
- **Criterios de aceptación:**
  1. **Dado** un algoritmo en pseudocódigo UIS ejecutado con `ejecutar_pseudo(codigo, entradas)`, **cuando** presenta fallos sintácticos, de tipo, asignación (`=` en vez de `<-`), bloques sin cerrar o variables vacías, **entonces** el motor no lanza un *traceback* de Python sino un objeto `Error` pedagógico del catálogo **`PS01`–`PS14`** con explicación y sugerencia de arreglo.
  2. **Dado** un pseudocódigo válido, **cuando** el estudiante invoca `trazador()`, `diagrama()` o `laboratorio()`, **entonces** visualiza sincronizados el pseudocódigo, el Python equivalente (`traducir_a_python`), el diagrama de flujo SVG con el nodo activo resaltado y la tabla de memoria paso a paso.
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/cuadernillos/motor/pseudo_uis.py:247-315` (`Error` y render `.html()`)
  - `notebook/cuadernillos/motor/pseudo_uis.py:343-956` (constructores `_ps01` a `_ps14` y red de seguridad `_err_motor`)
  - `notebook/cuadernillos/motor/pseudo_uis.py:2926` (`ejecutar_pseudo`) y `:3183` (`traducir_a_python`)
  - `notebook/cuadernillos/motor/pseudo_uis.py:3606-3775` (`diagrama`, `_html_trazador`, `trazador`, `laboratorio`)

---

### `HU-04` — Práctica ABP (~35 min) con quices, XP, insignias y 3 pistas escalonadas sin afectar la nota
- **Épica:** `EP-03` | **Prioridad:** Alta | **Sprint:** Sprint 3 (Sem. 5–6)
- **Requerimientos vinculados:** `RF-06`, `RC-01`, `RC-04`
- **Enunciado:** **Como** estudiante, **quiero** practicar en cuadernillos estructurados bajo ABP de ~35 minutos con quices interactivos, barra de XP, insignia de sesión y 3 pistas escalonadas, **para** reforzar mi aprendizaje de forma autónoma sin miedo a que equivocarme en la práctica me baje la nota sumativa.
- **Criterios de aceptación:**
  1. **Dado** un cuadernillo iniciado automáticamente por `custom.js`, **cuando** el estudiante responde un `quiz()` o completa ejercicios formativos, **entonces** `_sumar()` acumula XP una única vez por clave (reintentar nunca resta), actualiza la barra de progreso y muestra la insignia al alcanzar `meta_xp`.
  2. **Dado** un ejercicio con pistas registradas (`registrar_pistas`), **cuando** el estudiante pulsa el botón `Pista (k/3)`, **entonces** revela secuencialmente hasta 3 niveles de ayuda (de suave a directa) sin emitir telemetría punitiva ni alterar el puntaje de `nbgrader`.
  3. **Dado** el contenido del cuadernillo, **cuando** `build.py` ejecuta `estimar_tiempo.py`, **entonces** la duración declarada resulta consistente con la meta práctica (~35 min por sesión).
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/cuadernillos/motor/ava_motor.py:136-200` (`Motor`, `_sumar`, `barra`, `_refrescar_barras`)
  - `notebook/cuadernillos/motor/ava_motor.py:221-385` (`registrar_pistas`, `_boton_pista`, `quiz`, `ordenar`, `comprobar`, `pista`)
  - `notebook/cuadernillos/estimar_tiempo.py:34-114` (`PALABRAS_POR_MINUTO`, `MIN_POR_ESTRELLAS`, `estimar_nb`)
  - `notebook/custom.js:519-605` (autoarranque de la celda `ava-motor` al iniciar el kernel)

---

### `HU-05` — Validación inmediata de predicciones (`revisar` SHA-256) y restricciones algorítmicas (`sin_usar` AST)
- **Épica:** `EP-03` | **Prioridad:** Alta | **Sprint:** Sprint 3 (Sem. 5–6)
- **Requerimientos vinculados:** `RF-06`
- **Enunciado:** **Como** estudiante, **quiero** recibir verificación inmediata de mis respuestas de predicción sin que las soluciones estén legibles en el código visible del cuadernillo, y comprobar si mi función respeta restricciones algorítmicas como no usar `for` o recursión, **para** desarrollar rigor en la técnica solicitada.
- **Criterios de aceptación:**
  1. **Dado** un ejercicio de predicción con diccionario de respuestas, **cuando** se ejecuta `revisar(ejercicio, respuestas, esperado)`, **entonces** compara el hash `SHA-256` truncado a 16 caracteres con sal `(ejercicio, llave)` en `huella()` e indica exactamente qué llaves fallaron con su pista, sin exponer los valores esperados en el notebook.
  2. **Dado** un ejercicio con restricción algorítmica, **cuando** se ejecuta `sin_usar(funcion, *prohibido)`, **entonces** inspecciona el AST real de la función y sus auxiliares en memoria (`_definiciones_de`, `_con_auxiliares`) rechazando con `AssertionError` si detecta `for`, comprensiones `[... for ...]`, `while`, recursión o funciones prohibidas (ignorando comentarios y cadenas).
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/cuadernillos/motor/ava_motor.py:452-488` (`huella`, `revisar`)
  - `notebook/cuadernillos/motor/ava_motor.py:502-657` (`sin_usar`, `_definiciones_de`, `_con_auxiliares`)
  - `notebook/cuadernillos/constructor.py:50-72` (`huella` en construcción de cuadernillos)

---

### `HU-06` — Consulta al Tutor IA Socrático con guía en 5 pasos sin recibir código resuelto
- **Épica:** `EP-04` | **Prioridad:** Alta | **Sprint:** Sprint 4 (Sem. 7–8)
- **Requerimientos vinculados:** `RF-10`, `RNF-03`, `RNF-09`, `RC-02`
- **Enunciado:** **Como** estudiante bloqueado en un ejercicio, **quiero** consultar al Tutor IA flotante dentro del cuadernillo para recibir orientación socrática sobre mi código y el enunciado sin que me entregue la solución ni los casos ocultos, **para** destrabar mi razonamiento sin sustituir mi aprendizaje.
- **Criterios de aceptación:**
  1. **Dado** el widget 🤖 abierto en una celda de solución, **cuando** `tutor_ia.js` recolecta el contexto, **entonces** bloquea explícitamente cualquier celda con `grade === true`, `grade_id` que inicie por `test_`, `INICIO PRUEBAS OCULTAS` o `assert `, evitando fuga de pruebas ocultas.
  2. **Dado** un envío válido al endpoint `POST /tutor-ia/preguntar`, **cuando** `tutor_bridge.py` verifica cuota (`TUTOR_MAX_PREGUNTAS = 5` por `CUADERNILLO_CODIGO`) y consulta `POST /api/exercise/tutorIA`, **entonces** `BuildTutorPrompt` aplica el bucle socrático en 5 pasos con prohibición absoluta de entregar código completo/parcial; el bloque de estado final se recorta antes de llegar al navegador y solo se descuenta el turno si Gemini responde con éxito.
  3. **Dado** un error transitorio `503`/`429` en el modelo primario (`gemini-3.5-flash`), **cuando** `ConnecGeminiApi` detecta congestión, **entonces** espera 500 ms y conmuta automáticamente al modelo alterno (`gemini-3.5-flash-lite`).
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/tutor_ia.js:120-150,265-315` (`contexto_del_ejercicio` con cinturón anti-`assert`, `enviar_pregunta`)
  - `notebook/tutor_bridge.py:57,116-207,272-389` (`_Estado` cuota 5 preguntas, `_quitar_bloque_estado`, `TutorPreguntaHandler.post`)
  - `backend/internal/handler/tutorHub.go:13` (`ChatHandler`)
  - `backend/pkg/tutor/prompt.go:5-107` (`tutorPromptTemplate` regla absoluta y bucle de 5 pasos, `BuildTutorPrompt`)
  - `backend/pkg/tutor/connectionGeminiApi.go:29-128` (`modeloTutor`, `modeloAlterno`, `esTransitorio`, `ConnecGeminiApi`)

---

### `HU-07` — Entrega y reentrega de cuadernillos con confirmación inmediata
- **Épica:** `EP-02` | **Prioridad:** Crítica | **Sprint:** Sprint 3 (Sem. 5–6)
- **Requerimientos vinculados:** `RF-04`, `RF-07`
- **Enunciado:** **Como** estudiante, **quiero** guardar y entregar mi cuadernillo con un solo botón dentro del propio notebook, y poder reentregar si lo corrijo antes del cierre, **para** tener certeza inmediata de que mi profesor recibió la versión más reciente.
- **Criterios de aceptación:**
  1. **Dado** un cuadernillo abierto (distinto de `inicio.ipynb`), **cuando** el estudiante pulsa **«Guardar y entregar»** en la barra superior de `custom.js`, **entonces** guarda el `.ipynb` en disco y envía `POST /panel/entregar` con cabecera `X-XSRFToken`.
  2. **Dado** que el archivo pertenece a los cuadernillos válidos del volumen, **cuando** `EntregarHandler.post()` invoca `nbexchange_cliente.ava.entregar()`, **entonces** sube la entrega vía HTTP a `nbexchange` bajo el `user_id` LTI, muestra *«Entregado. Tu profesor ya lo tiene.»* y cambia el botón a **«Entregar de nuevo»**.
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/custom.js:596-668` (barra superior fija y acción `Guardar y entregar` / `Entregar de nuevo`)
  - `notebook/panel_bridge.py:356-380,767-809` (`_entregar`, `EntregarHandler.post`)
  - `notebook/nbexchange_cliente/ava.py:340-362` (`entregar` hacia `nbexchange`)

---

### `HU-08` — Consulta en `/panel` de entregas, notas, feedback HTML y avance en las 3 microcompetencias
- **Épica:** `EP-05` | **Prioridad:** Alta | **Sprint:** Sprint 3 (Sem. 5–6)
- **Requerimientos vinculados:** `RF-12`, `RC-05`, `RC-06`
- **Enunciado:** **Como** estudiante, **quiero** ver en mi página principal `/panel` el estado de todos mis cuadernillos, mis entregas, mi nota oficial, el *feedback* HTML de `nbgrader` y mi avance en las 3 microcompetencias (`mCC87`, `mCP17`, `mCC103`), **para** saber exactamente qué he logrado y qué me falta mejorar.
- **Criterios de aceptación:**
  1. **Dado** el aterrizaje del estudiante en `/panel`, **cuando** `PanelHandler.get()` consulta `/api/mi-progreso` y cruza el disco e historial de `nbexchange`, **entonces** renderiza tarjetas por cuadernillo con barra de avance (`resueltos / total_ejercicios`), fecha de entrega, calificación oficial `origen == 'nbgrader'` (o «aún sin calificar» / provisional) y aviso de ejercicios a medias (`sin_validar`).
  2. **Dado** que existe retroalimentación HTML liberada por el docente, **cuando** el estudiante pulsa el enlace de corrección, **entonces** `CorreccionHandler` descarga/sirve el feedback de `nbexchange`.
  3. **Dado** que el backend tiene datos de competencias, **cuando** se renderiza el bloque «Qué has aprendido», **entonces** muestra únicamente las 3 microcompetencias en alcance (`mCC87`, `mCP17`, `mCC103`) con su descripción alineada y sin fallar el acceso al cuadernillo si el backend de analítica no responde.
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/panel_bridge.py:394-605,644-843` (`_tarjeta`, `_html`, `fichas`, `PanelHandler`, `CorreccionHandler`)
  - `backend/internal/repository/progresoRepository.go:43-140` (`PorCuadernillo`, `PorCompetencia`)
  - `backend/internal/handler/progresoHandler.go` (`GET /api/mi-progreso`)

---

### `HU-09` — Micro-valoración de 30 s por cuadernillo (aprendizaje, tiempo, freno y comentario, incluso sin entrega)
- **Épica:** `EP-05` | **Prioridad:** Media | **Sprint:** Sprint 5 (Sem. 9–11)
- **Requerimientos vinculados:** `RF-11`
- **Enunciado:** **Como** estudiante, **quiero** responder en menos de 30 segundos una micro-valoración por cuadernillo indicando cuánto siento que aprendí, cuánto tiempo real le dediqué, qué me frenó y un comentario opcional —incluso si no logré entregarlo—, **para** que el docente conozca mis dificultades reales más allá de la nota.
- **Criterios de aceptación:**
  1. **Dado** un cuadernillo en `/panel` (entregado o sin entregar), **cuando** el estudiante abre `GET /panel/valorar/<codigo>`, **entonces** ve el formulario sin JavaScript con estrellas `1–5` (obligatorio), `tiempo` (`1–4`), `freno` en lista cerrada (`enunciado`, `concepto`, `sintaxis`, `error`, `tiempo`, `nada`) y `comment` (hasta 1.000 caracteres), precargando su valoración previa si existe.
  2. **Dado** un `POST` válido con token `_xsrf` en cuerpo/cabecera, **cuando** `ValorarHandler.post()` sella `submitted_at` y `entregado` en el servidor del alumno y envía el evento vía `metrics_bridge`, **entonces** `CuadernilloRatingHandler` valida rangos, aplica la identidad del token HMAC y ejecuta un `UPSERT` sobre `(course_id, cuadernillo_id, student_id)` en `cuadernillo_ratings`.
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/panel_bridge.py:612-642,845-1005` (`_html_valorar`, `ValorarHandler.check_xsrf_cookie`, `ValorarHandler.get/post`, `_enviar_valoracion`)
  - `backend/internal/handler/cuadernilloRatingHandler.go:22-105` (`CreateCuadernilloHandler`, `frenoValido`)
  - `backend/internal/repository/cuadernilloRatingRepository.go:17-52` (`CreateCuadernilloRepository` con `ON CONFLICT DO UPDATE`)
  - `database/schema_v2.sql:65-86` (`cuadernillo_ratings`)

---

### `HU-10` — Compilación declarativa y verificación automática de cuadernillos (`solución pasa / plantilla falla`)
- **Épica:** `EP-02` | **Prioridad:** Crítica | **Sprint:** Sprint 2 (Sem. 3–4)
- **Requerimientos vinculados:** `RF-03`
- **Enunciado:** **Como** docente autor de contenidos, **quiero** definir cada semana mediante un generador Python declarativo y verificar automáticamente antes de publicar que todas las celdas de teoría corren, las soluciones aprueban las pruebas y ninguna plantilla vacía aprueba por error, **para** garantizar la calidad técnica y pedagógica de cada cuadernillo.
- **Criterios de aceptación:**
  1. **Dado** un módulo `semana_NN/generador.py` construido sobre `Cuadernillo`, **cuando** ejecuto `python3 notebook/cuadernillos/build.py`, **entonces** genera `notebook_semana/semana_NN/cuadernillo.ipynb` con el motor incrustado (`_incrustar`), actualiza `competencias.json` y verifica consistencia de puntos en portada, duración estimada, `metadata.tutor_ia` y pares `ejercicio_N` / `test_ejercicio_N`.
  2. **Dado** el `.ipynb` compilado, **cuando** ejecuto `python3 notebook/cuadernillos/verificar.py`, **entonces** ejecuta todas las celdas secuencialmente comprobando que la solución aprueba todas las pruebas (incluidas pruebas ocultas) y que toda plantilla vacía falla antes de completar la solución.
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/cuadernillos/constructor.py:90-154,306-645` (`_incrustar`, `Cuadernillo`, `.ejercicio()`, `.a_dict()`, `.escribir()`)
  - `notebook/cuadernillos/build.py:149-245` (`validar` y `main`)
  - `notebook/cuadernillos/verificar.py:102-206` (`verificar`: ejecución secuencial de celdas, `solución pasa / plantilla falla`)

---

### `HU-11` — Publicación con ventana horaria y actualización de versiones (`_v2`) sin pisar trabajo del alumno
- **Épica:** `EP-02` | **Prioridad:** Crítica | **Sprint:** Sprint 2 (Sem. 3–4)
- **Requerimientos vinculados:** `RF-04`
- **Enunciado:** **Como** docente, **quiero** publicar un cuadernillo con ventana horaria (`abre`/`cierra`) y poder republicar correcciones posteriores sin sobrescribir ni borrar el código que el estudiante ya escribió en su volumen, **para** corregir erratas en vivo sin causar pérdida de trabajo.
- **Criterios de aceptación:**
  1. **Dado** un cuadernillo generado en `release/<tarea>`, **cuando** el docente ejecuta `publicar-cuadernillo <tarea> [<abre_iso> <cierra_iso>] [--sin-activar]`, **entonces** valida las fechas ISO 8601 (`cierra > abre`), registra `ava_publicacion.json` con el hash SHA del contenido y libera la actividad en `nbexchange`.
  2. **Dado** un estudiante que ya tiene `semana_NN.ipynb` en `/home/jovyan/work`, **cuando** `entregar-cuadernillo` detecta una versión publicada nueva cuyo hash difiere del registrado en `.ava_versiones.json`, **entonces** `_archivo_vigente()` entrega la actualización al lado como `semana_NN_v2.ipynb` (o `_v{N+1}`) sin pisar nunca el archivo existente.
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/publicar_cuadernillo.py:45-135` (`_fecha`, `main` con `ava_publicacion.json` y `ava.liberar`)
  - `notebook/entregar_cuadernillo.py:223-283,433-512` (`_sha`, `versiones_en_disco`, `_archivo_vigente`, `main`)

---

### `HU-12` — Recolección (incl. tardías), autocalificación con pruebas ocultas y publicación automática de notas en paneles
- **Épica:** `EP-02` | **Prioridad:** Crítica | **Sprint:** Sprint 4 (Sem. 7–8)
- **Requerimientos vinculados:** `RF-07`, `RF-08`, `RC-07`
- **Enunciado:** **Como** docente, **quiero** recolectar todas las entregas (incluyendo entregas tardías con aviso explícito), ejecutar `Autograde` con las pruebas ocultas de `nbgrader` y que las notas queden publicadas automáticamente en los paneles del AVA sin alterar el libro compartido de Moodle, **para** agilizar la calificación y respetar la convivencia entre grupo experimental y grupo control.
- **Criterios de aceptación:**
  1. **Dado** un conjunto de envíos en `nbexchange`, **cuando** el docente ejecuta `Collect` en `formgrader`, **entonces** `ExchangeCollect.do_collect()` recolecta también las entregas posteriores a `duedate` (salvo que `before_duedate` sea `True`) registrando explícitamente la lista de entregas tardías.
  2. **Dado** que el docente pulsa **Autograde** en `formgrader`, **cuando** `nbgrader` termina con `success: true`, **entonces** el gancho de `admin_bridge.py` dispara en segundo plano `registrar_notas.registrar()`, enviando `POST /internal/notas` con `origen: 'nbgrader'` e insertando/actualizando (`UPSERT`) en `cuadernillo_notas` sin sobrescribir `enviado_a_moodle_en` y sin enviar `replaceResult` al gradebook de Moodle.
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/nbexchange_cliente/collect.py:51-115` (`ExchangeCollect.do_collect`, manejo de entregas `tardias`)
  - `notebook/admin_bridge.py:78-162` (`NotasHandler`, `_subir_notas_en_segundo_plano`, `_enganchar_autograde`)
  - `notebook/registrar_notas.py:80-140` (`registrar` hacia `POST /internal/notas`)
  - `backend/internal/repository/notasRepository.go:26-55` (`GuardarLote` con `ON CONFLICT DO UPDATE` preservando `enviado_a_moodle_en`)
  - `database/schema_v2.sql:139-156` (`cuadernillo_notas`)

---

### `HU-13` — Monitoreo en `/panel-docente` del curso y niveles diagnósticos `N1/N2/N3` en `mCC87`, `mCP17` y `mCC103`
- **Épica:** `EP-05` | **Prioridad:** Alta | **Sprint:** Sprint 5 (Sem. 9–11)
- **Requerimientos vinculados:** `RF-09`, `RF-13`, `RC-05`, `RC-06`
- **Enunciado:** **Como** docente, **quiero** visualizar en `/panel-docente` el estado del ciclo de cada cuadernillo, los ejercicios con mayor dificultad y malentendidos, los estudiantes en riesgo y la distribución de niveles `N1/N2/N3` en las 3 microcompetencias (`mCC87`, `mCP17`, `mCC103`), **para** intervenir pedagógicamente a tiempo en clase.
- **Criterios de aceptación:**
  1. **Dado** un docente autenticado en `/panel-docente`, **cuando** `PanelDocenteHandler.get()` consulta `GET /internal/curso/:curso/panel` y cruza `nbexchange` + `gradebook.db`, **entonces** muestra ciclo semanal, entregas pendientes de recoger/calificar, errores comunes (`Malentendidos`), alumnos en riesgo, salud de mapeo y gráficos SVG de niveles por competencia.
  2. **Dado** el cálculo de nivel diagnóstico en `NivelCompetencia()`, **cuando** un estudiante tiene `Vistos < 3` (`MinimoEvidencia = 3`), **entonces** retorna `nil` (*«sin evidencia suficiente»*, nunca `N1`); con `Vistos >= 3`, asigna **`N3`** si `cobertura >= 0.80`, `costo < 2.0` y `abandonos < 3`, **`N2`** si `cobertura >= 0.40` explicando el motivo específico, y **`N1`** si `cobertura < 0.40`, filtrando intentos de plantilla vacía (`NotImplementedError` sin otros errores y sin aprobar).
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/panel_docente_bridge.py:307-398,465-705,731-1350,2462-2468` (`_ciclo`, `_grafico_niveles`, secciones del panel, `PanelDocenteHandler`)
  - `backend/internal/service/nivelCompetencia.go:18-104` (`MinimoEvidencia`, `CoberturaN3`, `CoberturaN2`, `CostoN3`, `AbandonosN3`, `NivelCompetencia`)
  - `backend/internal/repository/panelDocenteRepository.go:31-425` (`PorCuadernillo`, `PorEjercicio`, `PorCompetencia`, `Malentendidos`, `EnRiesgo`, `Salud`)

---

### `HU-14` — Consulta de ficha individual por estudiante y análisis de frenos reportados
- **Épica:** `EP-05` | **Prioridad:** Alta | **Sprint:** Sprint 5 (Sem. 9–11)
- **Requerimientos vinculados:** `RF-11`, `RF-13`
- **Enunciado:** **Como** docente, **quiero** abrir la ficha individual de cualquier estudiante y revisar su recorrido ejercicio por ejercicio, su filtro por semana, sus niveles por microcompetencia y los frenos agregados reportados en las valoraciones, **para** ofrecer tutoría personalizada basada en evidencia.
- **Criterios de aceptación:**
  1. **Dado** un clic sobre un estudiante en `/panel-docente`, **cuando** `EstudianteDetalleHandler.get()` consulta `GET /internal/curso/:curso/estudiante/:e` (con parámetro opcional `?cuadernillo=semana_NN`), **entonces** muestra correo, ingresos, disponibilidad LTI de devolución de nota, tarjetas de competencia con nivel `N1/N2/N3` + motivo, estado de cuadernillos y recorrido por ejercicio (`resuelto`, `solo ejecutó la celda vacía`, `a medias`, `atascado`).
  2. **Dado** el bloque de valoraciones en el panel del curso, **cuando** los estudiantes han reportado frenos (`enunciado`, `concepto`, `sintaxis`, `error`, `tiempo`, `nada`), **entonces** `PorFreno` y `PorComentario` consolidan frecuencias y comentarios por cuadernillo.
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/panel_docente_bridge.py:805-875,2276-2460,2489-2550` (`_html_ficha`, `_tarjetas_competencia`, `EstudianteDetalleHandler`)
  - `backend/internal/repository/estudiantesRepository.go:249-520` (`Ficha`, `Competencias`, `sqlCompetencias`)
  - `backend/internal/repository/panelDocenteRepository.go:359-413` (`PorValoracion`, `PorFreno`, `PorComentario`)

---

### `HU-15` — Etiquetado retroactivo por `JOIN` de microcompetencias y congelación de cortes `pre`/`post`
- **Épica:** `EP-05` | **Prioridad:** Alta | **Sprint:** Sprint 5 (Sem. 9–11)
- **Requerimientos vinculados:** `RF-13`, `RF-14`, `RC-05`
- **Enunciado:** **Como** docente investigador, **quiero** cargar o corregir el mapeo ejercicio→microcompetencia sin alterar intentos ya guardados y congelar cortes etiquetados (`pre`, `post`) con sus señales y umbrales, **para** reclasificar el histórico por `JOIN` y sustentar comparaciones longitudinales reproducibles.
- **Criterios de aceptación:**
  1. **Dado** `competencias.json` actualizado tras `build.py`, **cuando** el docente ejecuta `cargar-competencias` (`POST /internal/competencias`), **entonces** `CompetenciasRepository.Reemplazar()` actualiza `ejercicio_competencias` aplicando el trigger `tope_competencias_por_ejercicio` (máximo 2 competencias por ejercicio) y todo el histórico en `exercise_attempts` se reclasifica automáticamente al consultar por `JOIN`.
  2. **Dado** un docente que pulsa «congelar corte» en `/panel-docente` con una etiqueta (`pre`, `post`), **cuando** `CorteHandler.post()` invoca `POST /internal/curso/:curso/corte`, **entonces** `EstudiantesRepository.GuardarCorte()` persiste en una transacción dentro de `corte_competencia` el nivel (`NULL` o `1–3`), las señales (`vistos`, `resueltos`, `intentos`, `fallos`, `abandonos`) y los umbrales JSONB utilizados, sobrescribiendo idempotente si la etiqueta se repite.
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/cargar_competencias.py:34-68` (`main` -> `POST /internal/competencias`)
  - `backend/internal/repository/competenciasRepository.go:23-66` (`Reemplazar`)
  - `database/migracion_v5.sql:40-70,155-200` (`en_alcance`, `tope_competencias_por_ejercicio`, `corte_competencia`) y `database/migracion_v7.sql:1-31` (`I7`/`mCP88` a `FALSE`)
  - `backend/internal/repository/estudiantesRepository.go:526-600` (`FilaCorte`, `GuardarCorte`)
  - `notebook/panel_docente_bridge.py:2551-2594` (`CorteHandler.post`)

---

### `HU-16` — Guía operativa embebida en `formgrader` y respaldo automático previo a borrado
- **Épica:** `EP-02` | **Prioridad:** Media | **Sprint:** Sprint 4 (Sem. 7–8)
- **Requerimientos vinculados:** `RNF-01`, `RF-04`
- **Enunciado:** **Como** docente, **quiero** contar dentro de `formgrader` con una guía operativa plegable de los pasos (`Generate` → `Release` → `Collect` → `Autograde`), botón de subida manual de notas y eliminación segura con doble confirmación y respaldo automático, **para** operar el curso sin memorizar comandos de consola ni borrar entregas por accidente.
- **Criterios de aceptación:**
  1. **Dado** cualquier vista de `formgrader`, **cuando** carga la interfaz, **entonces** `formgrader_ayuda.js` inyecta el panel colapsable AVA con enlace directo a `/panel-docente`, selector de actividades calificadas para `POST /ava-admin/registrar-notas` y advertencias sobre acciones críticas.
  2. **Dado** que el docente solicita eliminar una actividad en `formgrader` o por CLI, **cuando** la actividad está publicada o tiene envíos, **entonces** la UI exige escribir el nombre exacto de la tarea y marcar `forzar`, `BorrarHandler` valida el nombre de carpeta y `borrar_cuadernillo.borrar()` guarda respaldo fechado en `respaldos_borrados/` antes de eliminar; al sembrar con `--forzar`, `sembrar_cuadernillo` respalda en `respaldos_source/`.
- **Implementación real verificada en AVA (`graphify`):**
  - `notebook/formgrader_ayuda.js:94-407` (`crearPanel`, `cuerpo_notas`, `cuerpo_borrado`, `insertar`)
  - `notebook/admin_bridge.py:53-105,165-186` (`ActividadesHandler`, `NotasHandler`, `BorrarHandler`)
  - `notebook/borrar_cuadernillo.py:70-77,225-304` (`_nombre_valido`, `borrar` con respaldo en `respaldos_borrados/`)
  - `notebook/sembrar_cuadernillo.py:98-108` (`_respaldar`)

---

### `HU-17` — Instalación y diagnóstico en un comando en modo dominio público o túnel Tailscale Funnel
- **Épica:** `EP-06` | **Prioridad:** Alta | **Sprint:** Sprint 5 (Sem. 9–11)
- **Requerimientos vinculados:** `RNF-10`, `RNF-05`
- **Enunciado:** **Como** administrador o docente responsable del despliegue, **quiero** diagnosticar la máquina y desplegar o verificar todo el stack AVA mediante un único script idempotente, soportando tanto servidor público con dominio como equipo local detrás de NAT con Tailscale Funnel, **para** operar sin depender de ventanas de infraestructura externas.
- **Criterios de aceptación:**
  1. **Dado** un servidor Linux limpio o actualizado, **cuando** ejecuto `bash servidor/diagnostico.sh`, **entonces** evalúa RAM, disco, Docker Compose v2, `systemd` y red pública/privada sin modificar el sistema.
  2. **Dado** `.env` con o sin `AVA_DOMINIO`, **cuando** ejecuto `bash servidor/instalar.sh` (o `--verificar`), **entonces** detecta `MODO=publico` (Caddy `443` ACME) o `MODO=tunel` (Caddy `127.0.0.1:8081` + `servidor/docker-compose.tunel.yml`), construye las imágenes en orden (`Dockerfile` antes de `Dockerfile.docente`), aplica migraciones SQL idempotentes y comprueba la salud HTTP de todos los servicios.
- **Implementación real verificada en AVA (`graphify`):**
  - `servidor/diagnostico.sh:1-131` (chequeo de máquina, Docker, `systemd` y red)
  - `servidor/instalar.sh:45-95,458-687` (detección `MODO=publico`/`tunel`, `probar_http`, `esperar_http`, bucle de migraciones)
  - `Caddyfile:1-18` y `servidor/Caddyfile.tunel:1-26`

---

### `HU-18` — Aislamiento criptográfico HMAC, segregación de imágenes/redes y protección de datos Ley 1581/2012
- **Épica:** `EP-06` | **Prioridad:** Crítica | **Sprint:** Sprint 1 (Sem. 1–2) y cierre Sprint 5 (Sem. 9–11)
- **Requerimientos vinculados:** `RNF-04`, `RNF-05`, `RNF-06`, `RNF-07`, `RNF-09`
- **Enunciado:** **Como** responsable de seguridad y cumplimiento (Ley 1581/2012), **quiero** garantizar que los estudiantes no puedan suplantar identidades, acceder a plantillas con soluciones ni alcanzar directamente PostgreSQL desde sus contenedores, **para** proteger la integridad evaluativa y los datos personales del curso.
- **Criterios de aceptación:**
  1. **Dado** el stack en `docker-compose.yml`, **cuando** se levantan los servicios, **entonces** `postgres-database` reside únicamente en `backend_db_net` (`internal: true`, sin salida a internet ni acceso desde JupyterHub o contenedores de alumnos) y solo `caddy` expone puertos al exterior.
  2. **Dado** un token acuñado en `/internal/lti/mint-metrics-token`, **cuando** `api_go` recibe peticiones en `/api/*` o `/internal/*`, **entonces** `Verify()` valida la firma HMAC-SHA256 en tiempo constante (`hmac.Equal`) y `IdentidadVerificada(c)` sobrescribe `student_id` y `course_id` del cuerpo JSON con los claims del token; al docente se le entrega `rol='docente'` acotado a su curso y nunca el token maestro.
  3. **Dado** un usuario cuyo rol cambia en Moodle respecto al registrado en `usuario.admin`, **cuando** ingresa por LTI, **entonces** `LTIRoleAuthenticator` detiene y elimina el contenedor previo antes de crear el nuevo con la imagen correspondiente (`Dockerfile` sin `/opt/plantillas` ni terminales para alumno vs `Dockerfile.docente`).
- **Implementación real verificada en AVA (`graphify`):**
  - `docker-compose.yml:1-155` (redes `moodle_jupyter_net` y `backend_db_net internal: true`, servicios sin `ports`)
  - `backend/internal/auth/metricstoken.go:43-120` (`Claims`, `MintConRol`, `Verify` con `hmac.Equal`)
  - `backend/internal/middleware/metricsauth.go:29-75` (`RequireMetricsToken`, `IdentidadVerificada`)
  - `hub_config/jupyterhub_config.py:96-165,200-230,347-360` (descarte de contenedor al cambiar rol, token acotado, imágenes y volúmenes separados)

---

## 3. Verificación Cruzada de Cobertura

- **Brechas `B1`–`B6`:** 100 % cubiertas (`B1` → `HU-01, HU-02, HU-17, HU-18`; `B2` → `HU-03`; `B3` → `HU-07, HU-10, HU-11, HU-12, HU-16`; `B4` → `HU-06`; `B5` → `HU-08, HU-13, HU-14, HU-15`; `B6` → `HU-04, HU-05, HU-09`).
- **Requerimientos `RF-01..14`, `RNF-01..10`, `RC-01..07`:** 100 % trazados a historias de usuario ejecutables y verificadas en código real.
- **Sostenibilidad metodológica:** La separación en 5 Sprints quincenales alinea directamente la construcción técnica (`EP-01`..`EP-06`) con las Semanas 1–11 del Plan Oficial `pg1435` hasta el Hito F3.
