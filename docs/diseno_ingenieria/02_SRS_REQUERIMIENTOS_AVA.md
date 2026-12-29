# Especificación de Requerimientos de Software (SRS) — Ambiente Virtual de Aprendizaje (AVA)

| Campo de Control Documental | Detalle |
|---|---|
| **Código de Documento** | `AVA-SRS-OE2-v2.0` (Entregable Oficial Fase 2 — `OE2`) |
| **Proyecto Oficial EISI** | *Diseño, implementación y evaluación de un Ambiente Virtual de Aprendizaje (AVA) en Moodle-UIS con notebooks interactivos, autocalificación e inteligencia artificial para el curso de Algoritmos y Programación del programa de Ingeniería en Inteligencia Artificial* |
| **Radicado del Plan Oficial** | `EISI_2026-05-30_14-31-33_pg1435.pdf` *(presentado el 25 de mayo de 2026)* |
| **Curso y Programa** | `41333` — *Algoritmos y Programación* (2.º semestre, Ingeniería en Inteligencia Artificial, EISI - UIS) |
| **Modalidad y Entidad Interesada** | Práctica en la Docencia — Escuela de Ingeniería de Sistemas e Informática (EISI - UIS) |
| **Autores** | Diego Alejandro López Camacho (`2200162`) · Bryan Andrey Silva Vergel (`2221102`) |
| **Director** | Jheyston Omar Serrano Luna, MSc |
| **Estándares de Referencia** | ISO/IEC/IEEE 29148:2018 (SRS) · ISO/IEC 25010:2023 (Calidad) · Ley Estatutaria 1581 de 2012 y Decreto 1377 de 2013 (Colombia) |
| **Línea Base Verificada** | Repositorio `/home/bryan/AVA` (piloto real en producción: curso `36074`, `18` estudiantes, `124` lanzamientos LTI, `696` intentos) |
| **Estado** | Consolidado y trazado contra implementación y pruebas de aceptación (`A3.5` / `validacion_fase7.md`) |

---

## 1. Introducción

### 1.1 Propósito

Este documento establece la **Especificación de Requerimientos de Software (SRS)** del **Ambiente Virtual de Aprendizaje (AVA)** diseñado e implementado para el curso `41333 — Algoritmos y Programación` de Ingeniería en Inteligencia Artificial de la Universidad Industrial de Santander (UIS). Siguiendo los lineamientos de **ISO/IEC/IEEE 29148:2018**, especifica de manera verificable, no ambigua y trazable:

- Las brechas identificadas en la Fase 1 (`OE1`) sobre Moodle-UIS (`B1`–`B6`).
- Los **Requerimientos Funcionales (`RF-01`–`RF-14`)**.
- Los **Requerimientos No Funcionales (`RNF-01`–`RNF-10`)** alineados con ISO/IEC 25010.
- El **Marco Normativo de Cumplimiento de la Ley Estatutaria 1581 de 2012** y su Decreto Reglamentario 1377 de 2013.
- Los **Requerimientos Complementarios (`RC-01`–`RC-07`)** de carácter pedagógico, gamificado, psicométrico y de gobernanza institucional.
- Los criterios de aceptación verificables y la trazabilidad completa hacia microcompetencias del Proyecto Educativo del Programa (PEP), módulos reales en `/home/bryan/AVA` y pruebas automatizadas.

### 1.2 Contexto y Motivación Empírica

El Plan Oficial `pg1435` fundamenta la necesidad del AVA en el análisis histórico de **5.113 registros oficiales DARA-UIS (2015-1 a 2025-2)** de asignaturas equivalentes de programación en Ingeniería de Sistemas (dado que la primera cohorte de Ingeniería en Inteligencia Artificial ingresó en `2025-2`):

| Asignatura (DARA-UIS) | Código | Tasa de Pérdida | Promedio | Desviación ($\sigma$) | Lectura Diagnóstica |
|---|---|---:|---:|---:|---|
| Fundamentos de Programación | `22948` | **7,8 %** | **3,90** | 0,91 | Alta dispersión; proporción relevante aprueba rozando `3,0`. |
| Programación Orientada a Objetos | `22951` | **9,4 %** | **3,87** | 0,85 | Cuello de botella en abstracción y modelado algorítmico. |
| Programación en la Web | `22967` | **1,9 %** | **4,23** | 0,60 | Contraste de dominio consolidado en etapas posteriores. |

A este diagnóstico se suma la auditoría real de Moodle-UIS (`lms.uis.edu.co`, Fase 1 / `docs/flujo_actual_ava.md`), que confirmó su fortaleza en gestión de matrícula, control de acceso y libro de calificaciones, pero evidenció seis brechas funcionales y pedagógicas (`B1`–`B6`) para la formación y evaluación por microcompetencias en programación inicial.

### 1.3 Convenciones y Codificación Compartida

Para mantener consistencia estricta con el resto de artefactos de diseño de ingeniería del proyecto:

- **Brechas de Fase 1 (`OE1`):** `B1` a `B6`.
- **Microcompetencias en alcance evaluativo (3):** `mCC87` (`I3`), `mCP17` (`I1`) y `mCC103` (`I4`), con exclusión formal de `mCP88` (`I7`) mediante `database/migracion_v7.sql`.
- **Requerimientos Funcionales:** `RF-01` a `RF-14`.
- **Requerimientos No Funcionales:** `RNF-01` a `RNF-10`.
- **Requerimientos Complementarios:** `RC-01` a `RC-07`.
- **Priorización MoSCoW:** **M** (*Must have* — indispensable), **S** (*Should have* — alta prioridad), **C** (*Could have* — deseable).
- **Criterios de Aceptación:** codificados como `CA-RFxx.k`, `CA-RNFxx.k` y `CA-RCxx.k`, todos verificables por prueba automatizada, inspección de configuración o evidencia operativa reproducible.

### 1.4 Glosario Esencial

- **AVA:** Ecosistema integrado de aprendizaje compuesto por proxy TLS (`Caddy`/túnel), `JupyterHub`, contenedores dinámicos por usuario, `nbgrader`, `nbexchange`, motor pedagógico (`ava_motor.py`, `pseudo_uis.py`), backend en Go (`api_go`), PostgreSQL 16 y paneles embebidos (`/panel`, `/panel-docente`).
- **Cuadernillo (`assignment`):** Documento interactivo Jupyter (`.ipynb`) de archivo único autocontenido, compilado declarativamente desde `generador.py`/`contenido.py` e identificado por código (p. ej. `semana_01`..`semana_12`).
- **LTI 1.1 Basic Outcomes:** Estándar IMS para lanzamiento SSO firmado con OAuth 1.0a (`HMAC-SHA1`) y retorno opcional de calificaciones vía XML `replaceResult` usando `lis_result_sourcedid` y `lis_outcome_service_url`.
- **PII (*Personally Identifiable Information*):** Datos personales que identifican o hacen identificable a una persona natural, protegidos en Colombia por la Ley Estatutaria 1581 de 2012.
- **Stub / Plantilla vacía:** Celda de solución sin modificar que contiene `raise NotImplementedError("Todavia no has escrito tu respuesta")` (`notebook/nbgrader_config.py:77-79`).
- **Telemetría silenciosa:** Captura automática de intentos (`passed`, `failed`, `sin_validar`) y errores en segundo plano sin interrumpir el flujo del estudiante ni penalizar su nota.

---

## 2. Alcance del Sistema y Descripción General

### 2.1 Qué Incluye el Sistema

1. **Acceso Federado y Aprovisionamiento Multiusuario:** Integración SSO con Moodle-UIS vía LTI 1.1 (`OAuth 1.0a`), asignación automática de rol (`estudiante` / `instructor`) y creación bajo demanda de contenedores Docker aislados con volúmenes persistentes por usuario.
2. **Autoría, Verificación, Distribución y Evaluación de Cuadernillos:** Pipeline declarativo de compilación y validación (`constructor.py`, `build.py`, `verificar.py`, `estimar_tiempo.py`), intercambio HTTP autenticado (`nbexchange 2.0.2`), versionado no destructivo (`_v2`), entregas (incluyendo tardías), autocalificación con pruebas ocultas (`nbgrader 0.8.5`) y sincronización automática de notas hacia PostgreSQL y paneles.
3. **Motor Pedagógico Embebido:** Intérprete de pseudocódigo formato UIS (`pseudo_uis.py`) con diagnósticos `PS01`–`PS14`, trazas paso a paso, diagramas SVG y traducción a Python; además de práctica formativa gamificada (`ava_motor.py`) con XP, insignias, quices, 3 pistas escalonadas, validación `SHA-256` (`revisar()`) e inspección `AST` (`sin_usar()`).
4. **Tutor IA Socrático Controlado:** Asistencia conversacional en el cuadernillo (`tutor_ia.js` → `tutor_bridge.py` → `api_go` → Google Gemini API) con bloqueo de celdas `test_`/`assert`, continuidad socrática sin entrega de código, cuota de 5 consultas por cuadernillo y conmutación automática entre modelos ante saturación.
5. **Telemetría, Analítica y Cortes Evaluativos:** Registro de intentos/errores/abandonos (`sin_validar`), micro-valoraciones de percepción (`cuadernillo_ratings`), panel estudiantil (`/panel`), panel analítico docente (`/panel-docente`) con clasificación `N1`/`N2`/`N3` y congelación de instantáneas reproducibles (`corte_competencia`).
6. **Despliegue Portátil y Seguridad:** Topología Docker Compose en dos redes segregadas, soporte dual (dominio público TLS con Caddy o túnel `Tailscale Funnel`), instalador idempotente (`servidor/instalar.sh`) y controles alineados con la Ley 1581 de 2012.

### 2.2 Delimitación Explícita de Alcance y Exclusiones Formales

> [!IMPORTANT]
> **Dos decisiones deliberadas de alcance y gobernanza documentadas en el código real:**
> 1. **Reducción de 4 a 3 microcompetencias evaluadas automáticamente:** Aunque el Plan Oficial `pg1435` (Anexo B.6) planteó 4 microcompetencias (`mCC87`, `mCP17`, `mCC103`, `mCP88`), en el repositorio se excluyó formalmente **`mCP88` (`I7`)** en `database/migracion_v7.sql` (`UPDATE competencias SET en_alcance = FALSE WHERE id = 'I7';`), porque *«investiga y selecciona fuentes confiables y relevantes»* **no es evaluable mediante notebooks interactivos de programación ni mediante aserciones `assert` de Python**. Permanecen en alcance **3 microcompetencias**: **`mCC87` (`I3`)**, **`mCP17` (`I1`)** y **`mCC103` (`I4`)** (con descripción de `mCP17` alineada al curso en `database/migracion_v6.sql`).
> 2. **Retorno de calificaciones al gradebook de Moodle preparado pero no activado:** El sistema **automatiza al 100 %** la subida de notas y feedback HTML tras *Autograde* hacia PostgreSQL (`cuadernillo_notas`, incluyendo la columna `enviado_a_moodle_en`) y los paneles `/panel` y `/panel-docente`, y **captura/persiste `lis_result_sourcedid` y `lis_outcome_service_url`** (LTI 1.1 Basic Outcomes) en la tabla `estudiantes`. Sin embargo, **no activa el envío final (`replaceResult`) al gradebook compartido de Moodle**, dado que en el salón solo participó la mitad de los estudiantes (grupo experimental) mientras la otra mitad cursó modalidad tradicional; además, con un único enlace LTI de entrada, Moodle asigna una sola columna de nota por actividad.

También quedan explícitamente fuera del alcance actual de la implementación en repositorio:
- Los cuadernillos de las semanas `13` a `16`: actualmente están construidos y verificados **`12` de `16` semanas** (`semana_01` a `semana_12`, con **44 ejercicios calificables activos** que suman **370 puntos** y **49 entradas / 69 relaciones** en `notebook/cuadernillos/competencias.json` al conservar IDs retirados para integridad del histórico).
- La persistencia relacional en PostgreSQL de los turnos conversacionales del Tutor IA (`tutor_consultas`, documentado como mejora en `PENDIENTE_TUTOR_IA.md`); actualmente el estado de cuota y último turno reside en `/home/jovyan/work/.ava_tutor/estado.json`.
- La ejecución de los instrumentos externos pre/post en papel/formulario (0–3 pts), los datos del grupo control y las pruebas estadísticas inferenciales (Mann–Whitney, Wilcoxon, ganancia de Hake), correspondientes a la Fase 4 (`OE4`).

### 2.3 Diagrama de Contexto del Sistema

```mermaid
flowchart LR
    Moodle["Moodle-UIS (lms.uis.edu.co)"]
    Est["Estudiante (Navegador Web)"]
    Doc["Docente / Instructor (Navegador Web)"]
    Admin["Administrador EISI (SSH / Script)"]
    Gemini["Google Gemini API (Externo HTTPS)"]

    subgraph AVA["Frontera del Sistema AVA (Docker Compose)"]
        Edge["Caddy 2.8 TLS / Tailscale Funnel"]
        Hub["JupyterHub 5.5.1 (LTI 1.1 + DockerSpawner)"]
        NbEx["nbexchange 2.0.2 (HTTP Interno)"]
        ContEst["Contenedor Estudiante (768M, nbclassic)"]
        ContDoc["Contenedor Docente (1536M, formgrader)"]
        ApiGo["Backend Go 1.25 (Gin + sqlx)"]
        PG["PostgreSQL 16 (backend_db_net internal)"]
    end

    Moodle -- "POST LTI 1.1 (OAuth 1.0a)" --> Edge
    Est -- "HTTPS (iframe / ventana nueva)" --> Edge
    Doc -- "HTTPS (formgrader / panel-docente)" --> Edge
    Admin -- "CLI (instalar.sh / diagnostico.sh)" --> AVA
    Edge --> Hub
    Hub --> ContEst
    Hub --> ContDoc
    ContEst -- "HTTP Bearer + X-Token" --> NbEx
    ContDoc -- "HTTP Bearer + X-Token" --> NbEx
    ContEst -- "HTTP Bearer metricstoken" --> ApiGo
    ContDoc -- "HTTP Bearer rol=docente" --> ApiGo
    Hub -- "HTTP Token Maestro" --> ApiGo
    ApiGo -- "SQL (TCP 5432 interno)" --> PG
    ApiGo -- "HTTPS (Failover 500 ms)" --> Gemini
```

---

## 3. Actores, Perfiles y Características de Usuarios

