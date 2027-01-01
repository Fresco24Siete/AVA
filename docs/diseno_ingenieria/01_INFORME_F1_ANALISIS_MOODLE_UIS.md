# Informe Técnico — Fase 1 (OE1): Análisis de Moodle-UIS (`lms.uis.edu.co`), Puntos de Extensión y Brechas del Curso 41333

**Proyecto:** Diseño, implementación y evaluación de un Ambiente Virtual de Aprendizaje (AVA) en Moodle-UIS con notebooks interactivos, autocalificación e inteligencia artificial para el curso de Algoritmos y Programación del programa de Ingeniería en Inteligencia Artificial.  
**Código institucional del plan:** `pg1435` (EISI — UIS, Modalidad Práctica en la Docencia).  
**Asignatura objetivo:** `41333 — Algoritmos y Programación` (2.º semestre, Ingeniería en Inteligencia Artificial — Sede Barrancabermeja).  
**Entregable oficial asociado:** Fase 1 / `OE1` (`A1.1`, `A1.2`, `A1.3`, `A1.4` — Hito F1, Semanas 1–4 del cronograma oficial `2026-2`).  
**Versión institucional verificada de Moodle-UIS:** **Moodle 4.4** (`https://lms.uis.edu.co`), confirmada mediante concepto técnico oficial del Centro para el Desarrollo de la Docencia — **Cededuis** (Vicerrectoría Académica UIS, 15 de mayo de 2026).  
**Cursos reales de operación y verificación en `lms.uis.edu.co`:**
- **Pruebas y testeos durante el desarrollo (`ID 28053`):** `ALGORITMOS Y PROGRAMACION: 2026-1-41333-B01-Barranca` *(validación funcional extremo a punta en entorno real, ensayo del 23 de agosto de 2026)*.
- **Estudio empírico con estudiantes (`ID 36074`):** `ALGORITMOS Y PROGRAMACION: 2026-2-41333-B01-Barranca` *(cohorte piloto en producción, 18 estudiantes registrados en AVA, >124 lanzamientos LTI, diseño cuasi-experimental con grupo experimental y grupo control)*.

---

## 0. Contexto Curricular, Diagnóstico Estadístico Base y Planeación del Curso `41333`

### 0.1 Diagnóstico estadístico institucional (DARA-UIS)

El curso `41333 — Algoritmos y Programación` ocupa el segundo semestre del programa de Ingeniería en Inteligencia Artificial de la Universidad Industrial de Santander (UIS). Dado que la primera cohorte del programa ingresó en `2025-2` y cursó la asignatura apenas en `2026-1`, el Plan Oficial `pg1435` dimensionó la problemática sobre **5.113 registros oficiales** suministrados por la Dirección de Admisiones y Registro Académico (DARA-UIS) para las asignaturas equivalentes de la Escuela de Ingeniería de Sistemas e Informática (EISI) entre `2015-1` y `2025-2`:

| Código | Asignatura referente (EISI) | Matriculados | Aprobados | Reprobados | % Pérdida | Promedio ($\sigma$) |
|---|---|---:|---:|---:|---:|---:|
| `22948` | Fundamentos de Programación | 2.070 | 1.909 | 161 | **7.8 %** | 3.90 (0.91) |
| `22951` | Programación Orientada a Objetos | 1.827 | 1.656 | 171 | **9.4 %** | 3.87 (0.85) |
| `22967` | Programación en la Web | 1.215 | 1.192 | 23 | **1.9 %** | 4.23 (0.60) |

El contraste empírico demuestra que la mayor dificultad se concentra en las asignaturas que exigen **abstracción algorítmica y resolución estructurada de problemas** (`7.8 %` y `9.4 %` de pérdida, con promedios cercanos al umbral de `3.0` y alta dispersión), donde la ausencia de retroalimentación formativa oportuna y de trazabilidad por microcompetencia impide detectar a tiempo en qué concepto se estanca cada estudiante.

### 0.2 Estructura semanal oficial del curso `41333` (Planeación Académica Docente)

Conforme a la planeación académica oficial suministrada por el docente titular del curso (`PLANEACION_ACADEMICA_DOCENTE_41333.docx`), la asignatura se organiza en **16 semanas (32 sesiones presenciales)** con **4 horas semanales presenciales** (2 sesiones de 2 horas, que incluyen talleres prácticos guiados de 1 hora) y **5 horas semanales de trabajo independiente** (64 horas presenciales + 80 horas independientes = **144 horas totales**). Esta progresión temática define directamente las demandas funcionales que debe cubrir el entorno virtual:

