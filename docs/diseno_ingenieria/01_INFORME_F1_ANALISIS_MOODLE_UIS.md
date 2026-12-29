# Informe Técnico — Fase 1 (OE1): Análisis de Moodle-UIS (`lms.uis.edu.co`), Puntos de Extensión y Brechas del Curso 41333

**Proyecto:** Diseño, implementación y evaluación de un Ambiente Virtual de Aprendizaje (AVA) en Moodle-UIS con notebooks interactivos, autocalificación e inteligencia artificial para el curso de Algoritmos y Programación del programa de Ingeniería en Inteligencia Artificial.  
**Código institucional del plan:** `pg1435` (EISI — UIS, Modalidad Práctica en la Docencia).  
**Asignatura objetivo:** `41333 — Algoritmos y Programación` (2.º semestre, Ingeniería en Inteligencia Artificial).  
**Entregable oficial asociado:** Fase 1 / `OE1` (`A1.1`, `A1.2`, `A1.3`, `A1.4`).  
**Cursos reales de verificación en `lms.uis.edu.co`:** `28053` (`2026-1-41333-B01`) y `36074` (cohorte piloto en producción, 18 estudiantes, >124 lanzamientos LTI).

---

## 0. Contexto Curricular y Diagnóstico Estadístico Base

El curso `41333 — Algoritmos y Programación` ocupa el segundo semestre del programa de Ingeniería en Inteligencia Artificial de la Universidad Industrial de Santander (UIS). Dado que la primera cohorte del programa ingresó en `2025-2` y cursó la asignatura apenas en `2026-1`, el Plan Oficial `pg1435` dimensionó la problemática sobre **5.113 registros oficiales** suministrados por la Dirección de Admisiones y Registro Académico (DARA-UIS) para las asignaturas equivalentes de la Escuela de Ingeniería de Sistemas e Informática (EISI) entre `2015-1` y `2025-2`:

| Código | Asignatura referente (EISI) | Matriculados | Aprobados | Reprobados | % Pérdida | Promedio ($\sigma$) |
|---|---|---:|---:|---:|---:|---:|
| `22948` | Fundamentos de Programación | 2.070 | 1.909 | 161 | **7.8 %** | 3.90 (0.91) |
| `22951` | Programación Orientada a Objetos | 1.827 | 1.656 | 171 | **9.4 %** | 3.87 (0.85) |
| `22967` | Programación en la Web | 1.215 | 1.192 | 23 | **1.9 %** | 4.23 (0.60) |

El contraste empírico demuestra que la mayor dificultad se concentra en las asignaturas que exigen **abstracción algorítmica y resolución estructurada de problemas** (`7.8 %` y `9.4 %` de pérdida, con promedios cercanos al umbral de `3.0` y alta dispersión), donde la ausencia de retroalimentación formativa oportuna y de trazabilidad por microcompetencia impide detectar a tiempo en qué concepto se estanca cada estudiante.

---

## 1. Caracterización Funcional de Moodle-UIS (`lms.uis.edu.co`) Pertinente al Curso `41333` (`A1.1`)

La instancia institucional Moodle-UIS (`https://lms.uis.edu.co`) cumple con solidez la gestión administrativa del aula (matrícula automática desde DARA, control de acceso por grupos/secciones, entrega de archivos estáticos y consolidación de notas), pero presenta limitaciones estructurales frente a las exigencias pedagógicas de un curso introductorio de algoritmia y programación bajo Aprendizaje Basado en Problemas (ABP).

### 1.1 Evaluación técnica de módulos nativos de Moodle-UIS