| Actor / Sistema Externo | Perfil Técnico y Rol en el AVA | Autenticación y Autorización | Superficie Permitida | Restricciones de Aislamiento |
|---|---|---|---|---|
| **Estudiante** (`rol = estudiante`) | Alumnado de 2.º semestre de Ing. en IA; conocimientos iniciales heterogéneos en lógica y programación (transición desde pseudocódigo UIS). | SSO LTI 1.1 desde Moodle-UIS (`LTIRoleAuthenticator`); grupo `nbgrader-<curso>`; token `metricstoken` (sin claim `rol`). | `/panel`, `/panel/entregar`, `/panel/correccion/<t>`, `/panel/valorar/<t>`, cuadernillos en `/notebooks/`, `/nbgrader-metrics/evento`, `/tutor-ia/*`, API `/api/*` (acotada a sus claims). | Sin acceso a terminal (`terminals_enabled = False`), `root_dir = /home/jovyan/work`, sin `/opt/plantillas`, sin volumen `nbgrader_shared`, sin rutas `/lab` ni `/internal/*`, cuota `768M` RAM. |
| **Docente / Instructor** (`rol = instructor`) | Profesor o monitor (`instructor`, `teachingassistant`, `admin` en LTI) encargado de autoría, publicación, calificación y seguimiento pedagógico. | SSO LTI 1.1; `admin = True` en Hub; grupo `formgrade-<curso>`; token `metricstoken` con `rol = "docente"` acotado a su `curso_id`. | `/formgrader`, `/panel-docente`, `/panel-docente/estudiante/<id>`, `/panel-docente/api/estudiante/<id>`, `/panel-docente/corte`, `/ava-admin/*`, CLI (`publicar-cuadernillo`, `sembrar-cuadernillo`, `cargar-competencias`, `registrar-notas`, `borrar-cuadernillo`), `/internal/*` solo de su curso. | No recibe `METRICS_API_TOKEN` maestro (`CursoAutorizado` responde `403` si solicita otro curso). No puede suplantar al Hub en `/internal/lti/*`. Cuota `1536M` RAM. |
| **Administrador / Equipo EISI** | Personal técnico responsable del despliegue, respaldo, rotación de secretos y auditoría de base de datos. | Acceso al host Linux (grupo `docker`), `METRICS_API_TOKEN` en `.env`, acceso loopback `127.0.0.1:5436` a PostgreSQL. | `servidor/instalar.sh`, `servidor/diagnostico.sh`, mantenimiento de volúmenes, migraciones idempotentes y consulta de auditoría. | No requiere exponer puertos internos al exterior; `.env` fuera de control de versiones. |
| **Moodle-UIS (`lms.uis.edu.co`)** | LMS institucional emisor de identidad, matrícula, roles y parámetros de retorno de notas. | Par compartido `LTI_CLIENT_KEY` / `LTI_CLIENT_SECRET` (OAuth 1.0a HMAC-SHA1). | `POST /hub/lti/launch` (única ruta de entrada federada). | `CSP frame-ancestors 'self' https://lms.uis.edu.co`; retorno `replaceResult` preparado pero inactivo (`RC-07`). |
| **Google Gemini API** | Proveedor LLM externo para generación de respuestas socráticas. | Pool de hasta 2 claves (`GOOGLE_API_KEY_1`, `GOOGLE_API_KEY_2`) en `api_go`. | Solo tráfico saliente HTTPS desde `api_go` hacia `gemini-3.5-flash` y `gemini-3.5-flash-lite`. | No tiene acceso a PostgreSQL, `nbexchange`, celdas `test_`/`assert`, correo ni `student_id`. |
| **Proxy TLS / Túnel** | `Caddy 2.8-alpine` (modo público con Let's Encrypt) o `Tailscale Funnel` + Caddy local `:8081` (modo túnel). | Certificados ACME automáticos o TLS en borde del túnel. | Enruta únicamente hacia `jupyterhub:8000`; inyecta `X-Forwarded-Proto: https` en modo túnel y cabecera `CSP`. | No expone `api_go`, `nbexchange` ni `postgres-database`. |

---

## 4. Restricciones Institucionales, Operativas y Tecnológicas

1. **Restricción de Extensión en Moodle-UIS (DSI):** En `lms.uis.edu.co` la herramienta externa **LTI 1.1** es configurable directamente a nivel de curso, mientras que **LTI 1.3** exige registro global `client_id`/OIDC/JWKS ante la Dirección de Servicios de Información (DSI). Por ello, la línea base operativa utiliza LTI 1.1 (`LTI11Authenticator`).
2. **Sincronización Horaria (NTP):** OAuth 1.0a rechaza lanzamientos LTI cuya marca de tiempo (`oauth_timestamp`) se desvíe más de `30 s` respecto al reloj del servidor; `servidor/instalar.sh:134-139` verifica `NTPSynchronized`.
3. **Gobernanza de Aula Compartida (Cohorte Mixta):** Durante la evaluación con el grupo experimental (aproximadamente la mitad del salón), la calificación oficial compartida de Moodle no puede ser sobrescrita automáticamente por el AVA (`RC-07`).
4. **Restricción de Firewall Linux (`ufw` vs. `iptables`):** Docker inserta reglas `iptables` antes que `ufw`; por tanto, ningún servicio interno (`api_go`, `nbexchange`) puede declarar `ports:` hacia interfaces públicas del host (`docker-compose.yml:120-126`). PostgreSQL solo enlaza `127.0.0.1:5436:5432` para inspección local.
5. **Restricción de Versiones Acopladas:**
   - Hub fijado a `jupyterhub/jupyterhub:5.5.1` (`hub_config/Dockerfile.hub:12`) para evitar incompatibilidad de esquema Alembic detectada con `6.0.1` (`4621fec11365 != f460b0348206`).
   - Imagen del cuadernillo fijada a `notebook<7`, `nbclassic`, `nbgrader` `0.8.5`, `jupyterhub==6.0.1` (runtime singleuser probado en producción), `ipywidgets==8.1.8`, `matplotlib==3.9.2`, `pandas==2.2.3` (`notebook/Dockerfile:59-64`).
   - Cliente `nbexchange` vendorizado (`notebook/nbexchange_cliente/ORIGEN.md`) porque `nbexchange_jlab` upstream exige `nbgrader==0.9.5`, `jupyter_server>=2` y JupyterLab 4, incompatibles con `nbclassic` y `custom.js`.
6. **Seguridad del Entorno de Ejecución Estudiantil:** Dado que el kernel Python del estudiante ejecuta código arbitrario como el mismo usuario `jovyan` del servidor Jupyter, las soluciones maestras (`/opt/plantillas`) y el token maestro (`METRICS_API_TOKEN`) **nunca** pueden existir en la imagen ni en el entorno del contenedor del estudiante.
7. **Límites de Recursos y Cuotas Externas:** `768M` RAM por contenedor de alumno, `1536M` por docente, `50 MB` máximo de carga por subida a `nbexchange` (`NBEX_MAX_BUFFER_SIZE=52428800`), `5` preguntas máximas al Tutor IA por cuadernillo y concurrencia acotada a `2` claves Gemini simultáneas.
8. **Restricción Normativa:** Tratamiento de datos personales de estudiantes y docentes sujeto a la **Ley Estatutaria 1581 de 2012** y Decreto 1377 de 2013 (ver Sección 8).

---

## 5. Brechas de Fase 1 (`B1`–`B6`) y Flujo Operativo Integral

### 5.1 Catálogo de Brechas Identificadas en Moodle-UIS (`OE1`)

| Código | Brecha Identificada en Moodle-UIS (`lms.uis.edu.co`) | Impacto en el Curso `41333` | Requerimientos que la Cierran |
|---|---|---|---|
| **`B1`** | Ausencia de un entorno interactivo Python reproducible y aislado por usuario desde el LMS. | Barrera de instalación local, inconsistencias de versiones y riesgo de pérdida de trabajo o consumo descontrolado de RAM en sala. | `RF-01`, `RF-02`, `RNF-01`, `RNF-02`, `RNF-06`, `RNF-08` |
| **`B2`** | Inexistencia de puente pedagógico integrado entre pseudocódigo formato UIS y Python sin *tracebacks* crudos. | Sobrecarga cognitiva inicial al enfrentar errores de sintaxis crudos en las primeras semanas de programación. | `RF-03`, `RF-05`, `RC-03` |
| **`B3`** | Ausencia de autocalificación narrativa (*literate*) con práctica formativa, pruebas ocultas sumativas e intercambio HTTP seguro entre contenedores aislados. | Los jueces aislados tipo formulario no integran prosa, diagramas, pistas, quices y validación con casos límite en un solo documento. | `RF-03`, `RF-04`, `RF-06`, `RF-07`, `RC-01`, `RC-04` |
| **`B4`** | Falta de asistencia conversacional socrática controlada que impida la sustitución cognitiva y la fuga de soluciones. | El uso de IA externa sin restricciones entrega el código completo y expone los `assert`, anulando el aprendizaje activo. | `RF-10`, `RNF-03`, `RC-02` |
| **`B5`** | Carencia de telemetría granular por intento/error/abandono (`sin_validar`) y analítica diagnóstica trazada a microcompetencias del PEP. | Moodle solo registra la nota final agregada; oculta dónde se atasca el estudiante, los abandonos y la percepción formativa. | `RF-09`, `RF-11`, `RF-12`, `RF-13`, `RF-14`, `RNF-04`, `RC-05`, `RC-06` |
| **`B6`** | Limitaciones de interoperabilidad institucional, despliegue portátil, seguridad de red y gobernanza de aula compartida (cohorte mixta + Ley 1581/2012). | Dependencia de registro global LTI 1.3 ante DSI, riesgo de alterar el *gradebook* compartido y exposición de datos o puertos internos. | `RF-01`, `RF-08`, `RNF-05`, `RNF-07`, `RNF-08`, `RNF-09`, `RNF-10`, `RC-07` |

### 5.2 Flujo Operativo de Punta a Punta

```mermaid
flowchart TD
    A["Autoría declarativa: generador.py + contenido.py"] --> B["build.py + verificar.py + estimar_tiempo.py"]
    B --> C["notebook_semana/ + competencias.json (44 ejerc. vivos / 69 rel.)"]
    C --> D["Imagen Docente: /opt/plantillas + cargar-competencias"]
    D --> E["formgrader Generate + publicar-cuadernillo -> nbexchange"]
    F["Moodle-UIS POST /hub/lti/launch (OAuth 1.0a)"] --> G["LTIRoleAuthenticator + SpawnerAva"]
    G --> H["Ingreso a PostgreSQL (estudiantes) + Mint metricstoken HMAC"]
    H --> I["Alumno: /panel -> entregar-cuadernillo -> Notebook nbclassic"]
    I --> J["ava_motor (XP/Pistas/SHA-256/AST) + pseudo_uis (PS01-PS14)"]
    I --> K["Tutor IA: tutor_ia.js -> tutor_bridge -> api_go -> Gemini"]
    I --> L["custom.js -> metrics_bridge -> POST /api/exercises/attempts"]
    I --> M["Panel /panel/valorar -> POST /api/cuadernillos/ratings"]
    I --> N["Entregar -> nbexchange Submit"]
    N --> O["Docente: Collect (incl. tardías) + Autograde"]
    O --> P["admin_bridge -> registrar_notas -> POST /internal/notas"]
    P --> Q["PostgreSQL: cuadernillo_notas + Paneles /panel y /panel-docente"]
    Q --> R["CorteHandler POST /internal/curso/:curso/corte -> corte_competencia"]
```

---

## 6. Catálogo Detallado de Requerimientos Funcionales (`RF-01`–`RF-14`)

### 6.1 Inventario Consolidado de Endpoints del Backend Go y Bridges Tornado

**Backend Go (`backend/internal/server/router/route.go:104-143`, 11 endpoints en total):**

| Grupo / Middleware | Método y Ruta | Handler Verificado | Rol / Autorización |
|---|---|---|---|
| `/internal` (`RequireTokenMaestro`) | `POST /internal/lti/mint-metrics-token` | `MetricsTokenHandler.MintHandler` | Solo Hub (`METRICS_API_TOKEN`) |
| `/internal` (`RequireTokenMaestro`) | `POST /internal/lti/ingreso` | `IngresoHandler.RegistrarHandler` | Solo Hub (`METRICS_API_TOKEN`) |
| `/internal` (`RequireMaestroODocente`) | `POST /internal/competencias` | `CompetenciasHandler.CargarHandler` | Maestro o Docente |
| `/internal` (`RequireMaestroODocente`) | `POST /internal/notas` | `NotasHandler.RegistrarHandler` | Maestro o Docente de su curso |
| `/internal` (`RequireMaestroODocente`) | `GET /internal/curso/:curso/panel` | `PanelDocenteHandler.PanelHandler` | Maestro o Docente de su curso |
| `/internal` (`RequireMaestroODocente`) | `GET /internal/curso/:curso/estudiante/:estudiante` | `PanelDocenteHandler.FichaHandler` | Maestro o Docente de su curso |
| `/internal` (`RequireMaestroODocente`) | `POST /internal/curso/:curso/corte` | `PanelDocenteHandler.CorteHandler` | Maestro o Docente de su curso |
| `/api` (`RequireMetricsToken`) | `POST /api/exercises/attempts` | `ExerciseHandler.CreateAttemptHandler` | Alumno/Docente (claims firmados) |
| `/api` (`RequireMetricsToken`) | `POST /api/cuadernillos/ratings` | `CuadernilloRatingHandler.CreateCuadernilloHandler` | Alumno/Docente (claims firmados) |
| `/api` (`RequireMetricsToken`) | `GET /api/mi-progreso` | `ProgresoHandler.MiProgresoHandler` | Alumno (claims firmados) |
| `/api` (`RequireMetricsToken`) | `POST /api/exercise/tutorIA` | `handler.ChatHandler` | Alumno/Docente (claims firmados) |

**Extensiones Tornado en contenedores de usuario (`notebook/jupyter_server_config.py:8-27`):**

| Extensión | Rol Activo | Rutas Registradas |
|---|---|---|
| `metrics_bridge.py` | Todos | `POST /nbgrader-metrics/evento` |
| `tutor_bridge.py` | Todos | `GET /tutor-ia/estado`, `POST /tutor-ia/preguntar`, `GET /tutor-ia/static/tutor_ia.js` |
| `panel_bridge.py` | Solo estudiante | `GET /panel`, `POST /panel/entregar`, `GET /panel/correccion/<tarea>`, `GET/POST /panel/valorar/<codigo>` |
| `admin_bridge.py` | Solo instructor | `GET /ava-admin/actividades`, `POST /ava-admin/borrar`, `POST /ava-admin/registrar-notas` (+ hook a `AutogradeHandler.post`) |
| `panel_docente_bridge.py` | Solo instructor | `GET /panel-docente`, `GET /panel-docente/estudiante/<sid>`, `GET /panel-docente/api/estudiante/<sid>`, `POST /panel-docente/corte` |

---

### `RF-01` — Autenticación SSO LTI 1.1 y Asignación de Rol Estudiante/Docente

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** (*Must*) · Brechas `B1`, `B6` · Transversal (`mCC87`, `mCP17`, `mCC103`) |
| **Actor(es)** | Moodle-UIS, Estudiante, Docente |
| **Descripción** | El sistema debe autenticar solicitudes federadas `POST /hub/lti/launch` firmadas mediante LTI 1.1 (OAuth 1.0a `HMAC-SHA1`), identificar al usuario por `lis_person_contact_email_primary`, clasificar su rol como instructor (`instructor`, `teachingassistant` o `admin`) o estudiante, asignar los grupos `formgrade-<curso>` o `nbgrader-<curso>`, cifrar el `auth_state` (`JUPYTERHUB_CRYPT_KEY`), acuñar un `metricstoken` acotado a su identidad y curso, y registrar el ingreso junto con los parámetros LTI de resultados en PostgreSQL. |
| **Entradas / Salidas** | Entrada: `POST /hub/lti/launch` (`oauth_*`, `user_id`, `context_id`, `roles`, `lis_person_name_full`, `lis_person_contact_email_primary`, `lis_result_sourcedid`, `lis_outcome_service_url`). Salida: sesión Hub autenticada, `POST /internal/lti/ingreso`, `POST /internal/lti/mint-metrics-token` y variables de entorno del contenedor. |
| **Pre / Postcondiciones** | Pre: `LTI_CLIENT_KEY`/`LTI_CLIENT_SECRET` coincidentes con Moodle y reloj NTP sincronizado (`±30 s`). Post: fila creada/actualizada en `estudiantes` con incremento de `ingresos` y actualización de `ultimo_ingreso`. |
| **Criterios de Aceptación** | `CA-RF01.1`: Un lanzamiento con firma OAuth 1.0a válida crea sesión y redirige a `/panel` (alumno) o `/formgrader` (docente).<br>`CA-RF01.2`: Un lanzamiento con firma inválida o reloj desfasado `>30 s` es rechazado con HTTP `401`.<br>`CA-RF01.3`: Un cambio de rol LTI respecto a `usuario.admin` detiene y elimina el contenedor previo (espera de hasta `30 s`) antes de crear uno nuevo (`RNF-06`).<br>`CA-RF01.4`: Cada ingreso queda persistido en `estudiantes` (`curso_id`, `student_id`, `rol`, `ingresos`, `lis_result_sourcedid`, `lis_outcome_service_url`); si `api_go` no responde, el ingreso no bloquea el arranque del contenedor y queda trazado en log. |
| **Módulos en `/home/bryan/AVA`** | `hub_config/jupyterhub_config.py:83-270` (`LTIRoleAuthenticator`, `_registrar_ingreso`, `_mintear_token_estudiante`), `backend/internal/handler/ingresoHandler.go:25-46`, `backend/internal/handler/metricsTokenHandler.go:41-76`, tabla `estudiantes` (`database/schema_v2.sql:157-170`). |

### `RF-02` — Aprovisionamiento Dinámico de Contenedor por Usuario e Imagen según Rol

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B1` · Transversal |
| **Actor(es)** | JupyterHub, Estudiante, Docente |
| **Descripción** | El sistema debe instanciar un contenedor Docker efímero (`remove=True`) por usuario utilizando la imagen segregada según rol (`IMAGEN_ALUMNO` o `IMAGEN_DOCENTE`), conectado a `moodle_jupyter_net`, con un volumen persistente individual `ava-trabajo-{username}:/home/jovyan/work`. Solo el contenedor del instructor debe montar el volumen `nbgrader_shared:/srv/nbgrader`. Antes de crear el contenedor, debe esperar la eliminación completa del contenedor previo homónimo (forzando borrado tras `10 s`, timeout máximo `90 s`). |
| **Entradas / Salidas** | Entrada: `auth_state` cifrado del Hub y rol determinado en `RF-01`. Salida: contenedor operativo con `STUDENT_METRICS_TOKEN` (alumno) o `METRICS_DOCENTE_TOKEN` (docente), `NBEXCHANGE_URL` y `JUPYTERHUB_SINGLEUSER_APP=jupyter_server.serverapp.ServerApp` (alumno). |
| **Criterios de Aceptación** | `CA-RF02.1`: Al detener y reiniciar sesión (*Stop → Start*) no ocurre error Docker `409 name already in use`.<br>`CA-RF02.2`: Los archivos en `/home/jovyan/work` persisten tras recreación o actualización de imagen.<br>`CA-RF02.3`: El contenedor del estudiante carece de `/srv/nbgrader` y `/opt/plantillas`, y `/lab` responde HTTP `404`.<br>`CA-RF02.4`: El arranque en frío respeta `start_timeout = 300 s` y `http_timeout = 180 s`. |
| **Módulos en `/home/bryan/AVA`** | `hub_config/jupyterhub_config.py:19-46, 49-79, 300-445` (`SpawnerAva`, `auth_state_a_env`), `notebook/Dockerfile`, `notebook/Dockerfile.docente`, `notebook/jupyter_server_config.py:29-42`. |

### `RF-03` — Compilación Declarativa y Verificación Automatizada de Cuadernillos Autocontenidos

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brechas `B2`, `B3` · `mCC87`, `mCP17`, `mCC103` |
| **Actor(es)** | Docente / Equipo Autor |
| **Descripción** | El sistema debe compilar cada cuadernillo desde código fuente Python declarativo (`semana_XX/generador.py` y `contenido.py`) en un único archivo `.ipynb` autocontenido, incrustando el motor pedagógico (`ava_motor.py`, `pseudo_uis.py`), diagramas SVG y pistas comprimidos con `zlib + base64` dentro de la celda etiquetada `ava-motor`. Asimismo, debe actualizar `competencias.json` (preservando IDs retirados para el histórico), validar contratos de `nbgrader`, coherencia de puntos/minutos y ejecutar verificación dual (solución pasa / plantilla falla) deshabilitando caché `.pyc` (`sys.dont_write_bytecode = True`). |
| **Entradas / Salidas** | Entrada: `notebook/cuadernillos/semana_XX/{generador.py, contenido.py}`. Salida: `notebook/notebook_semana/semana_XX/cuadernillo.ipynb`, `notebook/cuadernillos/competencias.json` actualizado y código de salida `0` o `1`. |
| **Criterios de Aceptación** | `CA-RF03.1`: `build.py` verifica pares `ejercicio_N` ↔ `test_ejercicio_N` únicos, `points > 0`, prefijo `test_`, presencia de `metadata.tutor_ia`, consistencia del total de puntos del banner y coherencia de minutos (`±max(5, 15 %)` frente a `estimar_tiempo.py`).<br>`CA-RF03.2`: `build.py` bloquea con error cualquier ejercicio que declare `> 2` microcompetencias (`RC-05`).<br>`CA-RF03.3`: `verificar.py` comprueba que todas las celdas ejecutables del cuerpo corran sin errores (salvo celdas marcadas `error-sembrado`), que cada **solución** pase pruebas visibles y ocultas, y que cada **plantilla vacía** falle (evitando ejercicios regalados), registrando el código en `linecache` para que `sin_usar()` inspeccione el AST real.<br>`CA-RF03.4`: Los 12 cuadernillos actuales (`semana_01`–`semana_12`, 44 ejercicios calificables, 370 pts) construyen y pasan verificación en verde. |
| **Módulos en `/home/bryan/AVA`** | `notebook/cuadernillos/constructor.py` (`Cuadernillo`, `arranque`, `_texto_competencias`, `ejercicio`), `notebook/cuadernillos/build.py:149-314` (`validar`, `main`), `notebook/cuadernillos/verificar.py:100-225`, `notebook/cuadernillos/estimar_tiempo.py:37-114`, `notebook/cuadernillos/competencias.json`. |

### `RF-04` — Publicación, Ventana Horaria y Distribución HTTP con Versionado `_v2`

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B3` · Transversal |
| **Actor(es)** | Docente, Estudiante, `nbexchange` |
| **Descripción** | El sistema debe permitir al docente publicar (`liberar`) cuadernillos generados en el servicio HTTP `nbexchange 2.0.2` con ventana horaria opcional ISO 8601 (`abre`, `cierra`), marca de activación (`--sin-activar` para correcciones sin alterar la semana vigente) y huella `SHA-256[:12]`. El contenedor del estudiante debe descargar automáticamente las liberaciones en ventana al arrancar y al abrir `/panel`, sin sobrescribir ni borrar jamás el trabajo previo: si el contenido cambió, debe entregar la nueva versión como `<id>_v2.ipynb` (sucesivamente `_vN`), y solo archivar tareas retiradas tras `15 minutos` continuos de ausencia (`ESPERA_RETIRADA`). |
| **Entradas / Salidas** | Entrada: `publicar-cuadernillo <tarea> [abre] [cierra] [--sin-activar]`. Salida: `release/<tarea>/ava_publicacion.json`, artefacto en `nbexchange`, archivos `/home/jovyan/work/<id>[_vN].ipynb`, `inicio.ipynb`, `.ava_publicados.json` y `.ava_versiones.json`. |
| **Criterios de Aceptación** | `CA-RF04.1`: `UsuarioAva` en `nbexchange` resuelve identidad por `user_id` numérico de LTI (vía `/hub/api/users/<nombre>` con scope `admin:auth_state`) y rechaza peticiones sin token o de cursos ajenos con `403`.<br>`CA-RF04.2`: Si el docente republica una tarea con hash `SHA-256` diferente, el alumno conserva intacto su `<id>.ipynb` y recibe `<id>_v2.ipynb`.<br>`CA-RF04.3`: Si una tarea desaparece brevemente (`<15 min`) durante la operación *retirar → liberar* de `nbexchange`, el cuadernillo **no** se mueve a `archivados/`.<br>`CA-RF04.4`: Si `cierra < abre` o una fecha ISO es inválida, `publicar-cuadernillo` aborta con error explícito; fechas sin zona horaria avisan que se interpretan en UTC (Colombia es `-05:00`).<br>`CA-RF04.5`: Si `nbexchange` no responde temporalmente, `entregar_cuadernillo.py` mantiene la copia local en disco sin bloquear el acceso. |
| **Módulos en `/home/bryan/AVA`** | `nbexchange/nbexchange_config.py:45-192` (`UsuarioAva`), `notebook/publicar_cuadernillo.py:45-136`, `notebook/entregar_cuadernillo.py:1-100`, `notebook/nbexchange_cliente/ava.py`, `notebook/nbexchange_cliente/exchange.py`. |

### `RF-05` — Ejecución de Pseudocódigo UIS, Diagnóstico `PS01`–`PS14`, Trazas y Traducción a Python

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B2` · `mCC87`, `mCP17` |
| **Actor(es)** | Estudiante |
| **Descripción** | El sistema debe ejecutar algoritmos escritos en pseudocódigo formato UIS dentro del cuadernillo sin exponer *tracebacks* crudos de Python, emitiendo diagnósticos pedagógicos estructurados (`PS01`–`PS14`) con línea, columna, explicación de causa y sugerencia de corrección. Debe soportar entradas predefinidas (`entradas=[...]`), límite de `10 000` pasos contra ciclos infinitos, generación de diagramas de flujo SVG, tabla de prueba de escritorio (traza paso a paso) y traducción 1:1 a Python. |
| **Catálogo `PS01`–`PS14`** | `PS01`: variable inexistente o vacía · `PS02`: uso de `=` en lugar de `<-` · `PS03`: bloque abierto sin cierre · `PS04`: incompatibilidad de tipo (`Entero`/`Real`/`Cadena`/`Logico`) · `PS05`: entradas insuficientes para `Leer` · `PS06`: instrucción/estructura desconocida o no implementada · `PS07`: comillas sin cerrar · `PS08`: división entre cero · `PS09`: ciclo infinito (`>10 000` pasos o `Con Paso 0`) · `PS10`: falta palabra clave (`Entonces`/`Hacer`) · `PS11`: intento de reasignar `Constante` · `PS12`: paréntesis desbalanceados · `PS13`: ausencia de cabecera `Algoritmo <nombre>` · `PS14`: identificador inválido (espacios, tildes o palabras de estructura). *(Además `PS00` interno para fallos no catalogados).* |
| **Criterios de Aceptación** | `CA-RF05.1`: Cada error `PS01`–`PS14` retorna objeto `Error` con código, línea, qué pasó, por qué y cómo arreglarlo en español, sin lanzar excepción cruda Python al estudiante.<br>`CA-RF05.2`: Un bucle `Mientras` infinito o `Para ... Con Paso 0` se interrumpe con `PS09` sin colgar el kernel.<br>`CA-RF05.3`: `ejecutar_pseudo` soporta modo no interactivo reproducible (`usar_entradas` / lista `entradas`) para celdas autocalificadas. |
| **Módulos en `/home/bryan/AVA`** | `notebook/cuadernillos/motor/pseudo_uis.py` (`_ps01`–`_ps14`, líneas `343-965`, `MAX_PASOS = 10_000`, `usar_entradas` línea `4013`), `notebook/cuadernillos/diagramas/render.py`. |

### `RF-06` — Práctica Formativa Gamificada, Pistas, Validación `SHA-256` e Inspección `AST`

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B3` · `mCC87`, `mCP17`, `mCC103` |
| **Actor(es)** | Estudiante |
| **Descripción** | El sistema debe proveer componentes lúdicos y formativos en el cuadernillo mediante la clase `Motor`: barra de progreso XP, insignias, quices interactivos (`ipywidgets 8.1.8`), problemas tipo Parsons (ordenamiento), hasta 3 pistas escalonadas (`registrar_pistas`, `pista`), radar y cierre de sesión. Adicionalmente, debe proveer validación de predicciones mediante huellas `SHA-256` truncadas con sal `(ejercicio, llave)` (`revisar()`) y verificación de restricciones estructurales mediante análisis del árbol de sintaxis abstracta (`sin_usar()`), impidiendo el uso de construcciones prohibidas incluso en funciones auxiliares o comprensiones. |
| **Criterios de Aceptación** | `CA-RF06.1`: `revisar(ejercicio, respuestas, esperado)` indica **cuáles** llaves fallan y sus pistas sin exponer las respuestas en texto plano dentro de la celda visible.<br>`CA-RF06.2`: `sin_usar(funcion, "for")` detecta `ast.For`, `ast.AsyncFor` y `ast.comprehension` tanto en `funcion` como en sus funciones auxiliares invocadas (`_con_auxiliares`), ignorando apariciones dentro de comentarios o cadenas.<br>`CA-RF06.3`: `sin_usar(funcion, "recursion")` detecta autorreferencia directa, y nombres arbitrarios (`"sum"`, `"sorted"`) detectan nodos `ast.Name` y `ast.Attribute`.<br>`CA-RF06.4`: La celda `ava-motor` se autoejecuta y oculta mediante sonda `user_expressions` desde `custom.js` sin requerir acción manual del alumno. |
| **Módulos en `/home/bryan/AVA`** | `notebook/cuadernillos/motor/ava_motor.py:136-657` (`Motor`, `huella`, `revisar`, `sin_usar`, `_con_auxiliares`), `notebook/custom.js:448-608`. |

### `RF-07` — Entrega Estudiantil, Recolección Docente (Incl. Tardías) y Autocalificación

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B3` · `mCC87`, `mCP17`, `mCC103` |
| **Actor(es)** | Estudiante, Docente, `nbexchange`, `nbgrader` |
| **Descripción** | El sistema debe permitir al estudiante entregar su cuadernillo activo (incluyendo versiones `_vN` resolviendo al código base de tarea) mediante `POST /panel/entregar` hacia `nbexchange`. El docente debe poder recolectar entregas (*Collect*) desde `formgrader` —incluyendo y reportando explícitamente las entregas tardías en vez de descartarlas en silencio—, autocalificar (*Autograde*) ejecutando pruebas visibles y ocultas sobre `gradebook.db`, y liberar retroalimentación HTML (*Release Feedback*), accesible luego por el estudiante en `GET /panel/correccion/<tarea>`. |
| **Entradas / Salidas** | Entrada: entrega `.ipynb` (`≤50 MB`). Salida: registro en `nbexchange` indexado por `user_id` numérico LTI, `submitted/` y `autograded/` en volumen `nbgrader_shared`, calificaciones en `gradebook.db` y HTML de feedback. |
| **Criterios de Aceptación** | `CA-RF07.1`: Un estudiante con `semana_03_v2.ipynb` entrega correctamente bajo la tarea base `semana_03`, quedando constancia en `.ava_entregas.json` y en `nbexchange`.<br>`CA-RF07.2`: El cliente vendorizado `collect.py` recoge entregas posteriores a `duedate` y reporta explícitamente la lista `tardias` al docente.<br>`CA-RF07.3`: Los delimitadores en español (`INICIO SOLUCION`/`FIN SOLUCION`, `INICIO PRUEBAS OCULTAS`/`FIN PRUEBAS OCULTAS`) preservan la firma y andamiaje en `release/` y ocultan los `assert` sumativos hasta el `Autograde`.<br>`CA-RF07.4`: `GET /panel/correccion/<tarea>` valida que el estudiante posea la tarea en disco y refresca el HTML desde `nbexchange` con *fallback* a la copia local. |
| **Módulos en `/home/bryan/AVA`** | `notebook/panel_bridge.py:767-843` (`EntregarHandler`, `CorreccionHandler`), `notebook/nbexchange_cliente/submit.py`, `notebook/nbexchange_cliente/collect.py:91-188`, `notebook/nbexchange_cliente/release_feedback.py`, `notebook/nbexchange_cliente/fetch_feedback.py`, `notebook/nbgrader_config.py:70-88`. |

```mermaid
stateDiagram-v2
    [*] --> Fuente: build.py + verificar.py
    Fuente --> Generado: formgrader Generate (sin soluciones/ocultas)
    Generado --> Publicado: publicar-cuadernillo (nbexchange + ventana)
    Publicado --> EnTrabajo: entregar-cuadernillo (id.ipynb / id_v2.ipynb)
    EnTrabajo --> Entregado: POST /panel/entregar (reentregable)
    Entregado --> Recolectado: Collect (incluye tardías reportadas)
    Recolectado --> Calificado: Autograde (gradebook.db + pruebas ocultas)
    Calificado --> SincronizadoAVA: admin_bridge -> POST /internal/notas
    SincronizadoAVA --> FeedbackLiberado: Release Feedback -> /panel/correccion
    Publicado --> Archivado: Ausencia continua > 15 min
```

### `RF-08` — Sincronización Automática de Notas a PostgreSQL y Persistencia LTI Basic Outcomes

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B6` · Transversal |
| **Actor(es)** | Docente, `admin_bridge.py`, Backend Go, PostgreSQL |
| **Descripción** | Al completar exitosamente un *Autograde* en `formgrader`, `admin_bridge.py` debe disparar en segundo plano (`threading.Thread` demonio) la función `registrar_notas.registrar(tarea)`, leyendo `gradebook.db` y enviando el lote a `POST /internal/notas` con `origen = 'nbgrader'` y `METRICS_DOCENTE_TOKEN`. El backend debe ejecutar un `UPSERT` idempotente en `cuadernillo_notas` (preservando la columna `enviado_a_moodle_en` para auditoría de sincronización futura con Moodle). Adicionalmente, el sistema debe conservar `lis_result_sourcedid` y `lis_outcome_service_url` en `estudiantes`, **manteniendo deshabilitado el envío final `replaceResult` al gradebook compartido de Moodle** hasta que la institucionalización cubra al 100 % del curso (`RC-07`). |
| **Entradas / Salidas** | Entrada: `{course_id, cuadernillo_id, origen: "nbgrader", notas: [{student_id, puntos_obtenidos, puntos_maximos}]}`. Salida: HTTP `200` con `{message, cuadernillo_id, guardadas}`. |
| **Criterios de Aceptación** | `CA-RF08.1`: Tras pulsar *Autograde* con éxito, `cuadernillo_notas` se actualiza sin bloquear la respuesta HTTP de `formgrader`.<br>`CA-RF08.2`: Recalificar un cuadernillo no duplica filas gracias a `UNIQUE (course_id, cuadernillo_id, student_id)`.<br>`CA-RF08.3`: El backend rechaza con `400` notas fuera de rango (`puntos_obtenidos < 0`, `puntos_maximos < 0` o `puntos_obtenidos > puntos_maximos`) y con `403` si `course_id` no coincide con el token del docente.<br>`CA-RF08.4`: El docente dispone de botón manual «Subir notas» (`POST /ava-admin/registrar-notas`) y CLI `registrar-notas <tarea>` para reintentos.<br>`CA-RF08.5`: La tabla `estudiantes` almacena `lis_result_sourcedid` y `lis_outcome_service_url`, y `cuadernillo_notas.enviado_a_moodle_en` permanece `NULL` mientras no se active la publicación hacia Moodle (`RC-07`). |
| **Módulos en `/home/bryan/AVA`** | `notebook/admin_bridge.py:78-162` (`NotasHandler`, `_subir_notas_en_segundo_plano`, `_enganchar_autograde`), `notebook/registrar_notas.py:80-164`, `backend/internal/handler/notasHandler.go:40-115`, `backend/internal/repository/notasRepository.go`, tablas `cuadernillo_notas` y `estudiantes` (`database/schema_v2.sql:135-170`). |

### `RF-09` — Captura Silenciosa de Intentos, Buffer de Errores y Abandonos `sin_validar`

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B5` · `mCC87`, `mCP17`, `mCC103` |
| **Actor(es)** | Estudiante (`custom.js`), `metrics_bridge.py`, Backend Go |
| **Descripción** | `custom.js` debe escuchar `execute.CodeCell` y `finished_execute.CodeCell`, acumular errores de celdas de solución en `localStorage` por ejercicio y enviar cada ejecución de celda `test_*` a `POST /nbgrader-metrics/evento` (con cabecera `X-XSRFToken`), que lo reenvía asíncronamente a `POST /api/exercises/attempts` con `Authorization: Bearer <STUDENT_METRICS_TOKEN>`. En el evento `beforeunload`, si quedan errores sin validar, debe emitir un evento con `validation_result = 'sin_validar'` vía `navigator.sendBeacon` adjuntando `_xsrf` en query string. La ingesta debe ser *append-only* y transaccional (`exercise_attempts` + `attempt_errors`), sin FK rígida al catálogo de ejercicios. |
| **Criterios de Aceptación** | `CA-RF09.1`: El backend acepta únicamente `validation_result ∈ {'passed', 'failed', 'sin_validar'}` y exige `exercise_id`, `attempt_at` y `timestamp` no nulos en cada error (`400` en caso contrario).<br>`CA-RF09.2`: Si el puente retorna error (`403`/`502`), `custom.js` reencola `errores_acumulados` en `localStorage` delante de los nuevos errores (`RNF-04`).<br>`CA-RF09.3`: Al cerrar/recargar pestaña con errores pendientes, `sendBeacon` persiste un registro `sin_validar` y limpia el buffer.<br>`CA-RF09.4`: `IdentidadVerificada(c)` sobrescribe `student_id` y `course_id` con los claims del token HMAC, ignorando cualquier valor falsificado en el cuerpo JSON.<br>`CA-RF09.5`: Un intento de un ejercicio aún no etiquetado en `ejercicio_competencias` se guarda igual (HTTP `201`) emitiendo solo aviso en log. |
| **Módulos en `/home/bryan/AVA`** | `notebook/custom.js:200-430` (`flush_errores_pendientes`, `on_finished_execute`), `notebook/metrics_bridge.py:72-180` (`MetricsEventoHandler`), `backend/internal/handler/exerciseHandler.go:42-125`, `backend/internal/service/exerciseAttempsService.go`, tablas `exercise_attempts` y `attempt_errors` (`database/schema_v2.sql:18-55`). |

### `RF-10` — Asistencia Conversacional con Tutor IA Socrático

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B4` · `mCC87`, `mCP17`, `mCC103` |
| **Actor(es)** | Estudiante, `tutor_ia.js`, `tutor_bridge.py`, Backend Go, Google Gemini API |
| **Descripción** | El sistema debe incrustar un panel lateral de chat socrático dentro del cuadernillo. `tutor_ia.js` solo puede extraer como contexto el enunciado Markdown inmediatamente anterior y el código de la celda de solución, bloqueando explícitamente cualquier celda de prueba (`grade:true`, `test_*`, `INICIO PRUEBAS OCULTAS` o `assert `). `tutor_bridge.py` debe imponer un tope de **5 preguntas por cuadernillo** (persistido en `/home/jovyan/work/.ava_tutor/estado.json`), serializar solicitudes concurrentes (`tomar`/`soltar`), recortar tamaños máximos (`2000` mensaje, `4000` contexto/historial), reenviar a `POST /api/exercise/tutorIA` y ocultar el bloque interno de estado antes de mostrar la respuesta al alumno. `BuildTutorPrompt` debe construir la instrucción socrática en bucle de 5 pasos prohibiendo entregar código de solución. |
| **Criterios de Aceptación** | `CA-RF10.1`: Si el cursor está sobre o tras una celda que contiene `assert `, `INICIO PRUEBAS OCULTAS` o `grade_id` que inicia con `test_`, `contexto_del_ejercicio()` retorna cadena vacía (`""`).<br>`CA-RF10.2`: La 6.ª pregunta en un mismo cuadernillo es rechazada con HTTP `429`; si una consulta falla (Gemini `503`/red), **no** se descuenta de la cuota.<br>`CA-RF10.3`: Dos clics simultáneos devuelven HTTP `409` al segundo evitando condición de carrera sobre el cupo.<br>`CA-RF10.4`: El bloque «Estado para la siguiente interacción / Estado de la sesión» se almacena como memoria del siguiente turno pero **no** se renderiza al estudiante (`_quitar_bloque_estado`).<br>`CA-RF10.5`: El límite sobrevive a reinicio/recreación del contenedor gracias al volumen `/home/jovyan/work/.ava_tutor/estado.json`. |
| **Módulos en `/home/bryan/AVA`** | `notebook/tutor_ia.js:90-147`, `notebook/tutor_bridge.py:47-390` (`_Estado`, `_quitar_bloque_estado`, `TutorEstadoHandler`, `TutorPreguntaHandler`), `backend/internal/handler/tutorHub.go:13-68` (`ChatHandler`), `backend/pkg/tutor/prompt.go:91-107` (`BuildTutorPrompt`), `backend/pkg/tutor/connectionGeminiApi.go:68-128`. |

### `RF-11` — Micro-Valoración Estudiantil por Cuadernillo (Incl. Casos Sin Entrega)

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **S** (*Should*) · Brecha `B5` · Transversal |
| **Actor(es)** | Estudiante, `panel_bridge.py`, Backend Go |
| **Descripción** | El sistema debe permitir a todo estudiante —haya entregado o no— valorar cada cuadernillo en `GET/POST /panel/valorar/<codigo>` con: percepción de aprendizaje (`rating` 1–5 obligatorio), dedicación total incluyendo trabajo fuera de Jupyter (`tiempo` 1–4 opcional: `<1h`, `1-2h`, `2-4h`, `>4h`), principal obstáculo en lista cerrada (`freno ∈ {'enunciado', 'concepto', 'sintaxis', 'error', 'tiempo', 'nada'}`) y comentario libre (`≤1000` chars). El servidor debe completar `entregado` (`bool`), `origen = 'panel'` y `submitted_at` UTC, y enviar vía `metrics_bridge.enviar_evento_sincrono` a `POST /api/cuadernillos/ratings` (UPSERT idempotente por curso/cuadernillo/estudiante). |
| **Criterios de Aceptación** | `CA-RF11.1`: Un estudiante sin entrega puede enviar su valoración y queda registrado `entregado = FALSE`, separando ambas poblaciones en la vista `cuadernillo_rating_summary` (`de_entregas` vs `de_no_entregas`).<br>`CA-RF11.2`: `rating` fuera de `1..5`, `tiempo` fuera de `1..4` o `freno` fuera de la lista cerrada responden HTTP `400`.<br>`CA-RF11.3`: `ValorarHandler` valida el token `_xsrf` incluso en `POST` de formulario HTML estándar (incluyendo lectura directa del cuerpo crudo `_xsrf_del_cuerpo`), evitando los falsos `403` de doble verificación en JupyterHub.<br>`CA-RF11.4`: Reenviar una valoración actualiza el registro existente sin duplicar (`UNIQUE (course_id, cuadernillo_id, student_id)`). |
| **Módulos en `/home/bryan/AVA`** | `notebook/panel_bridge.py:845-1003` (`ValorarHandler`, `_enviar_valoracion`), `notebook/metrics_bridge.py:183-233`, `backend/internal/handler/cuadernilloRatingHandler.go:22-106`, `backend/internal/models/cuardenilloRating.go`, `database/migracion_v4.sql`. |

### `RF-12` — Panel Unificado del Estudiante (`/panel`)

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B5` · `mCC87`, `mCP17`, `mCC103` |
| **Actor(es)** | Estudiante |
| **Descripción** | El sistema debe servir como pantalla inicial (`default_url = '/panel'`) un panel HTML autenticado desde el propio contenedor del alumno que refresque las entregas nuevas de `nbexchange`, liste sus cuadernillos (marcando «Esta semana»), permita abrir, entregar y ver feedback HTML, enlace a la micro-valoración, y consulte `GET /api/mi-progreso` usando el token en el lado servidor (sin exponerlo al navegador) para mostrar únicamente la nota oficial (`origen = 'nbgrader'`) y su avance por microcompetencias en alcance. |
| **Criterios de Aceptación** | `CA-RF12.1`: `GET /api/mi-progreso` toma estudiante y curso exclusivamente de `IdentidadVerificada(c)` (`401` si faltan), impidiendo leer datos de terceros vía query params.<br>`CA-RF12.2`: `STUDENT_METRICS_TOKEN` nunca aparece en HTML ni JavaScript enviado al navegador.<br>`CA-RF12.3`: Si `api_go` no responde, `/panel` renderiza igualmente la lista de cuadernillos locales marcando la analítica como no disponible (`RNF-04`).<br>`CA-RF12.4`: Peticiones sin sesión a `/user/<correo>/panel` son rechazadas por `@web.authenticated`. |
| **Módulos en `/home/bryan/AVA`** | `notebook/panel_bridge.py:745-765` (`PanelHandler`), `backend/internal/handler/progresoHandler.go:26-57` (`MiProgresoHandler`), `backend/internal/repository/progresoRepository.go`. |

### `RF-13` — Panel Analítico Docente (`/panel-docente`) con Cruce de 4 Fuentes

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B5` · `mCC87`, `mCP17`, `mCC103` |
| **Actor(es)** | Docente |
| **Descripción** | El sistema debe ofrecer al instructor un panel en `/panel-docente` (más `/panel-docente/estudiante/<sid>` y JSON `/panel-docente/api/estudiante/<sid>`) que cruce en vivo **4 fuentes**: (1) backend Go/PostgreSQL (estudiantes, intentos, errores, valoraciones, frenos, comentarios, notas subidas y salud), (2) `nbexchange` (publicados, quién lo trajo y quién lo entregó), (3) sistema de archivos `nbgrader` (`source/`, `release/`, `submitted/`, `autograded/`) y (4) `gradebook.db` abierto en **solo lectura** (evitando contención de *lock* con `Autograde`). Debe presentar distribución de niveles `N1`/`N2`/`N3` (y *sin evidencia*), malentendidos frecuentes, alumnos en riesgo, frenos reportados y ficha individual por ejercicio y semana (`?cuadernillo=...`). |
| **Criterios de Aceptación** | `CA-RF13.1`: Solo se registra si `ALUMNO_ROL == "instructor"`, y `PanelHandler`/`FichaHandler` validan `cursoValido`, `estudianteValido` y `CursoAutorizado(c, curso)` (`403` si otro curso).<br>`CA-RF13.2`: Un fallo en una de las 13 subconsultas de `PanelHandler` o en una fuente externa añade el bloque a `no_disponible` sin tumbar el resto de la pantalla.<br>`CA-RF13.3`: Las competencias con `en_alcance = FALSE` (incluyendo `mCP88`/`I7`) nunca muestran nivel `N1/N2/N3`; muestran el motivo explícito de exclusión.<br>`CA-RF13.4`: El listado del curso y la ficha individual pasan exactamente por la misma función `nivelDe()` para garantizar consistencia total de cifras. |
| **Módulos en `/home/bryan/AVA`** | `notebook/panel_docente_bridge.py:1-59, 2462-2548` (`PanelDocenteHandler`, `FichaHandler`, `EstudianteDetalleHandler`), `backend/internal/handler/panelDocenteHandler.go:43-241`, `backend/internal/repository/panelDocenteRepository.go`, `backend/internal/repository/estudiantesRepository.go`. |

### `RF-14` — Congelación de Cortes Evaluativos (`pre`/`post`) en Instantáneas JSONB

| Atributo | Especificación |
|---|---|
| **Prioridad / Brecha / MC** | **M** · Brecha `B5` · `mCC87`, `mCP17`, `mCC103` |
| **Actor(es)** | Docente / Investigador |
| **Descripción** | El sistema debe permitir al docente congelar explícitamente mediante `POST /panel-docente/corte` → `POST /internal/curso/:curso/corte` el estado actual de microcompetencias de todos los estudiantes (excluyendo roles `instructor`/`docente`) bajo una etiqueta (`≤60` caracteres Unicode, p. ej. `pre`, `post`, `corte 1`). Cada fila en `corte_competencia` debe almacenar `nivel` (`1..3` o `NULL`), las señales crudas (`vistos`, `resueltos`, `intentos`, `fallos`, `abandonos`) y los umbrales vigentes en `JSONB` para reproducibilidad o recálculo futuro. |
| **Criterios de Aceptación** | `CA-RF14.1`: Nunca se escribe un corte desde un `GET` ni por trigger automático; solo por acción explícita `POST` autenticada con cabecera `X-XSRFToken`.<br>`CA-RF14.2`: La validación de longitud usa conteo de runas (`utf8.RuneCountInString <= 60`), permitiendo tildes hasta 60 caracteres reales.<br>`CA-RF14.3`: El JSONB `umbrales` persiste `{minimo_evidencia, cobertura_n3, cobertura_n2, costo_n3, abandonos_n3}` vigentes al momento del corte.<br>`CA-RF14.4`: La unicidad `(course_id, student_id, competencia_id, etiqueta)` impide duplicados inconsistentes y `nivel IS NULL` distingue *sin evidencia / fuera de alcance* de `N1`. |
| **Módulos en `/home/bryan/AVA`** | `notebook/panel_docente_bridge.py:2551-2590` (`CorteHandler`), `backend/internal/handler/panelDocenteHandler.go:267-351`, `backend/internal/repository/estudiantesRepository.go:548`, tabla `corte_competencia` (`database/migracion_v5.sql:177-196`). |

### 6.2 Diagrama de Secuencia — Flujo Crítico (LTI → Telemetría → Tutor IA → Autograde)

```mermaid
sequenceDiagram
    participant M as Moodle-UIS
    participant H as JupyterHub (LTI 1.1)
    participant A as Backend Go (api_go)
    participant DB as PostgreSQL 16
    participant C as Contenedor Alumno (nbclassic)
    participant G as Google Gemini API
    participant D as Contenedor Docente (formgrader)

    M->>H: POST /hub/lti/launch (OAuth 1.0a HMAC-SHA1)
    H->>A: POST /internal/lti/ingreso (Token Maestro)
    A->>DB: UPSERT estudiantes (incl. lis_result_sourcedid)
    H->>A: POST /internal/lti/mint-metrics-token (Token Maestro)
    A-->>H: metricstoken (HMAC-SHA256, 24h)
    H->>C: Spawn Docker (768M, volumen ava-trabajo, token)
    C->>A: POST /api/exercises/attempts (via metrics_bridge + Bearer)
    A->>DB: INSERT exercise_attempts + attempt_errors (TX)
    C->>A: POST /api/exercise/tutorIA (sin assert, cupo <=5)
    A->>G: GenerateContent (gemini-3.5-flash -> failover 500 ms lite)
    G-->>A: Respuesta socrática + estado interno
    A-->>C: Respuesta (tutor_bridge recorta bloque estado)
    D->>D: Collect (incl. tardías) + Autograde (gradebook.db)
    D->>A: POST /internal/notas (admin_bridge + rol=docente)
    A->>DB: UPSERT cuadernillo_notas (enviado_a_moodle_en = NULL)
```

---

## 7. Catálogo Detallado de Requerimientos No Funcionales (`RNF-01`–`RNF-10`)

| ID | Categoría (ISO/IEC 25010) | Especificación y Métrica Objetivo | Criterios de Aceptación Verificables | Implementación Verificada |
|---|---|---|---|---|
| **`RNF-01`** | **Usabilidad** | Acceso SSO en 1 clic desde Moodle-UIS sin instalación local ni creación de cuentas adicionales; carga automática y oculta del motor pedagógico (`ava-motor`); ayuda contextual en español dentro de `formgrader` explicando el orden seguro (*Generate → Release → Collect → Autograde*) y botones de administración. | `CA-RNF01.1`: El alumno abre su cuadernillo sin ejecutar manualmente celdas de instalación ni login adicional.<br>`CA-RNF01.2`: `custom.js` dispara la celda `ava-motor` por sonda `user_expressions`.<br>`CA-RNF01.3`: `formgrader_ayuda.js` se inyecta de forma defensiva sin romper `formgrader 0.8.5`. | `hub_config/jupyterhub_config.py`, `notebook/custom.js:448-608`, `notebook/formgrader_ayuda.js`, `notebook/parchar_formgrader.py`. |
| **`RNF-02`** | **Eficiencia de Desempeño y Capacidad** | Cuotas estrictas de memoria por contenedor (`768M` alumno / `1536M` docente) para contener bucles infinitos sin afectar al resto del aula; liberación automática de contenedores tras `3600 s` (`1 h`) de inactividad revisando cada `300 s` (`5 min`); tope de subida de `50 MB` en `nbexchange`. | `CA-RNF02.1`: Un proceso alumno que exceda `768M` es terminado por OOM sin afectar otros contenedores.<br>`CA-RNF02.2`: `jupyterhub_idle_culler` con rol mínimo `list-and-cull` apaga sesiones inactivas `>3600 s` preservando `/home/jovyan/work`.<br>`CA-RNF02.3`: Pico real medido con `pandas 2.2.3`/`NumPy`/`matplotlib 3.9.2` (DataFrame `5000x8`): `98 MB` (`12,7 %` de la cuota de `768M`). | `hub_config/jupyterhub_config.py:352-370, 520-557`, `docker-compose.yml:108`, `notebook/Dockerfile:35-44`. |
| **`RNF-03`** | **Fiabilidad / Disponibilidad (LLM)** | Control de concurrencia sobre el pool de claves Gemini mediante canal semáforo Go (`cap = 2`) con cancelación vinculada a `ctx.Done()`, y conmutación automática (*failover*) en `500 ms` desde `gemini-3.5-flash` hacia `gemini-3.5-flash-lite` solo ante errores transitorios (`UNAVAILABLE`, `RESOURCE_EXHAUSTED`, `HIGH DEMAND`, `503`, `429`), evitando bloquear el inicio de `api_go` si faltan claves. | `CA-RNF03.1`: Sin claves válidas, `api_go` arranca y solo `/api/exercise/tutorIA` responde `503`.<br>`CA-RNF03.2`: Ante `503`/`429` del modelo primario, conmuta en `500 ms` al modelo alterno; ante error no transitorio (clave inválida/404), corta inmediatamente sin ocultar la causa.<br>`CA-RNF03.3`: Saturación de ambos modelos retorna `503` claro sin descontar pregunta. | `backend/pkg/tutor/clientInit.go:14-66`, `backend/pkg/tutor/connectionGeminiApi.go:42-128`, `backend/internal/handler/tutorHub.go:25-66`. |
| **`RNF-04`** | **Resiliencia y Degradación Elegante** | Ningún fallo de analítica, `api_go` o `nbexchange` debe impedir al estudiante abrir o trabajar sus cuadernillos ni provocar pérdida silenciosa de telemetría. Reencolamiento automático de errores en `localStorage` y dibujo parcial por bloques en `/panel` y `/panel-docente`. | `CA-RNF04.1`: Si `metrics_bridge` retorna `403`/`502`, `custom.js` reinyecta los errores al frente del buffer en `localStorage`.<br>`CA-RNF04.2`: Si `api_go` está caído, `/panel` muestra las copias locales y `/panel-docente` muestra las fuentes de disco marcando el bloque faltante.<br>`CA-RNF04.3`: Fallo en `_registrar_ingreso` no aborta el spawn del estudiante. | `notebook/custom.js:383-391`, `notebook/panel_bridge.py:13-16`, `notebook/panel_docente_bridge.py:21-24`, `backend/internal/handler/panelDocenteHandler.go:54-137`. |
| **`RNF-05`** | **Seguridad de Red y Aislamiento** | Segmentación en dos redes Docker: `moodle_jupyter_net` (Caddy, Hub, `nbexchange`, `api_go`, contenedores de usuario) y `backend_db_net` con **`internal: true`** (solo `api_go` y `postgres-database`, sin salida a Internet). Cero puertos internos expuestos al host (`api_go` y `nbexchange` sin `ports:`) frente al bypass de `ufw` por reglas `iptables` de Docker; PostgreSQL ligado exclusivamente a loopback `127.0.0.1:5436`. | `CA-RNF05.1`: Desde el host externo no responden puertos `8080`, `9000` ni `5432`/`5436`.<br>`CA-RNF05.2`: Ni `jupyterhub` ni los contenedores de estudiante pueden abrir TCP directo hacia `postgres-database:5432`.<br>`CA-RNF05.3`: Solo `proxy_caddy` publica `80`/`443` (modo público) o `127.0.0.1:8081` (modo túnel). | `docker-compose.yml:1-174`, `servidor/docker-compose.tunel.yml:1-27`. |
| **`RNF-06`** | **Seguridad de Integridad y Segregación de Roles** | Separación física de imágenes Docker: `Dockerfile.docente` añade `/opt/plantillas` y `competencias.json` sobre `Dockerfile`; el alumno nunca contiene esas capas (ni siquiera borradas con `RUN rm`). Bloqueo de terminal y raíz `/home/jovyan/work` en alumno; rutas `/ava-admin/*` y `/panel-docente/*` solo registradas para instructor; destrucción obligatoria del contenedor si cambia el rol LTI. | `CA-RNF06.1`: Inspección de capas e imagen `mi_imagen_jupyterlab:latest` confirma ausencia de `/opt/plantillas` y soluciones.<br>`CA-RNF06.2`: En contenedor alumno `c.ServerApp.terminals_enabled = False` y `/ava-admin/*` devuelve `404`.<br>`CA-RNF06.3`: Al degradar/promover rol LTI en Hub, `LTIRoleAuthenticator` detiene y elimina el contenedor previo antes del nuevo spawn. | `notebook/Dockerfile:139-151`, `notebook/Dockerfile.docente:1-25`, `notebook/jupyter_server_config.py:29-42`, `hub_config/jupyterhub_config.py:128-162`, `notebook/admin_bridge.py:201-204`. |
| **`RNF-07`** | **Autenticación e Integridad Criptográfica Interna** | Tokens `metricstoken` propios formato `base64url(JSON claims).base64url(HMAC-SHA256)` con expiración (`24 h` por defecto) verificados en tiempo constante (`hmac.Equal`). Token maestro `METRICS_API_TOKEN` restringido al Hub y comparado con `subtle.ConstantTimeCompare`. Autorización por curso (`CursoAutorizado`) en rutas `/internal/*` de docente e identidad forzada desde claims (`IdentidadVerificada`) en `/api/*`. | `CA-RNF07.1`: `go test ./internal/auth/` valida `TestMintYVerify`, `TestFirmaDetectaManipulacion`, `TestOtroSecretoNoValida`, `TestTokenExpirado`, `TestFormatosInvalidos`, `TestSinSecreto`, `TestRolDocente`.<br>`CA-RNF07.2`: Un token de alumno es rechazado (`401`) en `/internal/*` y un token docente del curso `A` recibe `403` al consultar el curso `B`.<br>`CA-RNF07.3`: Un `POST /api/exercises/attempts` con `student_id` falsificado se guarda bajo el `sid` del token. | `backend/internal/auth/metricstoken.go:1-121`, `backend/internal/middleware/metricsauth.go:29-73`, `backend/internal/middleware/tokenmaestro.go:34-111`. |
| **`RNF-08`** | **Seguridad Web Embebida y Cross-Site** | Terminación TLS en borde (Caddy Let's Encrypt o `Tailscale Funnel` con `header_up X-Forwarded-Proto https`), eliminación de `X-Frame-Options` y declaración de `CSP: frame-ancestors 'self' https://lms.uis.edu.co`. Cookies `SameSite=None; Secure` (recomendando lanzamiento en «Ventana nueva» para Safari/bloqueadores de cookies de terceros) y validación CSRF/XSRF en `POST` (`X-XSRFToken`, `_xsrf` en cuerpo/query). | `CA-RNF08.1`: Respuesta HTTP incluye `Content-Security-Policy: frame-ancestors 'self' https://lms.uis.edu.co` y omite `X-Frame-Options`.<br>`CA-RNF08.2`: Un `POST` a `/nbgrader-metrics/evento`, `/ava-admin/*` o `/panel-docente/corte` sin token XSRF o sesión recibe `403`.<br>`CA-RNF08.3`: Modo túnel propaga `X-Forwarded-Proto: https` evitando `401 Invalid oauth_signature` en LTI. | `Caddyfile:1-18`, `servidor/Caddyfile.tunel:1-26`, `hub_config/jupyterhub_config.py:478-491`, `notebook/jupyter_server_config.py:44-59`, `notebook/panel_bridge.py:854-888`. |
| **`RNF-09`** | **Privacidad y Cumplimiento Normativo** | Custodia soberana de datos académicos e identificadores estudiantiles en PostgreSQL local bajo **Ley Estatutaria 1581 de 2012** y Decreto 1377 de 2013, minimización de datos hacia terceros (Google Gemini API), consentimiento informado y protocolo de anonimización para dataset de investigación (ver Sección 8 completa). | `CA-RNF09.1`: Inventario completo de columnas con PII documentado (Sección 8.2).<br>`CA-RNF09.2`: Cero envío de `email`, `student_id`, `course_id`, notas o `assert` hacia Gemini API (`BuildTutorPrompt`).<br>`CA-RNF09.3`: Remediación planificada para seudonimizar `nombre_estudiante` en `BuildTutorPrompt` y anonimizar exportaciones `OE4`. | `database/schema_v2.sql`, `backend/pkg/tutor/prompt.go`, `notebook/tutor_bridge.py`, `notebook/tutor_ia.js`. |
| **`RNF-10`** | **Portabilidad e Instalabilidad Idempotente** | Despliegue reproducible mediante `servidor/instalar.sh` en dos modos seleccionados automáticamente según `AVA_DOMINIO`: **modo público** (`docker-compose.yml` + Caddy ACME) y **modo túnel** (`docker-compose.yml` + `servidor/docker-compose.tunel.yml` + `Tailscale Funnel`), incluyendo verificación de Docker/RAM/disco, comprobación NTP, modo `--verificar` de solo lectura y carga idempotente del catálogo y mapeo de competencias. | `CA-RNF10.1`: Ejecutar `instalar.sh` repetidamente sobre una instalación existente no borra volúmenes, no duplica filas y deja los servicios en marcha.<br>`CA-RNF10.2`: El script detecta un AVA previo de otra carpeta (`project=ava`) para evitar corrupción de contraseña de PostgreSQL.<br>`CA-RNF10.3`: En modo túnel usa `!override` en Compose para no ocupar puertos `80`/`443` del host. | `servidor/instalar.sh:40-160, 495-560`, `servidor/docker-compose.tunel.yml`, `servidor/diagnostico.sh`, `servidor/GUIA_PROFESOR.md`. |

### 7.1 Diagrama de Aislamiento de Redes Docker (`RNF-05` y `RNF-06`)

```mermaid
flowchart TB
    Internet["Internet / Moodle-UIS (HTTPS)"] --> Caddy["proxy_caddy (80/443 público o 127.0.0.1:8081 túnel)"]

    subgraph Net1["Red Docker: moodle_jupyter_net (bridge)"]
        Caddy --> Hub["jupyterhub:8000 (5.5.1, sin puertos host)"]
        Hub --> Est["Contenedor Estudiante (768M, sin /opt/plantillas, sin terminal)"]
        Hub --> Doc["Contenedor Docente (1536M, /opt/plantillas + nbgrader_shared)"]
        Est --> NbEx["nbexchange:9000 (sin puertos host, SQLite propio)"]
        Doc --> NbEx
        Est --> ApiGo["api_go:8080 (Go 1.25, sin puertos host)"]
        Doc --> ApiGo
        Hub --> ApiGo
    end

    subgraph Net2["Red Docker: backend_db_net (internal: true, sin salida a Internet)"]
        ApiGo --> PG["postgres-db:5432 (loopback 127.0.0.1:5436 solo host)"]
    end

    ApiGo -. "HTTPS saliente (solo Gemini)" .-> Gem["Google Gemini API"]
```

---

## 8. Cumplimiento Normativo — Ley Estatutaria 1581 de 2012 y Decreto 1377 de 2013

Esta sección formaliza la gobernanza de protección de datos personales del AVA conforme a la **Ley Estatutaria 1581 de 2012** (Régimen General de Protección de Datos Personales en Colombia) y su reglamentación en el **Decreto 1377 de 2013** (compilado en el Decreto Único Reglamentario 1074 de 2015).

### 8.1 Principios Rectores Aplicables (Art. 4, Ley 1581 de 2012)

| Principio Legal | Aplicación Concreta en el Diseño del AVA |
|---|---|
| **Legalidad y Finalidad** | Los datos se recolectan únicamente para dos finalidades legítimas, explícitas e informadas: (a) gestión pedagógica y evaluación formativa/sumativa del curso `41333`; (b) evaluación académica agregada y anonimizada del Trabajo de Grado (`OE4`). |
| **Libertad (Consentimiento)** | La participación en la recolección de datos con fines de investigación de grado exige autorización previa, expresa e informada del titular (ver §8.4), separada de su derecho a cursar la asignatura. |
| **Veracidad / Calidad** | La identidad se sincroniza desde Moodle-UIS vía LTI 1.1; los tiempos de intento los sella el servidor (`received_at`, `submitted_at` UTC); las notas oficiales se distinguen de valores provisionales (`origen = 'nbgrader'`). |
| **Transparencia** | El estudiante visualiza su propio progreso, notas y micro-valoraciones en `/panel`, y conoce qué microcompetencias evalúa cada cuadernillo. |
| **Acceso y Circulación Restringida** | `IdentidadVerificada` restringe `/api/mi-progreso` al titular; `CursoAutorizado` restringe `/internal/curso/:curso/*` al docente del curso; PostgreSQL no es accesible desde Internet ni desde contenedores de usuario (`backend_db_net` `internal: true`). |
| **Seguridad y Confidencialidad** | TLS en tránsito, cookies `SameSite=None; Secure`, tokens HMAC-SHA256 verificados en tiempo constante, segregación física de imágenes y secretos fuera de Git (`.env`). |
| **Minimización (Proporcionalidad)** | No se recolectan datos biométricos, socioeconómicos, dirección, teléfono, documento de identidad ni categorías sensibles (Art. 5). El `user_id` de Moodle actúa como clave de cruce en telemetría y `nbexchange`. |

### 8.2 Inventario Tabla por Tabla de Datos Personales y No Personales

#### A. PostgreSQL 16 (`schema_v2.sql`, `migracion_v2.sql`–`migracion_v7.sql`)

| Tabla | Columnas Relevantes | Clasificación de Dato | ¿Contiene PII? | Finalidad y Tratamiento | Retención / Supresión |
|---|---|---|---|---|---|
| `estudiantes` | `nombre`, `email`, `usuario_hub` | **PII directa** | **Sí** | Permitir al docente identificar estudiantes en `/panel-docente` (evitar IDs numéricos ciegos). | Duración del periodo académico + custodia institucional UIS; eliminación de PII directa en dataset `OE4`. |
| `estudiantes` | `course_id`, `student_id` (`user_id` LTI), `rol`, `primer_ingreso`, `ultimo_ingreso`, `ingresos` | Identificador seudónimo / operativo | **Indirecta** | Control de asistencia al AVA, separación de roles (`estudiante`/`instructor`) y cruce relacional. | Periodo académico; `student_id` sustituido por hash en exportación `OE4`. |
| `estudiantes` | `lis_result_sourcedid`, `lis_outcome_service_url` | Credencial/puntero técnico LTI | **Sensible técnica** | Persistidos para eventual retorno de notas `Basic Outcomes` (`RC-07`); no expuestos al navegador ni a terceros. | Purgar tras cierre definitivo de actas del semestre. |
| `exercise_attempts` | `id`, `course_id`, `cuadernillo_id`, `exercise_id`, `student_id`, `attempt_at`, `received_at`, `validation_result`, `puntos_maximos`, `codigo_celda`, `orden` | Dato académico/conductual (seudónimo) | **Indirecta** (vía `student_id`) | Cálculo de avance, detección de abandonos (`sin_validar`) y analítica por microcompetencia. | Periodo + dataset anonimizado (`HMAC(student_id)`). |
| `attempt_errors` | `id`, `attempt_id`, `cell_id`, `error_type`, `error_message`, `occurred_at` | Dato técnico pedagógico | **Potencial baja** (`error_message` podría incluir literales escritos por el alumno) | Diagnóstico de malentendidos y errores frecuentes en `/panel-docente`. | Sanitizar/revisar `error_message` antes de publicar datasets abiertos. |
| `cuadernillo_ratings` | `course_id`, `cuadernillo_id`, `student_id`, `submitted_at`, `rating`, `tiempo`, `freno`, `entregado`, `origen` | Percepción académica (seudónimo) | **Indirecta** (vía `student_id`) | Retroalimentación formativa semanal e instrumento de percepción `OE4`. | Seudonimizable para análisis estadístico. |
| `cuadernillo_ratings` | `comment` (`TEXT`, máx. `1000` chars) | Texto libre del estudiante | **Potencial** (puede contener autoidentificación) | Capturar obstáculos cualitativos del cuadernillo. | Revisión/depuración manual obligatoria antes de anonimización/publicación. |
| `cuadernillo_notas` | `course_id`, `cuadernillo_id`, `student_id`, `puntos_obtenidos`, `puntos_maximos`, `calificado_en`, `origen`, `enviado_a_moodle_en` | Dato académico calificado (seudónimo) | **Indirecta** (vía `student_id`) | Publicación de notas oficiales en `/panel` y `/panel-docente`. | Custodia académica oficial de la EISI-UIS. |
| `corte_competencia` | `course_id`, `student_id`, `competencia_id`, `tomado_en`, `etiqueta`, `nivel`, `vistos`, `resueltos`, `intentos`, `fallos`, `abandonos`, `umbrales` | Instantánea analítica (seudónimo) | **Indirecta** (vía `student_id`) | Evidencia reproducible de cortes `pre`/`post` (`RF-14`). | Dataset anonimizado (`HMAC(student_id)`). |
| `competencias` | `id`, `codigo_anterior`, `descripcion`, `en_alcance` | Diseño curricular | **No** | Catálogo oficial de 7 indicadores del PEP (`I1`–`I7`). | Permanente (público). |
| `ejercicio_competencias` | `cuadernillo_id`, `exercise_id`, `competencia_id` | Diseño curricular | **No** | Mapeo pedagógico ejercicio → microcompetencia (`tope ≤2`). | Permanente (público). |

*Vistas derivadas (`errores_por_competencia`, `senales_competencia`, `exercise_stats`, `exercise_common_errors`, `cuadernillo_rating_summary`, `cuadernillo_rating_frenos`):* no almacenan copias físicas adicionales; las tres últimas producen datos agregados por cuadernillo/ejercicio sin exponer `student_id`.

#### B. Almacenamientos Auxiliares Fuera de PostgreSQL

| Almacén | Ubicación | Datos Personales Contenidos | Control de Acceso |
|---|---|---|---|
| `jupyterhub.sqlite` | Volumen `hub_estado` | Correo institucional (`name`), grupos, `auth_state` cifrado con `JUPYTERHUB_CRYPT_KEY`. | Solo contenedor `jupyterhub`. |
| `nbexchange.sqlite` y `/var/nbexchange/almacen` | Volumen `nbexchange_data` | `user_id` LTI, nombres, archivos `.ipynb` entregados y feedback HTML. | Solo `nbexchange` vía token Hub (`UsuarioAva`). |
| `gradebook.db` | Volumen `nbgrader_shared` | `user_id` LTI, puntajes y metadatos de calificación. | Exclusivo del contenedor docente (solo lectura desde `panel_docente_bridge.py`). |
| Volumen `ava-trabajo-{username}` | `/home/jovyan/work` + `.ava_tutor/estado.json` | Cuadernillos del alumno, `.ava_publicados.json`, contador e historial de último turno del Tutor IA. | Exclusivo del contenedor del titular. |
| `localStorage` (navegador) | Cliente web del estudiante | Buffer temporal de errores pendientes y transcripción visual (`tutor-ia:<path>`, máx. `40` mensajes). | Local al navegador del estudiante; no sale hacia terceros. |

### 8.3 Flujo de Datos hacia Google Gemini API y Auditoría de PII en `BuildTutorPrompt`

Conforme al **Artículo 26 de la Ley 1581 de 2012** (transferencia internacional de datos), se auditó exactamente qué campos abandonan la infraestructura local del AVA cuando el estudiante consulta al Tutor IA (`tutor_ia.js` → `tutor_bridge.py` → `ChatHandler` → `BuildTutorPrompt`):

```mermaid
flowchart LR
    NB["Cuadernillo (tutor_ia.js)"] -- "mensaje + enunciado + código alumno (NO test_/assert)" --> TB["tutor_bridge.py"]
    TB -- "ApiMessage (+ nombre_estudiante + historial)" --> API["api_go (ChatHandler / BuildTutorPrompt)"]
    API -- "HTTPS (solo prompt textual)" --> GEM["Google Gemini API (Externo)"]
    DB["PostgreSQL (email, student_id, notas, errores, sourcedid)"] -. "SIN CONEXIÓN hacia BuildTutorPrompt" .- API
```

| Campo del Sistema | ¿Viaja en `BuildTutorPrompt`? | Fuente en Código Verificada | Evaluación Ley 1581 / Minimización |
|---|---|---|---|
| `email` (`ALUMNO_EMAIL`) | **NO** | No incluido en `models.ApiMessage` (`backend/internal/models/apimessage.go:3-8`). | Cumple minimización estricta. |
| `student_id` (`user_id` LTI) | **NO** | Usado solo para autenticar el token en `api_go`; no se pasa a `BuildTutorPrompt`. | Cumple minimización estricta. |
| `course_id`, `usuario_hub` | **NO** | Excluidos de `api_message` (`notebook/tutor_bridge.py:299-304`). | Cumple minimización estricta. |
| `lis_result_sourcedid` / `lis_outcome_service_url` | **NO** | Permanecen en `estudiantes` / entorno Hub. | Cumple minimización estricta. |
| Notas (`cuadernillo_notas`), errores BD, valoraciones | **NO** | `tutorHub.go` no inyecta ni consulta repositorios PostgreSQL. | Cumple minimización estricta. |
| Celdas `test_*`, `INICIO PRUEBAS OCULTAS`, `assert ` | **NO** | Bloqueadas en `notebook/tutor_ia.js:132-133`. | Evita fuga académica y de pruebas. |
| `mensaje`, `contexto` (enunciado + código del alumno), `historial` | **SÍ** | `notebook/tutor_bridge.py:299-304` (recortados a `2000`/`4000`/`4000` chars). | Necesario para la funcionalidad socrática. **Aviso UI:** no escribir PII dentro del chat ni del código. |
| **`nombre_estudiante` (`ALUMNO_NOMBRE`)** | **SÍ (Hallazgo de Auditoría)** | `hub_config/jupyterhub_config.py:259` (`lis_person_name_full`) → `notebook/tutor_bridge.py:53,300` → `backend/pkg/tutor/prompt.go:91`. | **Acción de remediación recomendada:** Aunque no salen correo ni IDs institucionales, el nombre completo sí constituye PII. Para garantizar **ausencia total de PII estudiantil** hacia Google Gemini API bajo el Art. 4 y Art. 26 de la Ley 1581, se recomienda sustituir `ALUMNO_NOMBRE` en `tutor_bridge.py` por el alias neutro `"Estudiante"` (o un seudónimo elegido por el alumno) antes de la institucionalización. |

> [!WARNING]
> **Hallazgo transparente de auditoría:** Este SRS reporta fielmente el estado real del código (`backend/pkg/tutor/prompt.go:91` y `notebook/tutor_bridge.py:300`). La exclusión de `email`, `student_id`, `course_id`, `usuario_hub`, credenciales LTI, notas y telemetría **está garantizada por diseño**; la eliminación del único dato nominal restante (`nombre_estudiante` = `lis_person_name_full`) queda registrada como **mejora prioritaria de privacidad (`PEND-PRIV-01`)** de una sola línea de cambio, sin afectar la pedagogía socrática del tutor.

### 8.4 Consentimiento Informado Digital y Aviso de Privacidad

Para el despliegue con estudiantes (y obligatoriamente antes de incorporar trazas en investigación `OE4`), el flujo institucional debe contemplar:

1. **Aviso de Privacidad visible en Moodle-UIS antes del primer lanzamiento LTI:** identifica al Responsable (Universidad Industrial de Santander / EISI), al encargado operativo del curso, las finalidades pedagógica e investigativa por separado, los datos recolectados, el uso de Google Gemini API para el tutor opcional y el correo oficial para derechos ARCO.
2. **Consentimiento informado digital diferenciado (opt-in explícito para investigación):** el estudiante acepta o declina que sus trazas anonimizadas y micro-valoraciones sean usadas en el análisis estadístico del Trabajo de Grado (`OE4`). Declinar no restringe su acceso al AVA ni afecta sus calificaciones.
3. **Menores de edad (Art. 7, Ley 1581 de 2012):** en caso de estudiantes de 1.º/2.º semestre menores de 18 años, el consentimiento para fines de investigación requiere autorización del representante legal conforme a la reglamentación universitaria y al Decreto 1377 de 2013.

### 8.5 Protocolo de Anonimización para el Dataset de Investigación (`OE4`)

Antes de exportar datos de PostgreSQL para análisis estadístico (Mann–Whitney, Wilcoxon, Hake) o publicación académica:

1. **Eliminación de PII directa:** excluir completamente las columnas `nombre`, `email`, `usuario_hub`, `lis_result_sourcedid` y `lis_outcome_service_url` de `estudiantes`.
2. **Seudonimización criptográfica irreversible en el dataset:** reemplazar `student_id` en `exercise_attempts`, `cuadernillo_ratings`, `cuadernillo_notas` y `corte_competencia` por `anon_id = HMAC_SHA256(sal_investigacion, student_id)[:16]`, donde `sal_investigacion` se almacena cifrada fuera de Git y se destruye al finalizar la auditoría de tesis.
3. **Depuración de texto libre:** auditar `cuadernillo_ratings.comment` y `attempt_errors.error_message` mediante expresiones regulares (correos, teléfonos, documentos, nombres propios del listado `estudiantes`) reemplazando coincidencias por `[REDACTADO]`.
4. **Control de re-identificación:** las tablas e informes publicados solo reportan estadísticos agregados por grupo/microcompetencia con celdas mínimas $k \ge 5$ estudiantes (evitando inferir identidades en subgrupos pequeños).
5. **Custodia y supresión:** respaldos de `postgres-data` con acceso restringido al equipo investigador; al concluir la vigencia del estudio, los archivos de trabajo intermedios y la tabla de mapeo `student_id ↔ anon_id` se destruyen de forma segura.

### 8.6 Derechos ARCO y Seguridad Organizativa

El titular puede ejercer en cualquier momento sus derechos de **Acceso, Actualización, Rectificación y Supresión** (Art. 8, Ley 1581 de 2012):
- **Acceso:** inmediato en `/panel` (o solicitud formal al docente/EISI para copia completa de sus filas).
- **Rectificación/Actualización:** realizada desde Moodle-UIS (sincronizada en el siguiente lanzamiento LTI) y `valoración` editable desde `/panel/valorar/<codigo>`.
- **Supresión / Revocación de uso investigativo:** mediante eliminación de su registro de la muestra de investigación o ejecución controlada de `DELETE` en cascada sobre `exercise_attempts` (`ON DELETE CASCADE` hacia `attempt_errors`), `cuadernillo_ratings` y `corte_competencia`, preservando únicamente los registros obligatorios de calificación institucional si la norma académica lo exige.

---

## 9. Catálogo Detallado de Requerimientos Complementarios (`RC-01`–`RC-07`)

### `RC-01` — Dosificación Pedagógica ABP (~35 min por Sesión)

- **Justificación:** Evitar fatiga cognitiva en sesiones prácticas de aula manteniendo el enfoque de Aprendizaje Basado en Problemas (Barrows, 1986; Serevičienė et al., 2024). Tras retroalimentación docente del 2026-09-22 (cuando `semana_03` anunciaba `153 min`), las semanas posteriores fueron dosificadas hacia sesiones ágiles de ~35 minutos.
- **Regla formal:** Cada cuadernillo nuevo o ajustado debe estimar automáticamente su duración con `estimar_tiempo.py` (`200` palabras/min lectura, `0,5` min/celda código no calificable, resolución según dificultad `1★=4`, `2★=7`, `3★=11`, `4★=15` min), y las cabeceras de sección deben coincidir con la estimación dentro de `±max(5 min, 15 %)`.
- **Criterios de Aceptación:** `CA-RC01.1`: `build.py` falla si `_minutos_declarados` difiere en `>max(5, 15 %)` respecto a `estimar_nb(nb)["total"]`. `CA-RC01.2`: Cualquier mención `"son N minutos"` en prosa coincide con las secciones.
- **Evidencia:** `notebook/cuadernillos/estimar_tiempo.py:37-90`, `notebook/cuadernillos/build.py:115-169`.

### `RC-02` — Andamiaje Socrático Progresivo sin Sustitución Cognitiva

- **Justificación:** Mitigar el riesgo de que la IA generativa sustituya el razonamiento del estudiante entregándole soluciones completas (*progressive scaffolding*, Denny et al., 2024).
- **Regla formal:** Combinación en dos capas: (1) **3 pistas escalonadas estáticas** integradas en el cuadernillo (`ava.registrar_pistas` / `ava.pista`) antes de consultar la IA; (2) **bucle socrático de 5 pasos** en `BuildTutorPrompt` que saluda/continúa, retoma el hilo, responde con pistas/analogías **sin código de solución**, cierra con una pregunta detonante y genera el estado interno para el turno siguiente, reforzado con cuota de `5` preguntas por cuadernillo.
- **Criterios de Aceptación:** `CA-RC02.1`: `prompt.go` prohíbe explícitamente entregar código parcial o completo incluso ante urgencia, reformulación o supuesta autorización docente. `CA-RC02.2`: Ningún contexto enviado por `tutor_ia.js` expone soluciones ni `assert`.
- **Evidencia:** `notebook/cuadernillos/motor/ava_motor.py:221-225, 370-371`, `backend/pkg/tutor/prompt.go:30-86`, `notebook/tutor_bridge.py:59`.

### `RC-03` — Diagnóstico Formativo sin Tracebacks Crudos en Transición Pseudocódigo → Python

- **Justificación:** En las primeras semanas del curso `41333`, los *tracebacks* nativos de Python en inglés confunden errores de modelado con errores de sintaxis del lenguaje.
- **Regla formal:** Todo error en el intérprete `pseudo_uis.py` debe mapearse al catálogo pedagógico `PS01`–`PS14` en español claro, señalando ubicación, concepto violado y acción correctiva concreta, acompañado de prueba de escritorio, diagrama SVG y correspondencia directa hacia Python.
- **Criterios de Aceptación:** `CA-RC03.1`: Los 14 códigos `PS01`–`PS14` cubren errores léxicos, sintácticos, de tipos, constantes, entrada y ciclos infinitos. `CA-RC03.2`: Ningún error típico de estudiante principiante (`=` vs `<-`, falta `Entonces`, variable vacía, división por 0) muestra traceback Python crudo.
- **Evidencia:** `notebook/cuadernillos/motor/pseudo_uis.py:343-965`.

### `RC-04` — Separación Estricta entre Gamificación Formativa y Calificación Sumativa

- **Justificación:** Permitir la exploración segura sin miedo al error (motivación intrínseca) mientras la nota oficial mantiene rigor verificable con pruebas ocultas.
- **Regla formal:** Los puntos XP, insignias, quices de `ava_motor.py`, problemas Parsons y la micro-valoración (`cuadernillo_ratings`) **no alteran** `gradebook.db` ni `cuadernillo_notas`, y **no emiten telemetría** a `exercise_attempts` (evitando contaminar `N1`/`N2`/`N3`). La nota mostrada en `/panel` proviene exclusivamente de `origen = 'nbgrader'`.
- **Criterios de Aceptación:** `CA-RC04.1`: Responder un quiz del motor suma XP pero genera `0` filas en `exercise_attempts`. `CA-RC04.2`: `cuadernillo_ratings` y `cuadernillo_notas` son tablas disjuntas; `/panel` solo exhibe calificaciones oficiales de `nbgrader`.
- **Evidencia:** `notebook/cuadernillos/motor/ava_motor.py`, `notebook/panel_bridge.py:18-21`, `database/schema_v2.sql:65-82, 135-147`.

### `RC-05` — Validez de Constructo y Delimitación a 3 Microcompetencias Evaluables

- **Justificación:** Garantizar que cada indicador reportado en el panel docente posea un instrumento válido y objetivo basado en ejecución de código.
- **Regla formal y delimitación real de las 7 microcompetencias del PEP (`competencias`):**

| ID | Código PEP | Dominio | Descripción Vigente en BD | `en_alcance` | Relaciones en `competencias.json` (12 sem.) | Justificación Metodológica |
|---|---|---|---|---|---:|---|
| `I1` | **`mCP17`** | Procedimental | Aplica conocimientos matemáticos para la solución de problemas usando programación. *(Alineado con `migracion_v6.sql`)* | **`TRUE`** | `18` | Evaluable con cálculos de tarifas, porcentajes, `div`/`mod`, estadística, `NumPy`/`pandas`. |
| `I3` | **`mCC87`** | Cognitivo | Identifica variables, conceptos y aspectos relevantes de un problema para desarrollar algoritmos que permitan solucionarlo. | **`TRUE`** | `47` | Núcleo del curso `41333`, presente en las 12 semanas (`semana_01`–`semana_12`). |
| `I4` | **`mCC103`** | Cognitivo | Reconoce problemas de sistemas y organizaciones susceptibles de tratamiento algorítmico. | **`TRUE`** | `4` | Instrumentada en `semana_11` y `semana_12` con problemas de prosa organizacional y ruido numérico. |
| `I7` | **`mCP88`** | Procedimental | Investiga y selecciona fuentes confiables y relevantes para adquirir los conocimientos que necesita. | **`FALSE`** *(excluida en `migracion_v7.sql`, 23-sep-2026)* | `0` | **Excluida formalmente:** ningún `assert` Python mide calidad bibliográfica; un quiz «¿leíste el enlace?» no emite telemetría ni alcanza `MinimoEvidencia = 3`. Evaluable por rúbrica documental externa. |
| `I2` | `mCC85` | Cognitivo | Complejidad computacional e impactos económicos y ambientales. | `FALSE` (`migracion_v5.sql`) | `0` | Fuera del diseño evaluativo de este semestre. |
| `I5` | `mCA14` | Actitudinal | Comunica efectivamente a distintas audiencias. | `FALSE` (`migracion_v5.sql`) | `0` | Se evalúa por autorreporte / coevaluación; eliminadas las 6 etiquetas previas erróneas. |
| `I6` | `mCA65` | Actitudinal | Trabaja en equipo, establece objetivos y asume roles. | `FALSE` (`migracion_v5.sql`) | `0` | Se evalúa por autorreporte / coevaluación. |

*Nota sobre conteo real:* `notebook/cuadernillos/competencias.json` contiene **49 entradas / 69 relaciones** (`47 I3 + 18 I1 + 4 I4`) porque `build.py` conserva las etiquetas de ejercicios retirados al recortar semanas para no dejar huérfanos los intentos históricos en el `JOIN`. Los cuadernillos activos (`semana_01`–`semana_12`) suman **44 ejercicios calificables vivos** y **370 puntos**.

- **Regla de especificidad (`tope ≤ 2`):** Un ejercicio que declara medir demasiadas competencias pierde poder diagnóstico; por tanto, un `CONSTRAINT TRIGGER DEFERRABLE INITIALLY DEFERRED` (`tope_competencias_por_ejercicio`, `database/migracion_v5.sql:52-70`) y `build.py` impiden asignar más de `2` microcompetencias por ejercicio.
- **Criterios de Aceptación:** `CA-RC05.1`: Intentar insertar una 3.ª competencia para un mismo `(cuadernillo_id, exercise_id)` lanza excepción SQL al confirmar la transacción. `CA-RC05.2`: `SELECT id FROM competencias WHERE en_alcance = TRUE` retorna exactamente `{I1, I3, I4}`.

### `RC-06` — Reglas Psicométricas del Clasificador `N1`/`N2`/`N3` y Resolución por `JOIN`

- **Justificación:** Evitar sesgos detectados empíricamente sobre las **696 trazas reales del curso `36074`**: (1) contar fallos brutos castiga al estudiante persistente (el alumno con más fallos, `68`, resolvió `13/13` ejercicios); (2) descartar todo intento que incluyera `NotImplementedError` se equivocaba en el **89 %** de los casos (`18` aprobados + `23` fallos reales arrastraban el *stub* en `localStorage`, frente a solo `5` plantillas verdaderas, ocultando `7` resueltos: `145` vs `152`); (3) contar eventos `sin_validar` en vez de ejercicios únicos penalizaba múltiples recargas de pestaña.
- **Reglas formales (`backend/internal/service/nivelCompetencia.go:14-104`):**
  1. **Resolución por `JOIN` retroactivo:** La competencia **no** se denormaliza en `exercise_attempts`; se resuelve al consultar mediante `JOIN ejercicio_competencias`, permitiendo corregir etiquetas y reclasificar todo el histórico sin migrar intentos (`686` intentos clasificados retroactivamente el `2026-09-18`).
  2. **Filtro de plantilla real:** Un intento se descarta solo si **no aprobó** (`validation_result <> 'passed'`) **y el 100 % de sus errores** son `NotImplementedError`. *(En contraste, `Malentendidos()` conserva deliberadamente el filtro estricto para analizar conceptos a reforzar).*
  3. **Umbral mínimo de evidencia:** `MinimoEvidencia = 3` ejercicios vistos; si `vistos < 3`, retorna **`nil`** (*sin evidencia suficiente*, nunca equivale a `N1`).
  4. **Indicadores normalizados:** $\text{cobertura} = \frac{\text{resueltos}}{\text{vistos}}$, $\text{costo} = \frac{\text{fallos}}{\max(\text{resueltos}, 1)}$, y `abandonos` = número de **ejercicios distintos** dejados en `sin_validar` y nunca aprobados.
  5. **Clasificación y calibración empírica (`11/18` estudiantes en `I3` con cobertura `1,00` y costo `0,0–5,2`, corte natural en `2,0`):**
     - **`N3`:** `cobertura >= 0.80` $\land$ `costo < 2.0` $\land$ `abandonos < 3`.
     - **`N2`:** no cumple `N3`, pero `cobertura >= 0.40` (retornando la causa precisa: *abandonos*, *costo alto* o *cobertura intermedia*).
     - **`N1`:** `cobertura < 0.40` (con `vistos >= 3`).
- **Criterios de Aceptación:** `CA-RC06.1`: `go test ./internal/service/` aprueba los `13` casos de frontera. `CA-RC06.2`: Un intento `passed` que arrastre `NotImplementedError` cuenta como `visto` y `resuelto` (caso 7 de `prueba_fase7.py`). `CA-RC06.3`: Los umbrales residen como constantes Go editables sin migrar la base y se congelan en `corte_competencia.umbrales`.

### `RC-07` — Gobernanza en Aula Compartida con Diseño Cuasi-Experimental

- **Justificación:** En la operación real del curso coexistió el grupo experimental (aproximadamente la mitad del salón usando el AVA) junto con la mitad restante en modalidad tradicional dentro de la misma estructura institucional de Moodle-UIS.
- **Regla formal:**
  1. El AVA **no debe escribir automáticamente** al *gradebook* compartido de Moodle mediante `replaceResult` mientras el aula sea mixta; las calificaciones oficiales del grupo experimental se sincronizan y auditan en PostgreSQL (`cuadernillo_notas`, con `enviado_a_moodle_en = NULL`) y en los paneles `/panel` y `/panel-docente`.
  2. La arquitectura **deja lista la persistencia** de `lis_result_sourcedid` y `lis_outcome_service_url` en `estudiantes` y la columna de idempotencia `cuadernillo_notas.enviado_a_moodle_en` para habilitar el retorno hacia Moodle en la etapa de institucionalización (recomendando crear un enlace LTI por cuadernillo, dado que cada actividad LTI posee una única columna de nota en Moodle).
  3. Las restricciones de acceso por matrícula Moodle y separación de roles protegen la integridad del diseño cuasi-experimental (amenaza de contaminación entre grupos, Anexo B.4 de `pg1435`).
- **Criterios de Aceptación:** `CA-RC07.1`: `admin_bridge.py` y `registrar_notas.py` actualizan `cuadernillo_notas` y los paneles AVA sin emitir peticiones XML `replaceResult` hacia `lms.uis.edu.co`. `CA-RC07.2`: Los parámetros LTI `lis_result_sourcedid` y `lis_outcome_service_url` quedan persistidos cuando Moodle los envía en el lanzamiento.
- **Evidencia:** `hub_config/jupyterhub_config.py:272-295`, `database/schema_v2.sql:145, 165-166`, `notebook/admin_bridge.py`, `notebook/registrar_notas.py`.

---

## 10. Matriz Integral de Trazabilidad y Evidencia de Verificación

| Requerimiento | Brecha F1 | Microcompetencias | Módulo Principal (`/home/bryan/AVA`) | Verificación / Suite (`validacion_fase7.md`) |
|---|---|---|---|---|
| `RF-01` | `B1`, `B6` | Transversal | `hub_config/jupyterhub_config.py`, `ingresoHandler.go`, `metricsTokenHandler.go` | `124` lanzamientos reales LTI en curso `36074`; `ENSAYO_REAL_2026-08-23.md` |
| `RF-02` | `B1` | Transversal | `hub_config/jupyterhub_config.py` (`SpawnerAva`), `Dockerfile`, `Dockerfile.docente` | Ensayo real *Stop→Start* y cambio de rol sin `409` |
| `RF-03` | `B2`, `B3` | `mCC87`, `mCP17`, `mCC103` | `constructor.py`, `build.py`, `verificar.py`, `estimar_tiempo.py` | `build.py` (12 sem. / 44 ejerc. vivos) · `verificar.py` (`37/37` en corte Fase 7) |
| `RF-04` | `B3` | Transversal | `nbexchange_config.py`, `publicar_cuadernillo.py`, `entregar_cuadernillo.py` | `INFORME_TELEMETRIA.md` · `ENSAYO_REAL_2026-08-23.md` |
| `RF-05` | `B2` | `mCC87`, `mCP17` | `motor/pseudo_uis.py` (`_ps01`–`_ps14`) | Verificado en `verificar.py` sobre cuadernillos de semanas iniciales |
| `RF-06` | `B3` | `mCC87`, `mCP17`, `mCC103` | `motor/ava_motor.py` (`Motor`, `revisar`, `sin_usar`) | `verificar.py` con registro `linecache` para AST |
| `RF-07` | `B3` | `mCC87`, `mCP17`, `mCC103` | `panel_bridge.py`, `nbexchange_cliente/collect.py`, `nbgrader_config.py` | `133` entregas procesadas en producción (`notebook/Dockerfile:58`) |
| `RF-08` | `B6` | Transversal | `admin_bridge.py`, `registrar_notas.py`, `notasHandler.go` | `prueba_backend.py` (`71/71`) + operación real en `formgrader` |
| `RF-09` | `B5` | `mCC87`, `mCP17`, `mCC103` | `custom.js`, `metrics_bridge.py`, `exerciseHandler.go` | `prueba_customjs.js` (`15/15`) · `prueba_backend.py` (`71/71`) · `696` intentos reales |
| `RF-10` | `B4` | `mCC87`, `mCP17`, `mCC103` | `tutor_ia.js`, `tutor_bridge.py`, `tutorHub.go`, `prompt.go`, `connectionGeminiApi.go` | `notebook/test_tutor_bridge.py` + `go build/vet` |
| `RF-11` | `B5` | Transversal | `panel_bridge.py` (`ValorarHandler`), `cuadernilloRatingHandler.go` | `prueba_backend.py` (`71/71`) + validación XSRF formulario |
| `RF-12` | `B5` | `mCC87`, `mCP17`, `mCC103` | `panel_bridge.py` (`PanelHandler`), `progresoHandler.go` | `prueba_backend.py` (`71/71`) |
| `RF-13` | `B5` | `mCC87`, `mCP17`, `mCC103` | `panel_docente_bridge.py`, `panelDocenteHandler.go` | `prueba_fase7.py` (`13/13`) |
| `RF-14` | `B5` | `mCC87`, `mCP17`, `mCC103` | `CorteHandler` (`panel_docente_bridge.py`, `panelDocenteHandler.go`) | `prueba_fase7.py` (`13/13`, caso 10) |
| `RNF-01`–`RNF-10` | `B1`–`B6` | Transversal | `docker-compose.yml`, `Caddyfile*`, `metricstoken.go`, `instalar.sh`, `Dockerfile*` | `go test ./internal/auth/` (7 casos), medición RAM `98 MB`, `instalar.sh --verificar` |
| `RC-01`–`RC-07` | `B2`–`B6` | `mCC87`, `mCP17`, `mCC103` (`mCP88` excl.) | `estimar_tiempo.py`, `prompt.go`, `pseudo_uis.py`, `migracion_v5..v7.sql`, `nivelCompetencia.go` | `go test ./internal/service/` (13 casos), `prueba_fase7.py` (`13/13`), auditoría SQL |

*Nota sobre resultados de regresión:* En `docs/validacion_fase7.md` se registró `build.py` `6/6` semanas y `verificar.py` `37/37` ejercicios al cierre de Fase 7; posteriormente se añadieron las semanas `07` a `12`, alcanzando `12` semanas y `44` ejercicios calificables activos en `notebook/notebook_semana/`.

---

## 11. Control de Cambios respecto al Plan Oficial `pg1435` y Pendientes

| Aspecto | Plan Oficial EISI (`pg1435`) | Estado Consolidado en este SRS | Justificación |
|---|---|---|---|
| Protocolo LTI | LTI 1.3 Advantage / AGS | **LTI 1.1 (OAuth 1.0a) + Basic Outcomes persistido** | Resultado de `OE1`: `lms.uis.edu.co` habilita LTI 1.1 a nivel de curso sin requerir registro global OIDC/JWKS ante DSI. |
| Retorno de notas | Automático a gradebook Moodle (AGS) | **Automático a PostgreSQL y paneles AVA; envío final a Moodle inactivo** | Gobernanza de aula compartida 50/50 (`RC-07`) y enlace LTI único (una sola columna de nota). |
| Microcompetencias en trazas | 4 (`mCC87`, `mCP17`, `mCC103`, `mCP88`) | **3 (`mCC87`, `mCP17`, `mCC103`) + `mCP88` excluida (`migracion_v7.sql`)** | Validez de constructo (`RC-05`): `mCP88` no es medible mediante `assert` de Python. |
| Cálculo analítico | Triangulación 50/35/15 (incl. tiempo por celda) | **Clasificador `N1/N2/N3` por cobertura, costo y abandonos + cortes `corte_competencia`** | El tiempo por celda presenta alto ruido en aula; la fórmula `N1/N2/N3` alimenta el componente automatizado y se congela para `OE4`. |
| Infraestructura | Servidor central DSI (250 GB RAM) | **Stack Docker portátil dual (público + túnel `Tailscale Funnel`)** | Eliminó dependencia de ventanas de DSI y permite migración en un comando (`instalar.sh`). |
| Cobertura semanal | 16 semanas previstas | **12/16 semanas construidas (`semana_01`–`semana_12`, 44 ejerc. vivos)** | Pendiente autoría de `semana_13`–`semana_16` reutilizando `constructor.py`. |
| Trazabilidad del Tutor IA | Persistida en BD | **Cuota en volumen persistente; tabla `tutor_consultas` pendiente (`PENDIENTE_TUTOR_IA.md`)** | Prioridad dada a bloqueo anti-`assert`, continuidad socrática y failover `500 ms`. |
| Minimización en `BuildTutorPrompt` | Sin PII externa | **Excluye correo, IDs, notas y pruebas; pendiente seudonimizar `nombre_estudiante` (`PEND-PRIV-01`)** | Hallazgo de auditoría real en `backend/pkg/tutor/prompt.go:91` y `notebook/tutor_bridge.py:300`. |

---

## Referencias

1. EISI - UIS (2026). *Plan de Trabajo de Grado `pg1435`: Diseño, implementación y evaluación de un AVA en Moodle-UIS con notebooks interactivos, autocalificación e inteligencia artificial para el curso 41333*. `planandruta/EISI_2026-05-30_14-31-33_pg1435.pdf`.
2. ISO/IEC/IEEE 29148:2018. *Systems and software engineering — Life cycle processes — Requirements engineering*.
3. ISO/IEC 25010:2023. *Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model*.
4. Congreso de la República de Colombia (2012). *Ley Estatutaria 1581 de 2012*, por la cual se dictan disposiciones generales para la protección de datos personales; reglamentada por el *Decreto 1377 de 2013* (DUR 1074 de 2015).
5. Barrows, H. S. (1986). *A taxonomy of problem-based learning methods*. Medical Education, 20(6), 481–486.
6. Denny, P., et al. (2024). *Computing Education in the Era of Generative AI*. Communications of the ACM, 67(2), 56–67.
7. Documentación técnica interna del repositorio AVA: `docs/ARCHITECTURE.md`, `docs/API.md`, `docs/TELEMETRIA.md`, `docs/flujo_actual_ava.md`, `docs/modelo_microcompetencias.md`, `docs/validacion_fase7.md`, `NBEXCHANGE.md`, `ENSAYO_REAL_2026-08-23.md`, `INFORME_TELEMETRIA.md`, `PENDIENTE_TUTOR_IA.md`.