| Bloque semanal | Unidades y ejes temáticos oficiales (`41333`) | Exigencias prácticas y herramientas declaradas por el docente | Microcompetencias con evidencia principal según planeación |
|---|---|---|---|
| **Semanas 1–2** | Fundamentos computacionales, entorno Python/Jupyter, análisis Entrada-Proceso-Salida (E-P-S), pseudocódigo y diagramación. | Instalación y verificación de Python/VS Code/Jupyter; lectura guiada de errores de sintaxis, ejecución y lógica; **Flowgorithm**, pseudocódigo y traducción paralela a Python. | `mCC87` (`I3`), `mCC103` (`I4`), `mCP88` (`I7`, documentación técnica), `mCA14` (`I5`). |
| **Semanas 3–5** | Operadores, condicionales, ciclos (`while`/`for`), integración de control de flujo y 1.ª evaluación. | Trazado de decisiones e iteraciones en pseudocódigo y Python; validación con casos normales, límite y erróneos; funciones de `math`; comparación de operaciones. | `mCC87` (`I3`), `mCP17` (`I1`, expresiones y fórmulas), `mCC85` (`I2`), `mCP88` (`I7`). |
| **Semanas 6–8** | Colecciones lineales, búsqueda lineal/binaria, ordenamiento (`selection`, `bubble`, `merge`, `quicksort`), matrices y funciones/modularidad. | Procesamiento de cadenas/listas, medición experimental y precondiciones; matrices bidimensionales colaborativas; funciones, recursión, tuplas, diccionarios y conjuntos. | `mCC87` (`I3`), `mCP17` (`I1`, matrices), `mCC85` (`I2`), `mCA65` (`I6`). |
| **Semanas 9–10** | Excepciones, persistencia de archivos, **NumPy**, **Pandas** y **Matplotlib**. | Manejo seguro de archivos y excepciones; arreglos vectorizados y álgebra lineal básica en `NumPy`; `DataFrame`, filtrado, estadísticas descriptivas y gráficos. | `mCC87` (`I3`), `mCP17` (`I1`, `NumPy` y datos), `mCC85` (`I2`), `mCP88` (`I7`). |
| **Semanas 11–12** | 2.ª evaluación, introducción a **POO**, encapsulamiento, diagramas **UML** e integración. | Transición funcional a POO (clase, objeto, estado, comportamiento); encapsulamiento, `get`/`set`, `__str__`, diagramas UML e integración con archivos/colecciones. | `mCC87` (`I3`), `mCA14` (`I5`), `mCA65` (`I6`) *(y casos organizacionales para `mCC103` en AVA)*. |
| **Semanas 13–16** | Bases de datos/redes/seguridad, optimización (TSP, *Simulated Annealing*, PSO), redes neuronales (perceptrón/MLP), árboles de decisión, evaluación final y sustentación. | Cuadernos de TSP/PSO, ejecución de perceptrón/MLP, entrenamiento y evaluación de árboles de decisión (matriz de confusión, poda, sobreajuste) y proyecto integrador. | `mCC103` (`I4`), `mCP17` (`I1`), `mCC85` (`I2`), `mCP88` (`I7`, fuentes del proyecto), `mCA14`/`mCA65`. |

**Implicación directa para el análisis de Moodle-UIS:** Desde la Semana 1 el curso exige ejecutar Python y cuadernos Jupyter, desde la Semana 2 exige trabajar simultáneamente con pseudocódigo, diagramas de flujo y Python, y en las Semanas 9–10 exige un entorno científico (`NumPy`, `Pandas`, `Matplotlib`) reproducible sin perder tiempo de las sesiones presenciales de 2 horas resolviendo fallos de instalación local.

---

## 1. Caracterización Funcional de Moodle-UIS (`lms.uis.edu.co`) Pertinente al Curso `41333` (`A1.1`)

La instancia institucional Moodle-UIS (`https://lms.uis.edu.co`), operando sobre **Moodle 4.4** (confirmado por Cededuis el 15 de mayo de 2026), cumple con solidez la gestión administrativa del aula (matrícula automática desde DARA, habilitación de cursos piloto/sandbox, control de acceso por grupos/secciones, entrega de archivos estáticos y consolidación de notas), pero presenta limitaciones estructurales frente a las exigencias prácticas de un curso introductorio de algoritmia y programación bajo Aprendizaje Basado en Problemas (ABP).

### 1.1 Evaluación técnica de módulos nativos de Moodle-UIS (Moodle 4.4)