| Módulo nativo Moodle-UIS | Capacidades observadas en `lms.uis.edu.co` | Limitaciones técnicas y pedagógicas para el curso `41333` | Impacto en las brechas |
|---|---|---|---|
| **Tarea (`mod_assign`)** | Recepción de archivos adjuntos (`.py`, `.ipynb`, `.pdf`, `.zip`), fechas de apertura/cierre, entregas tardías y rúbricas manuales en navegador. | No ejecuta código Python ni pseudocódigo UIS; carece de pruebas unitarias visibles/ocultas; exige descarga manual del docente para evaluar y no genera retroalimentación inmediata durante la práctica en clase. | Origina `B1`, `B3`, `B5` |
| **Cuestionario (`mod_quiz`)** | Preguntas cerradas (opción múltiple, emparejamiento, respuesta corta numérica/texto), bancos por categoría y calificación automática inmediata. | No ofrece un entorno de programación *literate* ni análisis estático AST de restricciones algorítmicas (`sin_usar`); no permite ejecutar trazas paso a paso de memoria ni pseudocódigo interactivo con errores formativos. | Origina `B1`, `B2`, `B3` |
| **Foro (`mod_forum`)** | Comunicación asíncrona entre docente y estudiantes; hilos de discusión moderables. | Respuesta diferida (horas o días), ineficaz frente al bloqueo sintáctico o lógico en sesiones prácticas de ~35 minutos; no conoce el código actual del estudiante ni impone esquema socrático automatizado. | Origina `B4` |
| **Libro de calificaciones (`Gradebook`)** | Consolida notas por actividad (`0.0–5.0` o puntaje), ponderaciones y exportación oficial. | Es un registro sumativo final: solo almacena el resultado numérico por columna LTI (`1` actividad = `1` columna), sin distinguir intentos previos, costo por ejercicio resuelto, errores recurrentes ni abandonos. | Origina `B5`, `B6` |
| **Marcos de competencias nativos (`Competencies`)** | Permite asociar manualmente competencias del plan a actividades completas o criterios de rúbrica y marcar cumplimiento binario/escala. | La granularidad es por **actividad completa**, no por ejercicio o celda; no distingue automáticamente entre «no intentó» (`vistos < 3`), «resolvió con alto costo de fallos» (`N2`) y «resolvió con soltura en casos límite» (`N3`); exige configuración administrativa del marco en el LMS. | Origina `B5` |
| **Insignias (`Badges`)** | Emite insignias visuales al completar actividades o alcanzar umbrales en Moodle. | Acopladas al cumplimiento de actividades sumativas del LMS; carecen de reactividad dentro del cuaderno de trabajo (barra de XP en tiempo real, pistas escalonadas sin penalización y quices de predicción inmediatos). | Origina `B6` |
| **Registros / Logs de eventos (`Logs`)** | Registra clics de navegación en Moodle (acceso a módulo, envío de archivo, visualización de recurso) con marca temporal. | No captura la interacción dentro del código: no registra `SyntaxError`, `TypeError`, `AssertionError`, `NotImplementedError` de plantillas vacías ni eventos de abandono al cerrar la pestaña tras errores sin validar (`sin_validar`). | Origina `B5` |

---

## 2. Inventario de Puntos de Extensión, Plugins y Políticas Operativas de la DSI (`A1.2`)

El análisis de puntos de extensión en `lms.uis.edu.co` y de las políticas de gobernanza de la Dirección de Servicios de Información (DSI-UIS) determinó las fronteras de interoperabilidad reales sobre las cuales debe operar el AVA.

### 2.1 Ausencia de jueces de ejecución embebidos y políticas de plugins

1. **Ausencia de *CodeRunner* y *VPL*:** Moodle-UIS no cuenta con plugins de evaluación automática de código embebidos (*CodeRunner* ni *Virtual Programming Lab*). Aun si existieran, los jueces cerrados de tipo caja negra evalúan únicamente entradas/salidas por función o script, sin soportar programación *literate* (prosa + diagramas SVG + trazas de memoria + celdas interactivas) ni captura de errores previos a la validación final.
2. **Política centralizada de instalación de plugins:** La instalación o actualización de plugins PHP en el núcleo de Moodle-UIS está restringida a ventanas administrativas de la DSI-UIS tras evaluación de seguridad, carga sobre el servidor institucional y mantenimiento a largo plazo. Por tanto, cualquier componente de ejecución de Python o asistente IA embebido como plugin nativo dentro de Moodle resulta inviable en los tiempos del proyecto.

### 2.2 `LTI 1.3 Advantage` (registro global DSI) vs. `LTI 1.1` (disponible por curso)