| Módulo nativo Moodle-UIS (v4.4) | Capacidades observadas en `lms.uis.edu.co` | Limitaciones técnicas y pedagógicas para el curso `41333` | Impacto en las brechas |
|---|---|---|---|
| **Tarea (`mod_assign`)** | Recepción de archivos adjuntos (`.py`, `.ipynb`, `.pdf`, `.zip`), fechas de apertura/cierre, entregas tardías y rúbricas manuales en navegador. | No ejecuta código Python ni pseudocódigo UIS; carece de pruebas unitarias visibles/ocultas; exige descarga manual del docente para evaluar y no genera retroalimentación inmediata durante los talleres de 1 hora en clase ni en las 5 horas de trabajo independiente. | Origina `B1`, `B3`, `B5` |
| **Cuestionario (`mod_quiz`)** | Preguntas cerradas (opción múltiple, emparejamiento, respuesta corta numérica/texto), bancos por categoría y calificación automática inmediata. | No ofrece un entorno de programación *literate* ni análisis estático AST de restricciones algorítmicas (`sin_usar`); no permite ejecutar trazas paso a paso de memoria ni pseudocódigo interactivo con errores formativos. | Origina `B1`, `B2`, `B3` |
| **H5P (`mod_h5pactivity`)** | Soporte estable nativo en Moodle 4.4 (confirmado por Cededuis) para contenidos multimedia, cuestionarios interactivos y recursos dinámicos sin desarrollos adicionales. | Ejecuta interacciones cliente en HTML5/JS, pero **no provee kernel Python**, librerías científicas (`NumPy`/`Pandas`/`Matplotlib`), validación de funciones con pruebas ocultas ni captura de excepciones de código en tiempo de ejecución. | Origina `B1`, `B2`, `B3` |
| **Foro (`mod_forum`)** | Comunicación asíncrona entre docente y estudiantes; hilos de discusión moderables. | Respuesta diferida (horas o días), ineficaz frente al bloqueo sintáctico o lógico en sesiones prácticas de ~35–60 minutos; no conoce el código actual del estudiante ni impone esquema socrático automatizado. | Origina `B4` |
| **Libro de calificaciones (`Gradebook`)** | Consolida notas por actividad (`0.0–5.0` o puntaje), ponderaciones y exportación oficial. | Es un registro sumativo final: solo almacena el resultado numérico por columna LTI (`1` actividad = `1` columna), sin distinguir intentos previos, costo por ejercicio resuelto, errores recurrentes ni abandonos. | Origina `B5`, `B6` |
| **Marcos de competencias nativos (`Competencies`)** | Permite asociar manualmente competencias del plan a actividades completas o criterios de rúbrica y marcar cumplimiento binario/escala. | La granularidad es por **actividad completa**, no por ejercicio o celda; no distingue automáticamente entre «no intentó» (`vistos < 3`), «resolvió con alto costo de fallos» (`N2`) y «resolvió con soltura en casos límite» (`N3`); exige configuración administrativa del marco en el LMS. | Origina `B5` |
| **Insignias y progreso (`Badges` / Finalización)** | Funcionalidades nativas en Moodle 4.4 (confirmadas por Cededuis) para emitir insignias visuales, seguimiento de progreso y finalización de actividades. | Acopladas al cumplimiento de actividades sumativas del LMS; carecen de reactividad dentro del cuaderno de trabajo (barra de XP en tiempo real, pistas escalonadas sin penalización y quices de predicción inmediatos). | Origina `B6` |
| **Registros / Logs de eventos (`Logs`)** | Registra clics de navegación en Moodle (acceso a módulo, envío de archivo, visualización de recurso) con marca temporal. | No captura la interacción dentro del código: no registra `SyntaxError`, `TypeError`, `AssertionError`, `NotImplementedError` de plantillas vacías ni eventos de abandono al cerrar la pestaña tras errores sin validar (`sin_validar`). | Origina `B5` |

---

## 2. Inventario de Puntos de Extensión, Plugins y Políticas Operativas Institucionales (`A1.2`)

El análisis de puntos de extensión en `lms.uis.edu.co` se fundamentó tanto en la **consulta formal de viabilidad técnica atendida por el administrador/referente institucional de Moodle-UIS** como en la verificación empírica directa sobre dos cursos reales de la Sede Barrancabermeja.

### 2.1 Concepto institucional de viabilidad técnica (Cededuis — Vicerrectoría Académica UIS)

El 11 de mayo de 2026 el equipo remitió consulta formal sobre la arquitectura propuesta al profesor **Jorge Iván Torres Camacho** (*Centro para el Desarrollo de la Docencia — Cededuis, Vicerrectoría Académica UIS*, `jitorres@uis.edu.co`). En su respuesta oficial del **15 de mayo de 2026** (anexada en `EVIDENCIA_VIABILIDAD_TECNICA_MOODLE_UIS_CEDEDUIS.pdf`), se establecieron las siguientes condiciones reales de operación sobre Moodle-UIS:

| Componente consultado | Concepto oficial de Cededuis (15 de mayo de 2026) | Implicación operativa para el diseño del AVA |
|---|---|---|
| **Versión de plataforma** | Moodle-UIS opera en **versión 4.4**, adecuada para integración mediante estándares educativos y herramientas externas. | Base moderna compatible con estándares IMS LTI y embebido seguro HTTPS. |
| **Curso piloto / sandbox** | **Viable de inmediato** habilitar un curso piloto o espacio sandbox para pruebas controladas y validación funcional. | Habilitó la validación real en `2026-1-41333-B01-Barranca` (`ID 28053`) y el estudio posterior en `2026-2-41333-B01-Barranca` (`ID 36074`). |
| **H5P e insignias nativas** | **Viables de inmediato** (soporte nativo estable de H5P, *badges*, seguimiento de progreso y finalización de actividades). | Confirmados como recursos estándar del LMS, aunque insuficientes para ejecución Python, pruebas ocultas y telemetría de errores. |
| **LTI 1.3 / Advantage y AGS** | Moodle 4.4 soporta LTI 1.3/Advantage, pero la habilitación de **configuración completa, retorno de calificaciones (AGS) y provisión de usuarios** requiere verificación y validación formal con el equipo de soporte técnico. | Confirma la barrera administrativa de LTI 1.3 a nivel de sitio; fundamenta adoptar **LTI 1.1 por curso** para desplegar sin bloqueos. |
| **Notebooks externos (JupyterHub)** | La integración con entornos externos de ejecución de código (JupyterHub u otros vía LTI) requiere consulta con soporte técnico e infraestructura institucional. | Justifica empaquetar el AVA en un stack **Docker Compose autónomo y portable**, acoplado vía LTI 1.1 estándar sin modificar el núcleo de Moodle. |
| **Inteligencia artificial externa** | El uso de servicios externos de IA debe ajustarse a lineamientos de **tratamiento de datos, seguridad de la información y normatividad institucional**. | Fundamenta aplicar **minimización de datos** (Ley 1581/2012): el Tutor IA envía a Gemini únicamente el contexto del ejercicio y el código de la celda, sin nombre, correo ni código estudiantil. |

### 2.2 Ausencia de jueces de ejecución embebidos y políticas de plugins

1. **Ausencia de *CodeRunner* y *VPL*:** Moodle-UIS no cuenta con plugins de evaluación automática de código embebidos (*CodeRunner* ni *Virtual Programming Lab*) disponibles para uso docente autónomo. Aun si existieran, los jueces cerrados de tipo caja negra evalúan únicamente entradas/salidas por función o script, sin soportar programación *literate* (prosa + diagramas SVG + trazas de memoria + celdas interactivas) ni captura de errores previos a la validación final.
2. **Política centralizada de instalación de plugins:** La instalación o actualización de plugins PHP en el núcleo de Moodle-UIS está restringida a validación formal y ventanas administrativas del equipo técnico institucional (DSI / Cededuis) tras evaluación de seguridad, carga sobre el servidor institucional y mantenimiento a largo plazo. Por tanto, cualquier componente de ejecución de Python o asistente IA embebido como plugin nativo dentro de Moodle resulta inviable en los tiempos del proyecto.

### 2.3 `LTI 1.3 Advantage` (registro global administrativo) vs. `LTI 1.1` (disponible por curso)

Aunque el Plan Oficial `pg1435` proyectaba inicialmente el uso de **LTI 1.3 Advantage** (OIDC + JWT/JWKS + AGS), la respuesta de viabilidad técnica del 15 de mayo de 2026 y la inspección operativa directa en `lms.uis.edu.co` evidenciaron una diferencia decisiva en gobernanza:

- **LTI 1.3 Advantage en Moodle-UIS:** Aunque soportado por Moodle 4.4, exige que un administrador central registre la herramienta a nivel de sitio, configure los *endpoints* OIDC de inicio de sesión, intercambio de llaves públicas **JWKS**, `client_id` y permisos de servicios *Assignment and Grade Services* (AGS), sujeto a revisión y validación formal.
- **Herramienta Externa LTI 1.1 (`mod_lti`) por curso:** Está **habilitada de forma nativa e inmediata para cualquier docente** dentro de su curso sin intervención administrativa central, utilizando firma **OAuth 1.0a HMAC-SHA1** sobre clave y secreto compartidos (`LTI_CLIENT_KEY` y `LTI_CLIENT_SECRET`).

La viabilidad operativa de LTI 1.1 quedó verificada empíricamente en `lms.uis.edu.co` en los dos cursos reales de la asignatura `41333` (Sede Barrancabermeja):
- **Curso de pruebas y testeos en desarrollo — `ID 28053` (`ALGORITMOS Y PROGRAMACION: 2026-1-41333-B01-Barranca`):** validación funcional de punta a punta el 23 de agosto de 2026 con cuentas reales de instructor (`3651`) y estudiante (`3135`), documentada en `ENSAYO_REAL_2026-08-23.md`.
- **Curso del estudio con estudiantes — `ID 36074` (`ALGORITMOS Y PROGRAMACION: 2026-2-41333-B01-Barranca`):** operación en producción durante el estudio cuasi-experimental con **18 estudiantes reales** y **>124 lanzamientos LTI** exitosos al *endpoint* `/hub/lti/launch` mediante `LTIRoleAuthenticator` (`hub_config/jupyterhub_config.py:83-185`).

> [!IMPORTANT]
> **Requisito crítico de sincronía NTP y proxy inverso en LTI 1.1:** OAuth 1.0a valida `oauth_timestamp` contra una ventana estricta de **±30 segundos** (`timedatectl set-ntp true` verificado en `servidor/instalar.sh`). Además, la firma HMAC-SHA1 incluye la URL completa de destino; cuando el AVA opera detrás de proxy inverso o túnel TLS (`servidor/Caddyfile.tunel:15-17`), es obligatorio reenviar `header_up X-Forwarded-Proto https` para evitar que JupyterHub reconstruya la URL como `http://` y rechace el lanzamiento con `401 Invalid oauth_signature`.

### 2.4 Análisis técnico de `LTI 1.1 Basic Outcomes` y decisión sobre el Gradebook de Moodle

En LTI 1.1, la devolución de calificaciones al libro de notas de Moodle no utiliza AGS (propio de LTI 1.3), sino el servicio **LTI 1.1 Basic Outcomes (`replaceResult`)**, gobernado por dos parámetros que Moodle envía únicamente en los lanzamientos de estudiantes cuando la actividad tiene calificación habilitada:

- `lis_result_sourcedid`: identificador único de la celda del libro de calificaciones correspondiente a `(actividad LTI, estudiante)`.
- `lis_outcome_service_url`: en Moodle-UIS corresponde a `https://lms.uis.edu.co/ava/mod/lti/service.php`.

**Estado implementado y justificación metodológica de diseño:**
1. **Persistencia completa ya construida:** El `auth_state_hook` de JupyterHub (`hub_config/jupyterhub_config.py:290-310`) captura ambos parámetros y el Hub los persiste en PostgreSQL mediante `POST /internal/lti/ingreso` en la tabla `estudiantes` (`database/schema_v2.sql:163-170`). Asimismo, la tabla `cuadernillo_notas` incluye la columna `enviado_a_moodle_en TIMESTAMPTZ` (`database/schema_v2.sql:153`), protegida explícitamente contra sobrescrituras al recalificar en `NotasRepository.GuardarLote` (`backend/internal/repository/notasRepository.go:24-47`), y tras ejecutar *Autograde* en `formgrader`, `admin_bridge.py:107-162` y `registrar_notas.py:80-140` suben automáticamente las notas a PostgreSQL y a los paneles `/panel` y `/panel-docente`.
2. **Por qué NO se activó el envío `replaceResult` al gradebook de Moodle durante el semestre:**
   - **Coexistencia experimental/control en el mismo salón (`2026-2-41333-B01-Barranca`):** En el aula real solo la **mitad de los estudiantes participó en el AVA (grupo experimental)** mientras la otra mitad cursó en **modalidad tradicional (grupo control)**. Activar el volcado automático desde una actividad LTI habría alterado el libro de calificaciones institucional compartido frente al grupo control.
   - **Restricción estructural `1 enlace LTI = 1 columna`:** Con un único enlace LTI de entrada al AVA (diseñado para ofrecer una experiencia unificada en `/panel`), cada `replaceResult` de la semana $k$ sobrescribiría la columna de la semana $k-1$. Para activar sincronización semanal directa hacia Moodle en despliegues futuros de cohorte completa, basta crear un enlace LTI por cuadernillo apuntando al mismo Hub y agregar el cliente OAuth `replaceResult` consumiendo `estudiantes.lis_result_sourcedid`.

### 2.5 Restricciones de incrustación `iframe` y manejo de cookies de terceros

Moodle-UIS permite incrustar herramientas LTI en un `iframe`, pero los navegadores modernos bloquean cookies de sesión entre dominios distintos (*third-party cookies*):

1. **Cabeceras HTTP en Caddy (`Caddyfile:11-16`, `servidor/Caddyfile.tunel:19-22`):** Se elimina `X-Frame-Options` y se inyecta `Content-Security-Policy "frame-ancestors 'self' {$AVA_MOODLE:https://lms.uis.edu.co}"` para autorizar el embebido únicamente desde Moodle-UIS.
2. **Cookies `SameSite=None; Secure` (`hub_config/jupyterhub_config.py:449-465`):** Tanto Tornado en JupyterHub como los servidores individuales (`JUPYTERHUB_COOKIE_OPTIONS`) emiten cookies con `SameSite=None; Secure` sobre HTTPS. Sin esto, el navegador descarta la cookie tras el `POST` LTI y entra en un bucle `405 : Method Not Allowed`.
3. **Limitación en Safari y Chrome estricto — Mitigación operativa:** Safari (ITP) y Chrome con bloqueo total de cookies de terceros no envían cookies dentro de un `iframe` ni siquiera con `SameSite=None; Secure`. Por ello, la configuración recomendada en Moodle-UIS para la actividad LTI es **Contenedor de lanzamiento: «Ventana nueva»** (`hub_config/jupyterhub_config.py:458-461`), garantizando acceso universal sin fallos silenciosos.