Aunque el Plan Oficial `pg1435` proyectaba inicialmente el uso de **LTI 1.3 Advantage** (OIDC + JWT/JWKS + AGS), la inspección operativa en `lms.uis.edu.co` evidenció una diferencia decisiva en gobernanza:

- **LTI 1.3 Advantage en Moodle-UIS:** Exige que un administrador central de la DSI registre la herramienta a nivel de sitio, configure los *endpoints* OIDC de inicio de sesión, intercambio de llaves públicas **JWKS**, `client_id` y permisos de servicios *Assignment and Grade Services* (AGS).
- **Herramienta Externa LTI 1.1 (`mod_lti`) por curso:** Está **habilitada de forma nativa e inmediata para cualquier docente** dentro de su curso sin intervención de la DSI, utilizando firma **OAuth 1.0a HMAC-SHA1** sobre clave y secreto compartidos (`LTI_CLIENT_KEY` y `LTI_CLIENT_SECRET`).

La viabilidad operativa de LTI 1.1 quedó verificada empíricamente en `lms.uis.edu.co` en dos cursos reales:
- **Curso `28053`** (*ALGORITMOS Y PROGRAMACION 2026-1-41333-B01*): validación de punta a punta el 2026-08-23 con cuentas reales de instructor (`3651`) y estudiante (`3135`), documentada en `ENSAYO_REAL_2026-08-23.md`.
- **Curso `36074`** (piloto real en producción): **18 estudiantes reales** y **>124 lanzamientos LTI** exitosos al *endpoint* `/hub/lti/launch` mediante `LTIRoleAuthenticator` (`hub_config/jupyterhub_config.py:83-185`).

> [!IMPORTANT]
> **Requisito crítico de sincronía NTP y proxy inverso en LTI 1.1:** OAuth 1.0a valida `oauth_timestamp` contra una ventana estricta de **±30 segundos** (`timedatectl set-ntp true` verificado en `servidor/instalar.sh`). Además, la firma HMAC-SHA1 incluye la URL completa de destino; cuando el AVA opera detrás de proxy inverso o túnel TLS (`servidor/Caddyfile.tunel:15-17`), es obligatorio reenviar `header_up X-Forwarded-Proto https` para evitar que JupyterHub reconstruya la URL como `http://` y rechace el lanzamiento con `401 Invalid oauth_signature`.

### 2.3 Análisis técnico de `LTI 1.1 Basic Outcomes` y decisión sobre el Gradebook de Moodle

En LTI 1.1, la devolución de calificaciones al libro de notas de Moodle no utiliza AGS (propio de LTI 1.3), sino el servicio **LTI 1.1 Basic Outcomes (`replaceResult`)**, gobernado por dos parámetros que Moodle envía únicamente en los lanzamientos de estudiantes cuando la actividad tiene calificación habilitada:

- `lis_result_sourcedid`: identificador único de la celda del libro de calificaciones correspondiente a `(actividad LTI, estudiante)`.
- `lis_outcome_service_url`: en Moodle-UIS corresponde a `https://lms.uis.edu.co/ava/mod/lti/service.php`.

**Estado implementado y justificación metodológica de diseño:**
1. **Persistencia completa ya construida:** El `auth_state_hook` de JupyterHub (`hub_config/jupyterhub_config.py:290-310`) captura ambos parámetros y el Hub los persiste en PostgreSQL mediante `POST /internal/lti/ingreso` en la tabla `estudiantes` (`database/schema_v2.sql:163-170`). Asimismo, la tabla `cuadernillo_notas` incluye la columna `enviado_a_moodle_en TIMESTAMPTZ` (`database/schema_v2.sql:153`), protegida explícitamente contra sobrescrituras al recalificar en `NotasRepository.GuardarLote` (`backend/internal/repository/notasRepository.go:24-47`), y tras ejecutar *Autograde* en `formgrader`, `admin_bridge.py:107-162` y `registrar_notas.py:80-140` suben automáticamente las notas a PostgreSQL y a los paneles `/panel` y `/panel-docente`.
2. **Por qué NO se activó el envío `replaceResult` al gradebook de Moodle durante el semestre:**
   - **Coexistencia experimental/control en el mismo salón:** En el aula real solo la **mitad de los estudiantes participó en el AVA (grupo experimental)** mientras la otra mitad cursó en **modalidad tradicional (grupo control)**. Activar el volcado automático desde una actividad LTI habría alterado el libro de calificaciones institucional compartido frente al grupo control.
   - **Restricción estructural `1 enlace LTI = 1 columna`:** Con un único enlace LTI de entrada al AVA (diseñado para ofrecer una experiencia unificada en `/panel`), cada `replaceResult` de la semana $k$ sobrescribiría la columna de la semana $k-1$. Para activar sincronización semanal directa hacia Moodle en despliegues futuros de cohorte completa, basta crear un enlace LTI por cuadernillo apuntando al mismo Hub y agregar el cliente OAuth `replaceResult` consumiendo `estudiantes.lis_result_sourcedid`.

### 2.4 Restricciones de incrustación `iframe` y manejo de cookies de terceros

Moodle-UIS permite incrustar herramientas LTI en un `iframe`, pero los navegadores modernos bloquean cookies de sesión entre dominios distintos (*third-party cookies*):

1. **Cabeceras HTTP en Caddy (`Caddyfile:11-16`, `servidor/Caddyfile.tunel:19-22`):** Se elimina `X-Frame-Options` y se inyecta `Content-Security-Policy "frame-ancestors 'self' {$AVA_MOODLE:https://lms.uis.edu.co}"` para autorizar el embebido únicamente desde Moodle-UIS.
2. **Cookies `SameSite=None; Secure` (`hub_config/jupyterhub_config.py:449-465`):** Tanto Tornado en JupyterHub como los servidores individuales (`JUPYTERHUB_COOKIE_OPTIONS`) emiten cookies con `SameSite=None; Secure` sobre HTTPS. Sin esto, el navegador descarta la cookie tras el `POST` LTI y entra en un bucle `405 : Method Not Allowed`.
3. **Limitación en Safari y Chrome estricto — Mitigación operativa:** Safari (ITP) y Chrome con bloqueo total de cookies de terceros no envían cookies dentro de un `iframe` ni siquiera con `SameSite=None; Secure`. Por ello, la configuración recomendada en Moodle-UIS para la actividad LTI es **Contenedor de lanzamiento: «Ventana nueva»** (`hub_config/jupyterhub_config.py:458-461`), garantizando acceso universal sin fallos silenciosos.

---

## 3. Matriz `Capacidades Nativas de Moodle-UIS × Microcompetencias` y Delimitación Formal a 3 Microcompetencias (`A1.3`)

El Proyecto Educativo del Programa (PEP) de Ingeniería en Inteligencia Artificial y el Plan Oficial `pg1435` (`Anexo B.6`) identificaron inicialmente **4 microcompetencias** del curso `41333`: `mCC87` (`I3`), `mCP17` (`I1`), `mCC103` (`I4`) y `mCP88` (`I7`), dentro de un catálogo microcurricular total de 7 indicadores (`I1`–`I7` en `database/schema_v2.sql:100-107`).

### 3.1 Matriz de capacidades nativas de Moodle-UIS frente a las microcompetencias iniciales