---

## 3. Matriz `Capacidades Nativas de Moodle-UIS × Microcompetencias` y Delimitación Formal a 3 Microcompetencias (`A1.3`)

El Proyecto Educativo del Programa (PEP) de Ingeniería en Inteligencia Artificial, el Plan Oficial `pg1435` (`Anexo B.6`) y la planeación semanal del docente (`PLANEACION_ACADEMICA_DOCENTE_41333.docx §2`) definen **7 indicadores microcurriculares** (`I1`–`I7` en `database/schema_v2.sql:100-107`), de los cuales el Plan `pg1435` seleccionó inicialmente **4 microcompetencias** del curso `41333`: `mCC87` (`I3`), `mCP17` (`I1`), `mCC103` (`I4`) y `mCP88` (`I7`).

### 3.1 Matriz de capacidades nativas de Moodle-UIS frente a las microcompetencias del curso `41333`

| Microcompetencia PEP (Código corto) | Dominio, descripción oficial y semanas de evidencia en la planeación docente | Módulo Moodle 4.4 más cercano | Capacidad nativa de Moodle-UIS | Insuficiencia observada para evaluación automática | Decisión de alcance en AVA |
|---|---|---|---|---|---|
| **`mCC87` (`I3`)** | **Cognitiva:** Identifica variables, conceptos y aspectos relevantes de un problema para desarrollar algoritmos que permitan solucionarlo.<br>*Planeación docente:* Transversal, énfasis **sem. 2–12** (E-P-S, diagramación, pruebas, datos y modelado). | `Assign` + `Quiz` + `H5P` + `Competencies` | Permite subir archivos `.py`/`.txt`, responder preguntas cerradas o interactivos H5P y marcar competencias por actividad. | No permite validar iterativamente algoritmos en Python/pseudocódigo ni capturar errores por celda (`NameError`, `TypeError`, `PS01–PS14`, abandonos `sin_validar`) mientras el estudiante modela variables. | **En alcance (`en_alcance = TRUE`)** — 47 relaciones en `competencias.json` (semanas 1–12). |
| **`mCP17` (`I1`)** | **Procedimental:** Aplica conocimientos matemáticos para la solución de problemas usando programación *(alineada desde texto largo en `migracion_v6.sql`)*.<br>*Planeación docente:* **Sem. 3, 7, 9, 10, 14 y 15** (expresiones, matrices, `NumPy`, análisis de datos y modelos de IA). | `Quiz` (numérico) + `Assign` | Evalúa resultados numéricos aislados en formularios o archivos adjuntos revisados manualmente. | No verifica mediante pruebas unitarias ocultas ni análisis estático AST (`sin_usar`) la implementación programática de fórmulas, porcentajes, divisibilidad o cálculo vectorizado con `NumPy`/`Pandas`. | **En alcance (`en_alcance = TRUE`)** — 18 relaciones en `competencias.json`. |
| **`mCC103` (`I4`)** | **Cognitiva:** Reconoce problemas de sistemas y organizaciones susceptibles de tratamiento algorítmico.<br>*Planeación docente:* **Sem. 1, 2 y 13–16** (casos de sistemas, optimización, IA y proyecto integrador). | `Quiz` + `Forum` + `Assign` | Admite cuestionarios de análisis de casos o ensayos en texto libre. | Moodle no vincula el diagnóstico de problemas organizacionales (separar datos relevantes de ruido numérico) con su resolución verificable mediante código autocalificado y trazas de intentos. | **En alcance (`en_alcance = TRUE`)** — 4 relaciones en `competencias.json` (casos organizacionales diseñados en semanas 11–12). |
| **`mCP88` (`I7`)** | **Procedimental:** Investiga y selecciona fuentes confiables y relevantes para adquirir los conocimientos que necesita.<br>*Planeación docente:* **Sem. 1, 5, 9, 13–16** *(documentación técnica, fuentes y materiales del proyecto)*. | `Assign` + `Forum` + `Glossary` | Permite entregar ensayos, bibliografías comentadas y participar en foros con rúbrica humana. | **No evaluable mediante notebooks interactivos de programación:** la propia planeación docente confirma que su evidencia radica en documentación técnica y selección de fuentes, lo cual ningún `assert` de Python puede verificar. | **Excluida del alcance automático (`en_alcance = FALSE` en `migracion_v7.sql`)**. |

### 3.2 Formalización del cambio de alcance: de 4 a 3 microcompetencias evaluables mediante notebooks