| Microcompetencia PEP (Código corto) | Dominio y descripción oficial (`pg1435` / `schema_v2.sql`) | Módulo Moodle más cercano | Capacidad nativa de Moodle-UIS | Insuficiencia observada para evaluación automática | Decisión de alcance en AVA |
|---|---|---|---|---|---|
| **`mCC87` (`I3`)** | **Cognitiva:** Identifica variables, conceptos y aspectos relevantes de un problema para desarrollar algoritmos que permitan solucionarlo. | `Assign` + `Quiz` + `Competencies` | Permite subir archivos `.py`/`.txt` o responder preguntas cerradas de selección. | No permite validar iterativamente algoritmos en Python/pseudocódigo ni capturar errores por celda (`NameError`, `TypeError`, `PS01–PS14`, abandonos `sin_validar`) mientras el estudiante modela variables. | **En alcance (`en_alcance = TRUE`)** — 47 relaciones en `competencias.json` (semanas 1–12). |
| **`mCP17` (`I1`)** | **Procedimental:** Aplica conocimientos matemáticos para la solución de problemas usando programación *(alineada desde texto largo en `migracion_v6.sql`)*. | `Quiz` (numérico) + `Assign` | Evalúa resultados numéricos aislados en formularios o archivos adjuntos revisados manualmente. | No verifica mediante pruebas unitarias ocultas ni análisis estático AST (`sin_usar`) la implementación programática de fórmulas, porcentajes, divisibilidad o cálculo vectorizado con `NumPy`/`pandas`. | **En alcance (`en_alcance = TRUE`)** — 18 relaciones en `competencias.json`. |
| **`mCC103` (`I4`)** | **Cognitiva:** Reconoce problemas de sistemas y organizaciones susceptibles de tratamiento algorítmico. | `Quiz` + `Forum` + `Assign` | Admite cuestionarios de análisis de casos o ensayos en texto libre. | Moodle no vincula el diagnóstico de problemas organizacionales (separar datos relevantes de ruido numérico) con su resolución verificable mediante código autocalificado y trazas de intentos. | **En alcance (`en_alcance = TRUE`)** — 4 relaciones en `competencias.json` (semanas 11–12). |
| **`mCP88` (`I7`)** | **Procedimental:** Investiga y selecciona fuentes confiables y relevantes para adquirir los conocimientos que necesita. | `Assign` + `Forum` + `Glossary` | Permite entregar ensayos, bibliografías comentadas y participar en foros con rúbrica humana. | **No evaluable mediante notebooks interactivos de programación:** ningún `assert` de Python puede verificar validez bibliográfica ni criterio de confiabilidad de fuentes. | **Excluida del alcance automático (`en_alcance = FALSE` en `migracion_v7.sql`)**. |

### 3.2 Formalización del cambio de alcance: de 4 a 3 microcompetencias evaluables mediante notebooks

Durante la auditoría empírica y construcción del modelo diagnóstico (`docs/modelo_microcompetencias.md §6` y `database/migracion_v7.sql:1-31`, decidida el 2026-09-22 tras reunión docente y aplicada a producción el 2026-09-23), se formalizaron tres ajustes técnicos críticos para preservar la **validez de constructo**:

1. **Descarte formal de `mCP88` (`I7`) de la medición automática por trazas (`migracion_v7.sql:31`):**
   - `mCP88` mide investigación y selección de fuentes académicas confiables. La evidencia válida de esta competencia proviene de lectura crítica, citación y valoración documental, no de celdas de código calificadas con `assert`.
   - Se descartó simular evidencia mediante un enlace externo y un quiz en el motor (`ava_motor.quiz`), porque los quices formativos suman XP pero **no emiten telemetría** a `exercise_attempts`, y una pregunta aislada jamás alcanza el umbral mínimo de evidencia (`MinimoEvidencia = 3` en `backend/internal/service/nivelCompetencia.go:22`).
   - Mientras permaneció con `en_alcance = TRUE` y `0` ejercicios, el panel docente reportaba erróneamente *«sin evidencia suficiente: 0 de 3»*, atribuyendo al estudiante una carencia instrumental. Al fijar `en_alcance = FALSE`, `EstudiantesRepository` reporta con honestidad *«no se mide con trazas de actividad»*, dejando su evaluación en instrumentos documentales/rúbricas externas.
2. **Alineación semántica de `mCP17` (`I1`) (`database/migracion_v6.sql`):**
   - La descripción heredada en `schema_v2.sql` mencionaba *«álgebra lineal, cálculo diferencial e integral y métodos numéricos»*, inaplicable en un curso de primer año (`41333`). Mediante `migracion_v6.sql` se alineó al enunciado oficial del encargo (*«Aplica conocimientos matemáticos para la solución de problemas usando programación»*), validando legítimamente ejercicios de tarifas, porcentajes, aritmética modular y estadística básica.
3. **Exclusión explícita de competencias fuera de alcance (`mCC85`/`I2`, `mCA14`/`I5`, `mCA65`/`I6`):**
   - Fijadas en `en_alcance = FALSE` desde `migracion_v5.sql:40`, evitando que ejercicios transversales etiquetados con comunicación o trabajo en equipo contaminen los cortes congelados (`corte_competencia`) con niveles `N1/N2/N3` artificiales.

En consecuencia, el ecosistema AVA mide automáticamente de forma rigurosa las **3 microcompetencias evaluables mediante notebooks interactivos**: **`mCC87` (`I3`)**, **`mCP17` (`I1`)** y **`mCC103` (`I4`)**.

---

## 4. Lista Codificada y Priorizada de Brechas (`B1` a `B6`) (`A1.4`)

Del contraste entre las capacidades de Moodle-UIS (`A1.1–A1.2`) y las exigencias del curso `41333` (`A1.3`), se consolidan seis brechas estructurales codificadas (`B1`–`B6`) que fundamentan los requerimientos de la Fase 2:

| Código | Brecha identificada frente a Moodle-UIS | Severidad / Prioridad | Microcompetencias afectadas | Componente del AVA que resuelve la brecha |
|---|---|---|---|---|
| **`B1`** | **Ejecución interactiva de Python y programación *literate* sin instalación local:** Moodle no provee ejecución viva de Python en cuadernos reproducibles ni aislamiento de sesión por estudiante desde el navegador. | **Crítica / P1** | `mCC87`, `mCP17`, `mCC103` | **JupyterHub 5.5 + `DockerSpawner` + `nbclassic` (`Dockerfile` / `Dockerfile.docente`)** con volúmenes persistentes `ava-trabajo-{username}`, límites RAM (`768M`) e ingreso SSO LTI 1.1. |
| **`B2`** | **Puente didáctico ejecutable entre pseudocódigo/diagramas de flujo y Python con errores formativos:** Moodle carece de intérprete de pseudocódigo UIS; los estudiantes enfrentan *tracebacks* crípticos de Python desde la semana 1. | **Alta / P1** | `mCC87`, `mCC103` | **Motor `pseudo_uis.py`** incrustado en cada cuadernillo (`constructor.py`): catálogo `PS01–PS14`, trazador visual paso a paso, diagramas de flujo SVG y traductor 1:1 a Python. |
| **`B3`** | **Autocalificación con pruebas visibles formativas, pruebas ocultas sumativas e intercambio multi-contenedor:** Moodle no tiene jueces para `.ipynb`; compartir carpetas de host entre contenedores expone soluciones. | **Crítica / P1** | `mCC87`, `mCP17`, `mCC103` | **`nbgrader 0.8.5` + servicio HTTP `nbexchange 2.0.2` (cliente vendorizado `nbexchange_cliente/`) + imagen docente aislada + `admin_bridge.py` / `registrar_notas.py`**. |
| **`B4`** | **Asistencia conversacional IA bajo esquema socrático sin entrega de soluciones ni fuga de `assert`:** Los foros son asíncronos y usar LLMs externos sin control regala código completo y viola las pruebas. | **Alta / P2** | `mCC87`, `mCP17`, `mCC103` | **Tutor IA Socrático (`tutor_ia.js` + `tutor_bridge.py` + `tutorHub.go` + `prompt.go` + `connectionGeminiApi.go`)**: bucle socrático en 5 pasos, tope 5 preguntas, bloqueo de `test_`/`assert` y failover Gemini. |
| **`B5`** | **Captura de trazas finas por celda (intentos, errores, abandonos) y analítica diagnóstica por las 3 microcompetencias (`mCC87`, `mCP17`, `mCC103`):** Los logs de Moodle solo registran clics HTTP, sin visibilidad de errores ni niveles diagnósticos. | **Crítica / P1** | `mCC87`, `mCP17`, `mCC103` | **Pipeline `custom.js` → `metrics_bridge.py` → `api_go` → PostgreSQL (`schema_v2`, `migracion_v5..v7`) + `NivelCompetencia` (`N1/N2/N3`) + `/panel` y `/panel-docente`**. |
| **`B6`** | **Gamificación formativa e instrumentos de percepción desacoplados de la nota sumativa:** Las insignias nativas de Moodle dependen de notas del gradebook y no proveen práctica ABP inmediata ni medición de frenos por cuadernillo. | **Media / P3** | Transversal (`mCC87`, `mCP17`, `mCC103`) | **Motor `ava_motor.py`** (quices, XP, insignias, 3 pistas escalonadas, `revisar` SHA-256 y `sin_usar` AST) + **micro-valoración `ValorarHandler` (`/panel/valorar`)** persistida en `cuadernillo_ratings`. |