Durante la auditoría empírica y construcción del modelo diagnóstico (`docs/modelo_microcompetencias.md §6` y `database/migracion_v7.sql:1-31`, decidida el 2026-09-22 tras reunión docente y aplicada a producción el 2026-09-23), se formalizaron tres ajustes técnicos críticos para preservar la **validez de constructo**:

1. **Descarte formal de `mCP88` (`I7`) de la medición automática por trazas (`migracion_v7.sql:31`):**
   - `mCP88` mide investigación y selección de fuentes académicas confiables. Tanto la planeación docente (*«documentación técnica, fuentes y materiales del proyecto»*) como el análisis instrumental demuestran que la evidencia válida proviene de lectura crítica, citación y valoración documental, no de celdas de código calificadas con `assert`.
   - Se descartó simular evidencia mediante un enlace externo y un quiz en el motor (`ava_motor.quiz`), porque los quices formativos suman XP pero **no emiten telemetría** a `exercise_attempts`, y una pregunta aislada jamás alcanza el umbral mínimo de evidencia (`MinimoEvidencia = 3` en `backend/internal/service/nivelCompetencia.go:22`).
   - Mientras permaneció con `en_alcance = TRUE` y `0` ejercicios, el panel docente reportaba erróneamente *«sin evidencia suficiente: 0 de 3»*, atribuyendo al estudiante una carencia instrumental. Al fijar `en_alcance = FALSE`, `EstudiantesRepository` reporta con honestidad *«no se mide con trazas de actividad»*, dejando su evaluación en instrumentos documentales/rúbricas externas.
2. **Alineación semántica de `mCP17` (`I1`) (`database/migracion_v6.sql`):**
   - La descripción heredada en `schema_v2.sql` y el microcurrículo general mencionaba *«álgebra lineal, cálculo diferencial e integral y métodos numéricos»*, poco aplicable en las primeras semanas de un curso de segundo semestre (`41333`). Mediante `migracion_v6.sql` se alineó al enunciado oficial del encargo (*«Aplica conocimientos matemáticos para la solución de problemas usando programación»*), validando legítimamente ejercicios de tarifas, porcentajes, aritmética modular, matrices y `NumPy`.
3. **Exclusión explícita de competencias fuera de alcance (`mCC85`/`I2`, `mCA14`/`I5`, `mCA65`/`I6`):**
   - Fijadas en `en_alcance = FALSE` desde `migracion_v5.sql:40`, evitando que ejercicios transversales etiquetados con comunicación o trabajo en equipo contaminen los cortes congelados (`corte_competencia`) con niveles `N1/N2/N3` artificiales.

En consecuencia, el ecosistema AVA mide automáticamente de forma rigurosa las **3 microcompetencias evaluables mediante notebooks interactivos**: **`mCC87` (`I3`)**, **`mCP17` (`I1`)** y **`mCC103` (`I4`)**.

---

## 4. Lista Codificada y Priorizada de Brechas (`B1` a `B6`) (`A1.4`)

Del contraste entre las capacidades de Moodle-UIS 4.4 (`A1.1–A1.2`) y las exigencias semanales y de microcompetencias del curso `41333` (`A1.3`), se consolidan seis brechas estructurales codificadas (`B1`–`B6`) que fundamentan los requerimientos de la Fase 2:

| Código | Brecha identificada frente a Moodle-UIS | Severidad / Prioridad | Microcompetencias afectadas | Componente del AVA que resuelve la brecha |
|---|---|---|---|---|
| **`B1`** | **Ejecución interactiva de Python y programación *literate* sin instalación local:** Moodle 4.4 (incluso con H5P) no provee ejecución viva de Python ni librerías científicas (`NumPy`, `Pandas`, `Matplotlib`) en cuadernos reproducibles con aislamiento de sesión por estudiante desde el navegador. | **Crítica / P1** | `mCC87`, `mCP17`, `mCC103` | **JupyterHub 5.5 + `DockerSpawner` + `nbclassic` (`Dockerfile` / `Dockerfile.docente`)** con volúmenes persistentes `ava-trabajo-{username}`, límites RAM (`768M`) e ingreso SSO LTI 1.1. |
| **`B2`** | **Puente didáctico ejecutable entre pseudocódigo/diagramas de flujo y Python con errores formativos:** La planeación docente exige pseudocódigo, diagramas de flujo y Python en paralelo desde la semana 2, pero Moodle carece de intérprete de pseudocódigo UIS y los estudiantes enfrentan *tracebacks* crípticos de Python desde el inicio. | **Alta / P1** | `mCC87`, `mCC103` | **Motor `pseudo_uis.py`** incrustado en cada cuadernillo (`constructor.py`): catálogo `PS01–PS14`, trazador visual paso a paso, diagramas de flujo SVG y traductor 1:1 a Python. |
| **`B3`** | **Autocalificación con pruebas visibles formativas, pruebas ocultas sumativas e intercambio multi-contenedor:** Moodle-UIS no dispone de *CodeRunner*/*VPL* ni de jueces para `.ipynb`; compartir carpetas de host entre contenedores expone soluciones. | **Crítica / P1** | `mCC87`, `mCP17`, `mCC103` | **`nbgrader 0.8.5` + servicio HTTP `nbexchange 2.0.2` (cliente vendorizado `nbexchange_cliente/`) + imagen docente aislada + `admin_bridge.py` / `registrar_notas.py`**. |
| **`B4`** | **Asistencia conversacional IA bajo esquema socrático sin entrega de soluciones ni fuga de `assert`:** Los foros son asíncronos y usar LLMs externos sin control regala código completo, viola las pruebas y plantea riesgos de privacidad señalados por Cededuis. | **Alta / P2** | `mCC87`, `mCP17`, `mCC103` | **Tutor IA Socrático (`tutor_ia.js` + `tutor_bridge.py` + `tutorHub.go` + `prompt.go` + `connectionGeminiApi.go`)**: bucle socrático en 5 pasos, tope 5 preguntas, bloqueo de `test_`/`assert`, minimización de datos (Ley 1581/2012) y failover Gemini. |
| **`B5`** | **Captura de trazas finas por celda (intentos, errores, abandonos) y analítica diagnóstica por las 3 microcompetencias (`mCC87`, `mCP17`, `mCC103`):** Los logs de Moodle solo registran clics HTTP, sin visibilidad de errores ni niveles diagnósticos. | **Crítica / P1** | `mCC87`, `mCP17`, `mCC103` | **Pipeline `custom.js` → `metrics_bridge.py` → `api_go` → PostgreSQL (`schema_v2`, `migracion_v5..v7`) + `NivelCompetencia` (`N1/N2/N3`) + `/panel` y `/panel-docente`**. |
| **`B6`** | **Gamificación formativa e instrumentos de percepción desacoplados de la nota sumativa:** Las insignias nativas de Moodle 4.4 dependen del gradebook/finalización de actividades y no proveen práctica ABP inmediata ni medición de frenos por cuadernillo. | **Media / P3** | Transversal (`mCC87`, `mCP17`, `mCC103`) | **Motor `ava_motor.py`** (quices, XP, insignias, 3 pistas escalonadas, `revisar` SHA-256 y `sin_usar` AST) + **micro-valoración `ValorarHandler` (`/panel/valorar`)** persistida en `cuadernillo_ratings`. |

### Diagrama de trazabilidad: Limitación Moodle-UIS → Brecha `B1..B6` → Módulo AVA

```mermaid
flowchart LR
    subgraph MOODLE["Limitaciones Nativas de Moodle-UIS 4.4 (lms.uis.edu.co)"]
        L1["Sin ejecucion Python ni cuadernos literate (Assign/Quiz/H5P)"]
        L2["Sin interprete pseudocodigo UIS ni traza de memoria"]
        L3["Sin CodeRunner/VPL ni intercambio aislado de .ipynb"]
        L4["Foros asincronos y riesgo de copia/datos con IA externa"]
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

1. **Interoperabilidad viable respaldada por concepto institucional:** El concepto de Cededuis (15 de mayo de 2026) confirmó que Moodle-UIS opera en versión **4.4** y que las integraciones avanzadas a nivel de sitio (LTI 1.3 completo/AGS, servidores externos e IA) requieren trámites de validación central. El uso de **LTI 1.1 (OAuth 1.0a HMAC-SHA1)** habilita integración inmediata por curso en `lms.uis.edu.co` —verificada en `ALGORITMOS Y PROGRAMACION: 2026-1-41333-B01-Barranca` (`ID 28053`) y operada con estudiantes en `ALGORITMOS Y PROGRAMACION: 2026-2-41333-B01-Barranca` (`ID 36074`)—, delegando la seguridad interna del ecosistema a tokens propios firmados con HMAC-SHA256 y aislamiento de redes Docker.
2. **Alineación con la planeación semanal del docente y soberanía de calificaciones:** La estructura de 16 semanas con talleres prácticos presenciales y 5 horas semanales de trabajo independiente exige cuadernos reproducibles sin fricción de instalación local. Asimismo, dejar lista la captura de `lis_result_sourcedid` y `lis_outcome_service_url` en PostgreSQL sin activar el retorno al gradebook de Moodle permite operar el estudio con la mitad del curso (`2026-2-41333-B01-Barranca`) sin contaminar el libro oficial compartido con el grupo control.
3. **Rigor psicométrico de 3 microcompetencias:** Acotar la analítica automática a **`mCC87` (`I3`)**, **`mCP17` (`I1`)** y **`mCC103` (`I4`)** —excluyendo formalmente `mCP88` (`I7`), cuya propia planeación docente ubica en documentación y fuentes bibliográficas— garantiza que cada nivel `N1/N2/N3` calculado sobre trazas de actividad posea validez de constructo verificable.