### Diagrama de trazabilidad: Limitación Moodle-UIS → Brecha `B1..B6` → Módulo AVA

```mermaid
flowchart LR
    subgraph MOODLE["Limitaciones Nativas de Moodle-UIS (lms.uis.edu.co)"]
        L1["Sin ejecucion Python ni cuadernos literate (Assign/Quiz)"]
        L2["Sin interprete pseudocodigo UIS ni traza de memoria"]
        L3["Sin CodeRunner/VPL ni intercambio aislado de .ipynb"]
        L4["Foros asincronos y riesgo de copia con IA externa"]
        L5["Logs solo de clics HTTP; competencias por actividad gruesa"]
        L6["Insignias acopladas al Gradebook; sin encuesta de frenos"]
    end

    subgraph BRECHAS["Brechas Identificadas (Fase 1 - A1.4)"]
        B1["B1: Ejecucion Python y literate sin instalacion local"]
        B2["B2: Puente pseudocodigo/diagrama a Python con errores PS01-PS14"]
        B3["B3: Autocalificacion visible/oculta e intercambio multi-contenedor"]
        B4["B4: Tutoria IA socratica sin entrega de codigo ni fuga de assert"]
        B5["B5: Trazas finas por celda y analitica N1/N2/N3 en mCC87, mCP17, mCC103"]
        B6["B6: Gamificacion formativa y percepcion desacopladas de la nota"]
    end

    subgraph AVA["Modulos de Solucion en /home/bryan/AVA"]
        M1["JupyterHub 5.5 + DockerSpawner + nbclassic + Volumenes"]
        M2["pseudo_uis.py (PS01-PS14, Trazador, SVG, Traductor)"]
        M3["nbgrader 0.8.5 + nbexchange HTTP + admin_bridge"]
        M4["tutor_ia.js + tutor_bridge.py + api_go/tutor (Gemini)"]
        M5["custom.js + metrics_bridge + Go N1/N2/N3 + PostgreSQL + Paneles"]
        M6["ava_motor.py (XP/Pistas/SHA256/AST) + ValorarHandler"]
    end

    L1 --> B1 --> M1
    L2 --> B2 --> M2
    L3 --> B3 --> M3
    L4 --> B4 --> M4
    L5 --> B5 --> M5
    L6 --> B6 --> M6
```

---

## 5. Conclusiones de la Fase 1 y Condiciones de Contorno para la Fase 2

1. **Interoperabilidad viable sin bloqueos administrativos:** El uso de **LTI 1.1 (OAuth 1.0a HMAC-SHA1)** habilita integración inmediata por curso en `lms.uis.edu.co` sin depender de registro global OIDC/JWKS ante la DSI-UIS, delegando la seguridad interna del ecosistema a tokens propios firmados con HMAC-SHA256 y aislamiento de redes Docker.
2. **Soberanía de calificaciones en diseño experimental:** Dejar lista la captura de `lis_result_sourcedid` y `lis_outcome_service_url` en PostgreSQL sin activar el retorno al gradebook de Moodle permite operar el piloto con la mitad del curso sin contaminar el libro oficial compartido con el grupo control.
3. **Rigor psicométrico de 3 microcompetencias:** Acotar la analítica automática a **`mCC87` (`I3`)**, **`mCP17` (`I1`)** y **`mCC103` (`I4`)** —excluyendo formalmente `mCP88` (`I7`)— garantiza que cada nivel `N1/N2/N3` calculado sobre trazas de actividad posea validez de constructo verificable.
