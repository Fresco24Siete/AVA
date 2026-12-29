# 05. Diseño Arquitectónico (Modelo C4) y Diagramas UML/ER del AVA

**Proyecto de Grado (`pg1435` — EISI, Universidad Industrial de Santander)**  
*Diseño, implementación y evaluación de un Ambiente Virtual de Aprendizaje (AVA) en Moodle-UIS con notebooks interactivos, autocalificación e inteligencia artificial para el curso de Algoritmos y Programación (`41333`) — Ingeniería en Inteligencia Artificial.*

- **Actividad oficial del Plan `pg1435`:** `A3.1` (*Diseño arquitectónico del AVA*) y soporte visual integral de **`OE3`**.
- **Alcance de verificación:** 100 % contrastado contra el código fuente de `/home/bryan/AVA`, el grafo de conocimiento local (`graphify-out/graph.json`, `2.449 nodos`), `docker-compose.yml`, `servidor/docker-compose.tunel.yml`, `database/schema_v2.sql` y `database/migracion_v2.sql`..`migracion_v7.sql`.
- **Decisiones reales clave reflejadas en toda la arquitectura:**
  1. **Protocolo de integración LMS:** Se implementa **LTI 1.1 (OAuth 1.0a)** —no LTI 1.3— mediante `LTIRoleAuthenticator` sobre `LTI11Authenticator` (`hub_config/jupyterhub_config.py:83`).
  2. **Alcance evaluativo de 3 microcompetencias:** `mCC87` (`I3`), `mCP17` (`I1`) y `mCC103` (`I4`). `mCP88` (`I7`) se excluyó explícitamente en `database/migracion_v7.sql` (`en_alcance = FALSE`) por no ser medible con trazas de notebooks de programación; `I2` (`mCC85`), `I5` (`mCA14`) e `I6` (`mCA65`) ya estaban fuera de alcance desde `migracion_v5.sql`.
  3. **Publicación de calificaciones en aula compartida:** La subida automática tras *Autograde* hacia PostgreSQL y los paneles `/panel` y `/panel-docente` está **100 % operativa** (`admin_bridge.py`, `registrar_notas.py`, `POST /internal/notas`). La infraestructura de **LTI 1.1 Basic Outcomes** (`lis_result_sourcedid`, `lis_outcome_service_url`, columna protegida `cuadernillo_notas.enviado_a_moodle_en`) está capturada y persistida, pero el `POST replaceResult` final hacia el libro de Moodle permanece **deliberadamente sin activar** porque en el curso solo participó la mitad de los estudiantes (grupo experimental), mientras la otra mitad cursó en modalidad tradicional.

---

## Tabla de Diagramas Incluidos

| ID | Tipo Mermaid | Nombre del Diagrama | Vista / Propósito |
|---|---|---|---|
| **1** | `flowchart TB` | Modelo C4 — Nivel 1: Contexto del Sistema | Actores, AVA, Moodle-UIS (LTI 1.1) y Google Gemini API |
| **2** | `flowchart TB` | Modelo C4 — Nivel 2: Contenedores y Fronteras de Red | Redes Docker, 5 servicios permanentes, 2 efímeros y volúmenes |
| **3** | `flowchart LR` | Modelo C4 — Nivel 3A: Componentes de `api_go` | Router, middlewares HMAC, handlers, servicios, `pkg/tutor` y `sqlx` |
| **4** | `flowchart TB` | Modelo C4 — Nivel 3B: Componentes Jupyter / Tornado y Cuadernillo | Navegador, kernel Python (`ava-motor` / `pseudo_uis`), 5 bridges y CLIs |
| **5** | `sequenceDiagram` | Secuencia 1: SSO LTI 1.1, Aprovisionamiento y Acuñación HMAC | Lanzamiento OAuth 1.0a, cambio de rol, `SpawnerAva` y tokens |
| **6** | `sequenceDiagram` | Secuencia 2: Ciclo de Cuadernillos, Autograde y Notas | `build.py` → `nbexchange` → *Autograde* → `/panel` y `/panel-docente` |
| **7** | `sequenceDiagram` | Secuencia 3: Pipeline de Telemetría, `sin_validar` y `N1/N2/N3` | `localStorage`, `sendBeacon`, descarte de stubs y cortes `pre`/`post` |
| **8** | `sequenceDiagram` | Secuencia 4: Tutor IA Socrático y Failover Gemini | Barrera anti-`assert`, cuota en volumen, pool cap 2 y `flash-lite` |
| **9A** | `erDiagram` | Modelo Entidad-Relación PostgreSQL 16 (`v2`–`v7`) | 8 tablas, claves, relaciones y evolución de migraciones |
| **9B** | `stateDiagram-v2` | Máquina de Estados de `NivelCompetencia()` | Transiciones `fuera de alcance`, `nil`, `N1`, `N2`, `N3` |
| **9C** | `flowchart TB` | Topología de Despliegue Dual | Modo Público (Let's Encrypt) vs. Modo Túnel (Tailscale Funnel) |

---

## 1. Modelo C4 — Nivel 1: Diagrama de Contexto del Sistema

La vista de contexto sitúa al **Ambiente Virtual de Aprendizaje (AVA)** como un sistema de software autónomo acoplado al campus institucional **Moodle-UIS (`lms.uis.edu.co`)** y al servicio externo de inferencia **Google Gemini API**. El AVA no sustituye al LMS como sistema de gestión administrativa del curso: hereda de él la identidad, el rol y el contexto académico mediante **LTI 1.1 (OAuth 1.0a)**.

### Diagrama 1 — C4 Nivel 1: Contexto del Sistema

```mermaid
flowchart TB
    est["Estudiante - Curso 41333 [Person] - Resuelve cuadernillos, consulta al Tutor IA y revisa progreso"]
    doc["Docente - Curso 41333 [Person] - Autora, libera, califica y analiza microcompetencias"]

    ava["Ambiente Virtual de Aprendizaje - AVA [Software System] - Notebooks interactivos, autocalificacion, analitica y tutor socratico"]

    moodle["Moodle-UIS - lms.uis.edu.co [External System] - LMS institucional, gestion del curso 41333 y libro de calificaciones"]
    gemini["Google Gemini API [External System] - Modelo LLM para pistas socraticas gemini-3.5-flash y flash-lite"]

    est -->|"HTTPS (iframe o ventana nueva) - Trabaja en /panel y notebooks"| ava
    doc -->|"HTTPS (iframe o ventana nueva) - Gestiona en /formgrader y /panel-docente"| ava
    est -->|"HTTPS - Accede a la actividad externa"| moodle
    doc -->|"HTTPS - Configura actividad externa y notas finales"| moodle

    moodle -->|"HTTPS / LTI 1.1 OAuth 1.0a - POST /hub/lti/launch (identidad, rol, contexto)"| ava
    ava -.->|"Persistencia LTI 1.1 Basic Outcomes lista (sourcedid y URL) - replaceResult no activado (grupo experimental 50%)"| moodle
    ava -->|"HTTPS / REST - Prompt socratico, pregunta y codigo (sin ID, correo, notas ni asserts)"| gemini
```

### Notas arquitectónicas clave

- **Corrección formal respecto al Plan `pg1435` (`LTI 1.3` → `LTI 1.1`):** Aunque la formulación inicial del proyecto (`§4.6`, `§4.8`, `A3.3`) referenciaba *LTI 1.3 / LTI Advantage* (OIDC + JWT RS256/JWKS + AGS), la integración desplegada en producción es **LTI 1.1** (`ltiauthenticator.lti11.auth.LTI11Authenticator`, `hub_config/jupyterhub_config.py:12,83`). Esta decisión responde al hallazgo operativo de `OE1`: *LTI 1.3* exige registro global de `client_id` y JWKS por la administración central del LMS, mientras que *LTI 1.1* permite habilitar herramientas externas a nivel de curso de forma inmediata, con canal externo cifrado vía TLS y autorización interna reforzada por tokens HMAC-SHA256 (`backend/internal/auth/metricstoken.go`).
- **Devolución de notas (`Basic Outcomes`):** Los campos `lis_result_sourcedid` y `lis_outcome_service_url` se capturan en el lanzamiento LTI (`hub_config/jupyterhub_config.py:293-305`) y se almacenan en la tabla `estudiantes` (`backend/internal/repository/estudiantesRepository.go:118-140`). La columna `cuadernillo_notas.enviado_a_moodle_en` existe y está protegida contra sobrescrituras en `NotasRepository.GuardarLote()` (`backend/internal/repository/notasRepository.go:24-48`). El `POST replaceResult` hacia Moodle no está implementado/activado porque durante la intervención solo la mitad del curso participó en el AVA; las calificaciones oficiales se publican automáticamente dentro del propio AVA (`/panel` y `/panel-docente`) y quedan listas para una futura activación a salón completo.
- **Minimización de datos hacia Google Gemini API:** El payload `models.ApiMessage` construido por `tutor_bridge.py:289-294` envía exclusivamente `mensaje`, `historial`, `contexto` (enunciado markdown + código del alumno, excluyendo celdas `test_*` y pruebas ocultas) y `nombre_estudiante`. **No** se transmiten `student_id`, `email`, `usuario_hub`, `course_id`, `lis_result_sourcedid` ni calificaciones.
  > **Observación de fidelidad al código:** Actualmente `tutor_bridge.py:48,290` toma `ALUMNO_NOMBRE` (`lis_person_name_full`) para el saludo personalizado en `BuildTutorPrompt()` (`backend/pkg/tutor/prompt.go:93`). Para cumplimiento estricto de cero PII en una institucionalización futura, basta reemplazar `IDENTIDAD["student_name"]` por un alias genérico (`"Estudiante"`) en una sola línea, sin alterar el flujo conversacional.

---

## 2. Modelo C4 — Nivel 2: Diagrama de Contenedores y Fronteras de Red

El despliegue orquesta **5 servicios permanentes**, **2 tipos de contenedores efímeros por usuario** creados dinámicamente por `DockerSpawner` (`SpawnerAva`) y **6 volúmenes persistentes**, segmentados en **2 redes Docker** definidas en `docker-compose.yml:1-174`. Ningún servicio interno expone puertos públicos: solo **Caddy** publica `:80/:443` (o `127.0.0.1:8081` en modo túnel).

### Diagrama 2 — C4 Nivel 2: Contenedores, Redes y Volúmenes

```mermaid
flowchart TB
    moodle["Moodle-UIS [External] - LTI 1.1"]
    gemini["Google Gemini API [External] - REST HTTPS"]
    browser["Navegador Web [Person/Client] - iframe o ventana nueva"]

    subgraph net_front["Red Docker: moodle_jupyter_net (bridge)"]
        caddy["caddy / proxy_caddy [Caddy 2.8-alpine] - TLS, CSP frame-ancestors, reverse_proxy :80/:443"]
        hub["jupyterhub [Python / JupyterHub 5.5.1 + DockerSpawner] - LTI 1.1, roles, idle-culler :8000 / API :8081"]
        nbex["nbexchange [Python 3.12 / Tornado + SQLite] - Exchange HTTP v2.0.2 :9000"]

        subgraph ephemeral["Contenedores efimeros por usuario (remove=true)"]
            alumno["jupyter-alumno [Python 3.11 / nbclassic + notebook<7] - Imagen sin soluciones, 768M RAM"]
            docente["jupyter-docente [Python 3.11 / nbclassic + formgrader] - /opt/plantillas, 1536M RAM"]
        end
    end

    subgraph net_bridge["Frontera dual de red"]
        api["api_go / mi-backend-api [Go 1.25 / Gin + sqlx] - API interna y /api :8080 (sin puerto host)"]
    end

    subgraph net_back["Red Docker: backend_db_net (internal: true, sin salida a internet)"]
        pg[("postgres-database / postgres-db [PostgreSQL 16-alpine] - :5432 interno, 127.0.0.1:5436 loopback")]
    end

    subgraph vols["Volumenes Persistentes Docker"]
        v_pg[("postgres-data - /var/lib/postgresql/data")]
        v_nbg[("nbgrader_shared (external) - /srv/nbgrader solo instructor")]
        v_nbx[("nbexchange_data - /var/nbexchange SQLite + almacen")]
        v_work[("ava-trabajo-user - /home/jovyan/work")]
        v_hub[("hub_estado - /srv/jupyterhub/data")]
        v_caddy[("caddy_data - /data certificados TLS")]
    end

    browser -->|"HTTPS"| caddy
    moodle -->|"POST /hub/lti/launch"| caddy
    caddy -->|"HTTP reverse_proxy"| hub
    hub -->|"Docker socket / spawn por rol"| alumno
    hub -->|"Docker socket / spawn por rol"| docente
    hub -->|"POST /internal/lti/ingreso y mint-metrics-token"| api
    nbex -->|"GET /hub/api/users (valida token y auth_state)"| hub

    alumno -->|"POST /api/exercises/attempts, ratings, tutorIA, GET mi-progreso"| api
    alumno -->|"HTTP list, fetch, submit, feedback"| nbex
    docente -->|"POST /internal/notas, competencias, corte, GET panel/estudiante"| api
    docente -->|"HTTP release, list, collect, release_feedback"| nbex

    api -->|"sqlx / TCP :5432"| pg
    api -->|"HTTPS / REST"| gemini

    pg --- v_pg
    docente --- v_nbg
    nbex --- v_nbx
    alumno --- v_work
    docente --- v_work
    hub --- v_hub
    caddy --- v_caddy
```

### Inventario de contenedores, redes y volúmenes (`docker-compose.yml`)

| Elemento | Nombre en Compose / Imagen | Red(es) | Puerto / Límite | Rol y decisión de seguridad |
|---|---|---|---|---|
| **Proxy inverso** | `caddy` (`proxy_caddy`) · `caddy:2.8-alpine` | `moodle_jupyter_net` | `80:80`, `443:443` (túnel: `127.0.0.1:8081`) | Terminación TLS automática, eliminación de `X-Frame-Options` y envío de `CSP frame-ancestors 'self' https://lms.uis.edu.co`. |
| **Orquestador SSO** | `jupyterhub` · `jupyterhub/jupyterhub:5.5.1` (`hub_config/Dockerfile.hub`) | `moodle_jupyter_net` | `:8000` y API `:8081` (internos) | **No** pertenece a `backend_db_net`: si el Hub se comprometiera, no alcanza PostgreSQL directamente. Monta `/var/run/docker.sock` y ejecuta `jupyterhub_idle_culler` (`timeout=3600s`, `every=300s`). |
| **Intercambio HTTP** | `nbexchange` · `python:3.12-slim` (`edina/nbexchange` v2.0.2, commit `609d51d5`) | `moodle_jupyter_net` | `:9000` (interno, max 50 MB) | Sustituye el directorio compartido `/srv/nbgrader/exchange`. Base SQLite separada (`nbexchange.sqlite`) y plugin `UsuarioAva` que unifica la identidad usando `user_id` LTI. |
| **Backend API** | `api_go` (`mi-backend-api`) · Go `1.25.0` / `Gin v1.12.0` / `sqlx v1.4.0` | `moodle_jupyter_net` + `backend_db_net` | `:8080` (**sin `ports`**) | Único puente entre los contenedores de usuario y PostgreSQL. No publica puerto al host porque Docker inyecta reglas `iptables` antes que `ufw`. |
| **Base de datos** | `postgres-database` (`postgres-db`) · `postgres:16-alpine` | `backend_db_net` | `:5432` interno (`127.0.0.1:5436:5432` loopback) | Red `internal: true` sin salida a internet. Inicializa con `database/schema_v2.sql` (no `schema.sql` v1). |
| **Contenedor Alumno** | `mi_imagen_jupyterlab:latest` (`notebook/Dockerfile`) | `moodle_jupyter_net` | `768M` RAM (medido pico 98 MB con pandas/matplotlib) | `nbclassic` (`notebook<7`, `nbgrader 0.8.5`, `jupyterhub==6.0.1`, `ipywidgets==8.1.8`, `matplotlib==3.9.2`, `pandas==2.2.3`). **Sin** `/opt/plantillas` ni `/srv/nbgrader` (impide leer soluciones con `open()`). |
| **Contenedor Docente** | `mi_imagen_jupyterlab_docente:latest` (`notebook/Dockerfile.docente`) | `moodle_jupyter_net` | `1536M` RAM | Extiende la imagen base añadiendo `/opt/plantillas/` (`notebook_semana/` + `competencias.json`) y montando `nbgrader_shared` en `/srv/nbgrader` (`rw`). |
| **Volúmenes** | `postgres-data`, `nbgrader_shared` *(external)*, `nbexchange_data`, `ava-trabajo-{username}`, `hub_estado`, `caddy_data` | — | — | `c.DockerSpawner.remove = True`: el contenedor es desechable, pero el trabajo del alumno (`ava-trabajo-{username}`), la cuota del tutor (`.ava_tutor/estado.json`), las entregas, la BD y las sesiones del Hub sobreviven a reinicios y reconstrucciones. |

> **Nota de robustez de versiones:** Tanto `hub_config/Dockerfile.hub` (`5.5.1`) como `notebook/Dockerfile` (`jupyterhub==6.0.1`, `ipywidgets==8.1.8`, `matplotlib==3.9.2`, `pandas==2.2.3`) fijan versiones explícitas. En el caso del Hub, una reconstrucción sin versión fija trajo `6.0.1` sobre un volumen `hub_estado` creado por `5.5.1`, provocando incompatibilidad de esquema Alembic; en la imagen de usuario, `ipywidgets 7.x` rompía el renderizado de widgets sobre `notebook<7`.

---

## 3. Modelo C4 — Nivel 3A: Componentes del Servicio Backend (`api_go`)

El backend (`module proxy-go`, `backend/cmd/api/main.go:15-39`) sigue una arquitectura en capas limpia: **Enrutamiento y Middlewares → Handlers → Servicios → Repositorios `sqlx`**, más el paquete transversal `auth` (tokens HMAC-SHA256) y `pkg/tutor` (integración Gemini). Todo el cableado de inyección de dependencias vive en `ConfigureRouter(db *sqlx.DB)` (`backend/internal/server/router/route.go:17-147`).

### Diagrama 3 — C4 Nivel 3A: Componentes del Backend `api_go`

```mermaid
flowchart LR
    subgraph callers["Clientes Internos (moodle_jupyter_net)"]
        hub["jupyterhub - Token maestro"]
        doc_c["jupyter-docente - Token rol docente"]
        alu_c["jupyter-alumno - Token estudiante"]
    end

    subgraph router_layer["Enrutamiento y Seguridad (route.go:17)"]
        cfg["ConfigureRouter() - CORS condicional + 3 grupos"]
        mw_m["RequireTokenMaestro() - subtle.ConstantTimeCompare"]
        mw_md["RequireMaestroODocente() - CursoAutorizado()"]
        mw_t["RequireMetricsToken() - IdentidadVerificada()"]
        tok["auth/metricstoken.go - HMAC-SHA256 base64url + hmac.Equal (24h)"]
    end

    subgraph handlers["Handlers HTTP (backend/internal/handler)"]
        h_mint["MetricsTokenHandler - POST /internal/lti/mint-metrics-token"]
        h_ing["IngresoHandler - POST /internal/lti/ingreso"]
        h_comp["CompetenciasHandler - POST /internal/competencias"]
        h_notas["NotasHandler - POST /internal/notas"]
        h_panel["PanelDocenteHandler - PanelHandler / FichaHandler / CorteHandler"]
        h_ex["ExerciseHandler - POST /api/exercises/attempts"]
        h_rat["CuadernilloRatingHandler - POST /api/cuadernillos/ratings"]
        h_prog["ProgresoHandler - GET /api/mi-progreso"]
        h_tut["tutorHub.go / ChatHandler() - POST /api/exercise/tutorIA"]
    end

    subgraph services["Servicios de Dominio (internal/service y pkg/tutor)"]
        s_ex["ExerciseAttempsService"]
        s_rat["CuadernilloRatingService"]
        s_comp["CompetenciasService - Reemplazar()"]
        s_notas["NotasService"]
        s_prog["ProgresoService"]
        s_niv["NivelCompetencia() - nivelCompetencia.go:58"]
        p_tut["pkg/tutor - BuildTutorPrompt() 5 pasos + chan *genai.Client (cap 2) + ConnecGeminiApi() 3.5-flash -> 3.5-flash-lite"]
    end

    subgraph repos["Repositorios sqlx (internal/repository)"]
        r_ex["ExerciseAttempsRepository + AttemptErrorRepository"]
        r_rat["CuadernilloRatingRepository"]
        r_comp["CompetenciasRepository"]
        r_notas["NotasRepository (protege enviado_a_moodle_en)"]
        r_est["EstudiantesRepository (hayEnAlcance)"]
        r_pd["PanelDocenteRepository"]
        r_prog["ProgresoRepository"]
    end

    pg[("PostgreSQL 16 - backend_db_net")]
    gem["Google Gemini API"]

    hub --> cfg
    doc_c --> cfg
    alu_c --> cfg
    cfg --> mw_m
    cfg --> mw_md
    cfg --> mw_t

    mw_m --> h_mint
    mw_m --> h_ing
    mw_md --> h_comp
    mw_md --> h_notas
    mw_md --> h_panel
    mw_t --> h_ex
    mw_t --> h_rat
    mw_t --> h_prog
    mw_t --> h_tut

    mw_md -.-> tok
    mw_t -.-> tok
    h_mint -.-> tok

    h_ex --> s_ex
    h_rat --> s_rat
    h_comp --> s_comp
    h_notas --> s_notas
    h_prog --> s_prog
    h_panel --> s_niv
    h_panel --> r_pd
    h_panel --> r_est
    h_ing --> r_est
    h_tut --> p_tut

    s_ex --> r_ex
    s_ex --> r_comp
    s_rat --> r_rat
    s_comp --> r_comp
    s_notas --> r_notas
    s_prog --> r_prog

    r_ex --> pg
    r_rat --> pg
    r_comp --> pg
    r_notas --> pg
    r_est --> pg
    r_pd --> pg
    r_prog --> pg
    p_tut --> gem
```

### Contratos de rutas y aislamiento de autorización (`backend/internal/server/router/route.go:110-143`)

| Grupo / Middleware | Ruta HTTP | Handler | Regla clave de seguridad / dominio |
|---|---|---|---|
| `/internal` · `RequireTokenMaestro` | `POST /internal/lti/mint-metrics-token` | `MetricsTokenHandler.MintHandler` | Comparación `subtle.ConstantTimeCompare`; `503` si falta `METRICS_TOKEN_SECRET`/`METRICS_API_TOKEN`; acuña `Claims{sid, cid, nbid, rol, exp}` (24 h). |
| `/internal` · `RequireTokenMaestro` | `POST /internal/lti/ingreso` | `IngresoHandler.RegistrarHandler` | UPSERT en `estudiantes` con nombre, correo, `rol`, `lis_result_sourcedid` y `lis_outcome_service_url` (no sobrescribe previos con NULL). |
| `/internal` · `RequireMaestroODocente` | `POST /internal/competencias` | `CompetenciasHandler.CargarHandler` | Reemplaza el mapeo por cuadernillo en `ejercicio_competencias` (trigger `tope_competencias_por_ejercicio`). |
| `/internal` · `RequireMaestroODocente` | `POST /internal/notas` | `NotasHandler.RegistrarHandler` | Verifica `CursoAutorizado(c, input.CourseID)`; UPSERT sin pisar `enviado_a_moodle_en`. |
| `/internal` · `RequireMaestroODocente` | `GET /internal/curso/:curso/panel` | `PanelDocenteHandler.PanelHandler` | Verifica `CursoAutorizado`; degrada por sección (`no_disponible`) si falla alguna consulta; incluye `CompetenciasDelCurso`. |
| `/internal` · `RequireMaestroODocente` | `GET /internal/curso/:curso/estudiante/:estudiante` | `PanelDocenteHandler.FichaHandler` | Recorrido por ejercicio + microcompetencias (admite `?cuadernillo=semana_XX`). |
| `/internal` · `RequireMaestroODocente` | `POST /internal/curso/:curso/corte` | `PanelDocenteHandler.CorteHandler` | Excluye instructores; guarda snapshot transaccional en `corte_competencia` con señales y umbrales JSONB. |
| `/api` · `RequireMetricsToken` | `POST /api/exercises/attempts` | `ExerciseHandler.CreateAttemptHandler` | Acepta `passed`, `failed`, `sin_validar`; pisa `student_id`/`course_id` con `IdentidadVerificada(c)`. |
| `/api` · `RequireMetricsToken` | `POST /api/cuadernillos/ratings` | `CuadernilloRatingHandler.CreateCuadernilloHandler` | Valida `rating` 1–5, `tiempo` 1–4, `freno` en lista cerrada, `submitted_at` obligatorio; identidad desde token. |
| `/api` · `RequireMetricsToken` | `GET /api/mi-progreso` | `ProgresoHandler.MiProgresoHandler` | Exige identidad del token (sin `?student_id=`); devuelve cuadernillos y competencias del alumno. |
| `/api` · `RequireMetricsToken` | `POST /api/exercise/tutorIA` | `handler.ChatHandler` (`tutorHub.go:13`) | Protegido para impedir abuso de cuota Gemini desde una celda; semáforo `chan *genai.Client` (cap 2) y failover en `500 ms`. |

> **Precisión sobre módulos del repositorio:** En el código real **no** existe un archivo `estudiantesHandler.go`; la ingestión de identidad de estudiantes la atiende `IngresoHandler` (`backend/internal/handler/ingresoHandler.go:17`) y las consultas de listado/ficha/competencias pasan por `PanelDocenteHandler`, apoyándose ambos en `EstudiantesRepository` (`backend/internal/repository/estudiantesRepository.go:16`). Asimismo, `backend/pkg/tutor/prompt.go:72` contiene una errata menor inofensiva en el texto de la instrucción 5 (`"Terminar gtutorBuildTutorPromptenerando..."`); y el endpoint del tutor conserva `/api/exercise/tutorIA` en singular por compatibilidad con `tutor_bridge.py:52`.

---

## 4. Modelo C4 — Nivel 3B: Componentes del Contenedor Jupyter / Tornado y Cuadernillo

Dado que el alumno recibe un **único archivo `.ipynb`** sin módulos Python ni imágenes al lado, toda la arquitectura cliente–kernel–servidor Tornado se diseña para operar de forma autocontenida, sin exponer tokens del backend ni soluciones al proceso del navegador ni al kernel del estudiante.

### Diagrama 4 — C4 Nivel 3B: Capas del Contenedor Jupyter / Tornado y Cuadernillo

```mermaid
flowchart TB
    subgraph browser_layer["Navegador Web (nbclassic)"]
        cjs["custom.js - Telemetria, localStorage, sendBeacon, oculta ava-motor y auto-ejecuta"]
        tjs["tutor_ia.js - UI chat y barrera anti-assert (excluye test_* y pruebas ocultas)"]
        fjs["formgrader_ayuda.js - Guia Generate/Release/Collect/Autograde y UI borrar/subir notas"]
    end

    subgraph kernel_layer["Kernel Python del Cuadernillo (.ipynb autocontenido)"]
        celda["Celda ava-motor (zlib + base64) - Descomprimida e inyectada por constructor.py"]
        am["ava_motor.py - Motor XP, quices, pistas, revisar() SHA-256, sin_usar() AST"]
        pu["pseudo_uis.py - Analizador, interprete PS01-PS14 (incl. Para), trazas, SVG, traductor Python"]
        celda --> am
        celda --> pu
    end

    subgraph tornado_layer["Servidor Tornado (jupyter_server 1.x / nbclassic)"]
        mb["metrics_bridge.py - POST /nbgrader-metrics/evento y enviar_evento_sincrono()"]
        tb["tutor_bridge.py - GET /tutor-ia/estado, POST /preguntar, cuota en .ava_tutor/estado.json"]
        pb["panel_bridge.py - /panel, /entregar, /correccion, ValorarHandler (solo alumno)"]
        pdb["panel_docente_bridge.py - /panel-docente, Ficha, API JSON, CorteHandler (solo docente)"]
        ab["admin_bridge.py - /ava-admin/* y gancho AutogradeHandler.post (solo docente)"]
        nbxc["nbexchange_cliente/ - Plugin vendorizado edina + ava.py (AutenticacionJupyterHub)"]
    end

    subgraph cli_layer["Scripts CLI en /usr/local/bin/ (misma logica que bridges)"]
        cli_pub["publicar_cuadernillo.py - ava_publicacion.json + release"]
        cli_ent["entregar_cuadernillo.py - fetch, versiones _vN, archivados 15 min"]
        cli_not["registrar_notas.py - Lee gradebook.db y POST /internal/notas"]
        cli_com["cargar_competencias.py - POST /internal/competencias"]
        cli_aux["sembrar_cuadernillo.py y borrar_cuadernillo.py"]
    end

    subgraph local_fs["Disco y Volumenes del Contenedor"]
        fs_work[("/home/jovyan/work - .ipynb, .ava_tutor/estado.json, .ava_publicados.json")]
        fs_nbg[("/srv/nbgrader (solo docente) - source, release, submitted, autograded, gradebook.db")]
        fs_tpl[("/opt/plantillas (solo imagen docente) - notebook_semana + competencias.json")]
    end

    ext_api["api_go :8080"]
    ext_nbx["nbexchange :9000"]

    cjs -->|"POST + X-XSRFToken o sendBeacon ?_xsrf"| mb
    cjs -->|"Carga script y auto-ejecuta"| celda
    tjs -->|"GET estado / POST preguntar"| tb
    fjs -->|"GET actividades / POST borrar y registrar-notas"| ab

    mb -->|"Bearer STUDENT_METRICS_TOKEN"| ext_api
    tb -->|"Bearer STUDENT_METRICS_TOKEN"| ext_api
    pb -->|"reutiliza enviar_evento_sincrono()"| mb
    pb -->|"GET /api/mi-progreso"| ext_api
    pb -->|"invoca en caliente"| cli_ent
    pb -->|"entregar / feedback"| nbxc

    pdb -->|"Fuente 1: GET/POST /internal/*"| ext_api
    pdb -->|"Fuente 2: historial/publicados"| nbxc
    pdb -->|"Fuente 3 y 4: carpetas + gradebook SQLite RO"| fs_nbg

    ab -->|"gancho post-Autograde (thread daemon)"| cli_not
    ab -->|"borrado seguro"| cli_aux
    cli_not -->|"POST /internal/notas"| ext_api
    cli_com -->|"POST /internal/competencias"| ext_api
    cli_pub --> nbxc
    cli_ent --> nbxc
    nbxc -->|"HTTP + JUPYTERHUB_API_TOKEN"| ext_nbx

    tb --- fs_work
    cli_ent --- fs_work
    cli_pub --- fs_nbg
    cli_not --- fs_nbg
    cli_aux --- fs_tpl
    cli_com --- fs_tpl
```

### Política XSRF y cruce de fuentes en los 5 bridges Tornado

| Bridge / Handler | Rol habilitado | Rutas principales | Protección de sesión y XSRF | Fuentes que cruza |
|---|---|---|---|---|
| `metrics_bridge.py` (`MetricsEventoHandler`) | Alumno | `POST /nbgrader-metrics/evento` | `@web.authenticated` + **XSRF activo** (`X-XSRFToken` en `fetch` o `?_xsrf=` en `sendBeacon`). | Entorno LTI congelado → `api_go` (`/api/exercises/attempts`, `/api/cuadernillos/ratings`). |
| `tutor_bridge.py` (`TutorEstadoHandler`, `TutorPreguntaHandler`) | Alumno | `GET /tutor-ia/estado`, `POST /tutor-ia/preguntar`, `GET /tutor-ia/static/tutor_ia.js` | `@web.authenticated`; sobrescribe `check_xsrf_cookie()` (`:211`). **Estático acotado** por regex a `tutor_ia\.js` (`:404`). | Entorno LTI + `/home/jovyan/work/.ava_tutor/estado.json` → `api_go` (`/api/exercise/tutorIA`). |
| `panel_bridge.py` (`PanelHandler`, `EntregarHandler`, `CorreccionHandler`, `ValorarHandler`) | Alumno | `GET /panel`, `POST /panel/entregar`, `GET /panel/correccion/:t`, `GET/POST /panel/valorar/:c` | `@web.authenticated`; `ValorarHandler.check_xsrf_cookie()` (`:853`) lee `_xsrf` también del cuerpo `<form>` (evita el `403` silencioso de `HubOAuth._get_user_cookie`). | `api_go` (`/api/mi-progreso`) + `.ava_publicados.json` + `.ava_entregas.json` + `nbexchange` (vía `entregar_cuadernillo.main()`). |
| `panel_docente_bridge.py` (`PanelDocenteHandler`, `FichaHandler`, `EstudianteDetalleHandler`, `CorteHandler`) | Docente | `GET /panel-docente`, `/estudiante/:id`, `/api/estudiante/:id`, `POST /panel-docente/corte` | `@web.authenticated` + **XSRF activo** en `POST /corte` (`X-XSRFToken`). | **4 fuentes:** (1) `api_go` `/internal/*`, (2) `nbexchange` (`_publicados`, `_historial`), (3) disco `/srv/nbgrader/{curso}/{source,release,submitted,autograded}`, (4) `gradebook.db` en **solo lectura** SQLite. |
| `admin_bridge.py` (`ActividadesHandler`, `BorrarHandler`, `NotasHandler`) | Docente | `GET /ava-admin/actividades`, `POST /ava-admin/borrar`, `POST /ava-admin/registrar-notas` | `@web.authenticated` + **XSRF activo** (`X-XSRFToken`). Envuelve `AutogradeHandler.post` (`:128-162`) reaplicando `check_xsrf` y `check_notebook_dir`. | `borrar_cuadernillo.py` + `registrar_notas.py` → `gradebook.db` y `POST /internal/notas`. |

> **Actualización verificada sobre `pseudo_uis.py`:** A diferencia de la nota antigua en `docs/ARCHITECTURE.md §7.4`, el código vigente (`notebook/cuadernillos/motor/pseudo_uis.py:88-89`, actualizado el `2026-10-05`) **sí implementa el ciclo `Para` / `FinPara`** junto a `Definir`, `Constante`, `Leer`, `Escribir`, `Si` y `Mientras`, además del catálogo pedagógico de errores **`PS01`–`PS14`** (`:343-935`), trazas de memoria, diagramas SVG sin dependencias externas y traductor `traducir_a_python()` (`:3183`).

---

## 5. Diagrama de Secuencia 1 — Autenticación SSO LTI 1.1, Aprovisionamiento por Rol y Acuñación HMAC

Cada lanzamiento desde Moodle valida la firma OAuth 1.0a sobre la URL pública **HTTPS**, verifica que el rol del usuario no haya cambiado respecto al contenedor activo, persiste la identidad (incluidos los campos de *Basic Outcomes*), acuña un token HMAC-SHA256 acotado a persona/curso/rol y levanta la imagen y los volúmenes correspondientes.

### Diagrama 5 — Secuencia 1: SSO LTI 1.1, Cambio de Rol y Tokens HMAC

```mermaid
sequenceDiagram
    actor U as Usuario (Estudiante o Docente)
    participant M as Moodle-UIS (lms.uis.edu.co)
    participant C as Caddy (proxy_caddy)
    participant H as JupyterHub (LTIRoleAuthenticator + SpawnerAva)
    participant A as api_go (:8080)
    participant DB as PostgreSQL 16
    participant D as Docker Engine
    participant S as Contenedor (alumno o docente)

    U->>M: Abre actividad externa Curso 41333
    M->>C: POST /hub/lti/launch (OAuth 1.0a, roles, user_id, email, sourcedid, outcome_url)
    C->>H: Reverse proxy (X-Forwarded-Proto: https)
    H->>H: LTI11Authenticator valida oauth_signature y timestamp (max 30s)
    H->>H: Calcula es_instructor (instructor / teachingassistant / admin)

    alt Rol cambio respecto a usuario.admin en hub_estado
        H->>D: usuario.stop() y polling remove_object() (hasta 30s)
        D-->>H: Contenedor anterior descartado (impide fuga de nbgrader_shared)
    end

    H->>H: Asigna admin=es_instructor y grupo formgrade-curso o nbgrader-curso
    H->>H: Ejecuta auth_state_hook -> auth_state_a_env()
    H->>A: POST /internal/lti/ingreso (Bearer METRICS_API_TOKEN)
    A->>DB: UPSERT estudiantes (nombre, email, rol, sourcedid, outcome_url, ingresos+1)
    DB-->>A: OK
    A-->>H: 200 OK

    alt es_instructor == true
        H->>A: POST /internal/lti/mint-metrics-token (rol="docente")
        A-->>H: 200 token HMAC-SHA256 (METRICS_DOCENTE_TOKEN, 24h)
        H->>H: Imagen IMAGEN_DOCENTE, vol ava-trabajo + nbgrader_shared rw, 1536M, /formgrader
    else es_instructor == false
        H->>A: POST /internal/lti/mint-metrics-token (rol="")
        A-->>H: 200 token HMAC-SHA256 (STUDENT_METRICS_TOKEN, 24h)
        H->>H: Imagen IMAGEN_ALUMNO, solo vol ava-trabajo, 768M, ServerApp, /panel
    end

    H->>D: SpawnerAva.create_object() (espera hasta 90s, force remove a los 10s si 409)
    D->>S: Arranca entrypoint.sh segun ALUMNO_ROL
    S-->>H: Servidor listo (start_timeout=300s, http_timeout=180s)
    H-->>C: 302 Redirect con cookies SameSite=None y Secure
    C-->>U: Carga /panel (alumno) o /formgrader (docente)
```

---

## 6. Diagrama de Secuencia 2 — Ciclo Completo de Cuadernillos, Autocalificación y Publicación Automática de Notas

El ciclo separa estrictamente el contenido fuente con soluciones (solo en la imagen del docente y `source/`) de la versión del alumno (distribuida vía HTTP por `nbexchange`), garantizando trazabilidad desde `build.py` hasta `/panel` y `/panel-docente`.

### Diagrama 6 — Secuencia 2: Ciclo de Cuadernillos, Autograde y Publicación Automática de Notas

```mermaid
sequenceDiagram
    actor D as Docente
    participant B as build.py (local / CI)
    participant CD as Contenedor Docente (/formgrader + admin_bridge)
    participant X as nbexchange (:9000 + SQLite)
    participant CA as Contenedor Alumno (/panel + entregar_cuadernillo)
    actor A as Estudiante
    participant API as api_go (:8080)
    participant DB as PostgreSQL 16
    participant M as Moodle-UIS (Basic Outcomes)

    B->>B: Generador Python -> cuadernillo.ipynb (celda ava-motor zlib+base64) + competencias.json
    Note over B,CD: docker build (Dockerfile.docente) copia /opt/plantillas/ y competencias.json
    CD->>CD: entrypoint.sh siembra source/semana_XX con cp -n (sin pisar ediciones)
    CD->>API: cargar-competencias -> POST /internal/competencias (Bearer DOCENTE)
    API->>DB: Transaccion en ejercicio_competencias (trigger max 2 competencias)

    D->>CD: Formgrader: Generate (ClearSolutions + ClearHiddenTests -> release/)
    D->>CD: publicar-cuadernillo semana_XX [abre] [cierra] (o Release)
    CD->>X: HTTP Release con ava_publicacion.json (version SHA-256)

    A->>CA: Ingresa o abre GET /panel
    CA->>X: entregar_cuadernillo.main() -> HTTP List / Fetch (autenticado con token Hub)
    X-->>CA: Copia semana_XX.ipynb (o _v2 si cambio hash, archiva tras 15 min ausente)
    A->>CA: Resuelve ejercicios y pulsa Entregar (POST /panel/entregar)
    CA->>X: HTTP Submit (identidad user_id LTI resuelta por UsuarioAva)

    D->>CD: Formgrader: Collect
    CD->>X: HTTP Collect -> submitted/{student_id}/semana_XX/
    D->>CD: Formgrader: Autograde (ejecuta pruebas visibles + ocultas)
    CD->>CD: admin_bridge.py intercepta AutogradeHandler.post y guarda score en gradebook.db
    CD-->>D: Respuesta inmediata de Autograde (success: true)

    par Hilo daemon en segundo plano (_subir_notas_en_segundo_plano)
        CD->>CD: registrar_notas.registrar("semana_XX") lee gradebook.db
        CD->>API: POST /internal/notas (origen="nbgrader", Bearer METRICS_DOCENTE_TOKEN)
        API->>API: CursoAutorizado(c, course_id)
        API->>DB: UPSERT cuadernillo_notas (NO sobrescribe enviado_a_moodle_en)
    end

    A->>CA: Abre GET /panel
    CA->>API: GET /api/mi-progreso (Bearer STUDENT_METRICS_TOKEN)
    API-->>CA: Nota oficial (origen="nbgrader") y progreso por competencia
    D->>CD: Abre GET /panel-docente
    CD->>API: GET /internal/curso/:curso/panel
    API-->>CD: Notas, entregas, valoraciones y niveles N1/N2/N3

    Note over DB,M: Gancho reservado: enviado_a_moodle_en y estudiantes.lis_result_sourcedid persisten listos. Envio replaceResult a Moodle NO activado porque solo la mitad del salon participo en el grupo experimental.
```

---

## 7. Diagrama de Secuencia 3 — Pipeline de Telemetría, Abandono `sin_validar` y Clasificación `N1/N2/N3`

La telemetría captura no solo intentos exitosos y fallidos, sino también **abandonos reales** (`sin_validar`) cuando un estudiante acumula errores en una celda de solución y cierra la pestaña sin ejecutar la celda de prueba. La competencia no se incrusta en cada intento: se resuelve dinámicamente por `JOIN`, permitiendo corregir etiquetas retroactivamente.

### Diagrama 7 — Secuencia 3: Telemetría, Abandono `sin_validar` y Clasificación `N1/N2/N3`

```mermaid
sequenceDiagram
    actor E as Estudiante
    participant NB as custom.js (Navegador nbclassic)
    participant LS as localStorage
    participant MB as metrics_bridge.py (Tornado)
    participant API as api_go (ExerciseHandler / PanelDocenteHandler)
    participant DB as PostgreSQL 16
    participant D as panel_docente_bridge.py (Docente)

    E->>NB: Ejecuta celda de solucion (solution=true, grade!=true)
    alt Ocurre error en ejecucion
        NB->>LS: Bufferiza error {cell_id, timestamp, error_type, error_message}
    end

    alt Caso A: Ejecuta celda de prueba (grade=true, test_ejercicio_N)
        NB->>LS: Lee y reserva errores acumulados del ejercicio
        NB->>MB: POST /nbgrader-metrics/evento (X-XSRFToken, validation_result passed/failed)
        MB->>MB: Verifica sesion y XSRF, agrega IDENTIDAD LTI y cuadernillo_id
        MB->>API: POST /api/exercises/attempts (Bearer STUDENT_METRICS_TOKEN)
        API->>API: IdentidadVerificada(c) pisa student_id y course_id del cuerpo
        API->>DB: TX INSERT exercise_attempts + attempt_errors (ON DELETE CASCADE)
        DB-->>API: OK
        API-->>MB: 201 Created
        MB-->>NB: 204 No Content
        NB->>LS: Limpia buffer (si 403/502, restaura errores para siguiente intento)
    else Caso B: Cierra pestana sin validar (evento unload)
        NB->>LS: Detecta errores pendientes sin celda de prueba ejecutada
        NB->>MB: navigator.sendBeacon /nbgrader-metrics/evento?_xsrf=... (validation_result="sin_validar")
        MB->>API: POST /api/exercises/attempts (Bearer STUDENT_METRICS_TOKEN)
        API->>DB: TX INSERT intento sin_validar + attempt_errors
    end

    D->>API: GET /internal/curso/:curso/panel o /estudiante/:id
    API->>DB: SQL sqlCompetencias() con JOIN ejercicio_competencias y filtro en_alcance IS NOT FALSE
    DB-->>API: Filas filtradas (excluye stub: no aprobo y todos sus errores son NotImplementedError)
    API->>API: nivelDe() -> service.NivelCompetencia() -> nil, N1, N2 o N3 + motivo legible
    API-->>D: JSON con señales y niveles (I1/mCP17, I3/mCC87, I4/mCC103)

    opt Docente congela corte del estudio (pre / post)
        D->>API: POST /panel-docente/corte (X-XSRFToken, etiqueta="pre")
        API->>DB: TX UPSERT corte_competencia (nivel, señales crudas y umbrales JSONB)
        DB-->>API: Corte auditable y reproducible guardado
    end
```

---

## 8. Diagrama de Secuencia 4 — Tutor IA Socrático con Barrera Anti-Fuga, Cuota y Failover Gemini

El Tutor IA aplica defensa en profundidad para cumplir su rol pedagógico (no regalar respuestas), controlar costos y mantener disponibilidad frente a congestión `503`/`429` de Google Gemini.

### Diagrama 8 — Secuencia 4: Tutor IA Socrático, Barrera Anti-Fuga y Failover

```mermaid
sequenceDiagram
    actor E as Estudiante
    participant JS as tutor_ia.js (Navegador)
    participant TB as tutor_bridge.py (Tornado)
    participant FS as Volumen work/.ava_tutor/estado.json
    participant API as api_go (ChatHandler + pkg/tutor)
    participant G1 as Gemini Primary (gemini-3.5-flash)
    participant G2 as Gemini Alterno (gemini-3.5-flash-lite)

    E->>JS: Abre cuadernillo y escribe duda
    JS->>JS: contexto_del_ejercicio() lee solo enunciado markdown + celda solution=true
    JS->>JS: Barrera anti-fuga: aborta si grade=true, ^test_, INICIO PRUEBAS OCULTAS o assert
    JS->>TB: POST /tutor-ia/preguntar {mensaje, contexto, cuadernillo}

    TB->>TB: @web.authenticated, valida HABILITADO y _cuadernillo_pedido()
    TB->>FS: Consulta cuota por cuadernillo (memoria autoritativa, disco persistente)
    alt restantes <= 0
        TB-->>JS: 429 Ya usaste tus 5 preguntas de este cuadernillo
    else pregunta en vuelo para ese cuadernillo
        TB-->>JS: 409 Espera la respuesta anterior (ESTADO.tomar/soltar)
    else cupo disponible
        TB->>TB: Arma ApiMessage (mensaje<=2000, contexto<=4000, historial<=4000)
        TB->>API: POST /api/exercise/tutorIA (Bearer STUDENT_METRICS_TOKEN, timeout=60s)
        API->>API: Verifica HayClientes() (503 si 0 claves)
        API->>API: Toma cliente de GeminiClientsPool (chan *genai.Client, cap 2)
        API->>API: BuildTutorPrompt() (5 pasos socraticos + regla anti-solucion)
        API->>G1: GenerateContent(ctx, gemini-3.5-flash, prompt)

        alt Error transitorio (503 UNAVAILABLE / 429 RESOURCE_EXHAUSTED / HIGH DEMAND)
            G1-->>API: 503 / 429
            API->>API: Espera 500 ms (respetando ctx.Done())
            API->>G2: Failover GenerateContent(ctx, gemini-3.5-flash-lite, prompt)
            G2-->>API: Respuesta socratica (~1s)
        else Respuesta exitosa directa
            G1-->>API: Respuesta socratica + bloque de estado interno
        end

        API->>API: Libera cliente al pool (defer)
        alt Todos congestionados
            API-->>TB: 503 ErrCongestionado
            TB-->>JS: 502 saturado (NO se descuenta pregunta)
        else Exito
            API-->>TB: 200 text/plain (respuesta completa con resumen de estado)
            TB->>FS: registrar_turno(): usadas+1 y guarda historial completo (os.replace atomico)
            TB->>TB: _quitar_bloque_estado() oculta la contabilidad interna al alumno
            TB-->>JS: 200 JSON {respuesta limpia, usadas, restantes, max: 5}
        end
    end
```

---

## 9. Modelo de Datos PostgreSQL 16 (`v2`–`v7`), Clasificador `N1/N2/N3` y Despliegue Dual

### 9A. Diagrama Entidad-Relación (`erDiagram`) — Esquema PostgreSQL 16 (`v2`–`v7`)

El esquema vigente parte de `database/schema_v2.sql` (montado en `/docker-entrypoint-initdb.d/schema.sql`) y recibe las migraciones aditivas e idempotentes `v3`–`v7` aplicadas por `servidor/instalar.sh:434-436`. El archivo `database/schema.sql` (v1) permanece en el repositorio solo como referencia histórica y **no se utiliza**.

Nótese el principio rector de diseño: *curso*, *cuadernillo*, *ejercicio* y *estudiante* no son entidades maestras duplicadas, sino referencias por clave de negocio (`course_id`, `cuadernillo_id`, `exercise_id`, `student_id`) cruzadas mediante vistas y `JOIN` dinámicos.

```mermaid
erDiagram
    exercise_attempts {
        UUID id PK
        VARCHAR course_id
        VARCHAR cuadernillo_id
        VARCHAR exercise_id
        VARCHAR student_id
        TIMESTAMPTZ attempt_at
        VARCHAR validation_result "passed | failed | sin_validar"
        TIMESTAMPTZ received_at
        SMALLINT puntos_maximos
        VARCHAR codigo_celda
        SMALLINT orden
    }

    attempt_errors {
        UUID id PK
        UUID attempt_id FK "ON DELETE CASCADE"
        VARCHAR cell_id
        VARCHAR error_type
        TEXT error_message
        TIMESTAMPTZ occurred_at
    }

    cuadernillo_ratings {
        UUID id PK
        VARCHAR course_id UK
        VARCHAR cuadernillo_id UK
        VARCHAR student_id UK
        TIMESTAMPTZ submitted_at
        SMALLINT rating "CHECK 1..5"
        TEXT comment
        SMALLINT tiempo "CHECK 1..4 (v4)"
        VARCHAR freno "lista cerrada (v4)"
        BOOLEAN entregado "v4"
        VARCHAR origen "panel | notebook (v4)"
    }

    competencias {
        VARCHAR id PK "I1..I7"
        VARCHAR codigo_anterior "mCP17, mCC87, mCC103, mCP88..."
        TEXT descripcion "I1 ajustada en v6"
        BOOLEAN en_alcance "TRUE solo I1, I3, I4 (v5 + v7)"
    }

    ejercicio_competencias {
        VARCHAR cuadernillo_id PK
        VARCHAR exercise_id PK
        VARCHAR competencia_id PK, FK
    }

    cuadernillo_notas {
        UUID id PK
        VARCHAR course_id UK
        VARCHAR cuadernillo_id UK
        VARCHAR student_id UK
        NUMERIC puntos_obtenidos
        NUMERIC puntos_maximos
        TIMESTAMPTZ calificado_en
        VARCHAR origen "nbgrader | provisional"
        TIMESTAMPTZ enviado_a_moodle_en "reservado LTI Outcomes"
    }

    estudiantes {
        VARCHAR course_id PK
        VARCHAR student_id PK
        VARCHAR nombre
        VARCHAR email
        VARCHAR usuario_hub
        VARCHAR rol "estudiante | instructor"
        TEXT lis_result_sourcedid "v3 Basic Outcomes"
        TEXT lis_outcome_service_url "v3 Basic Outcomes"
        TIMESTAMPTZ primer_ingreso
        TIMESTAMPTZ ultimo_ingreso
        INTEGER ingresos
    }

    corte_competencia {
        UUID id PK
        VARCHAR course_id UK
        VARCHAR student_id UK
        VARCHAR competencia_id UK, FK
        TIMESTAMPTZ tomado_en
        VARCHAR etiqueta UK "pre | post | corte N"
        SMALLINT nivel "NULL | 1 | 2 | 3 (v5)"
        INTEGER vistos
        INTEGER resueltos
        INTEGER intentos
        INTEGER fallos
        INTEGER abandonos
        JSONB umbrales "reproducibilidad"
    }

    exercise_attempts ||--o{ attempt_errors : "registra errores"
    competencias ||--o{ ejercicio_competencias : "etiqueta diseno"
    competencias ||--o{ corte_competencia : "congela nivel"
    ejercicio_competencias }o..o{ exercise_attempts : "JOIN logico por cuadernillo y ejercicio"
    estudiantes ||..o{ exercise_attempts : "JOIN logico por course_id y student_id"
    estudiantes ||..o{ cuadernillo_ratings : "JOIN logico por course_id y student_id"
    estudiantes ||..o{ cuadernillo_notas : "JOIN logico por course_id y student_id"
    estudiantes ||..o{ corte_competencia : "JOIN logico por course_id y student_id"
```

#### Evolución de migraciones y objetos derivados (vistas y trigger)

| Archivo | Aporte principal al esquema |
|---|---|
| `schema_v2.sql` | Base completa: `exercise_attempts`, `attempt_errors`, `cuadernillo_ratings`, `competencias` (catálogo `I1`–`I7` con descripción de `I1` ya corregida), `ejercicio_competencias`, `cuadernillo_notas`, `estudiantes`, y vistas `errores_por_competencia`, `exercise_stats`, `exercise_common_errors`, `cuadernillo_rating_summary`, `cuadernillo_rating_frenos`. |
| `migracion_v2.sql` | Columnas `puntos_maximos`, `codigo_celda`, `orden`; habilitación de `sin_validar` en CHECK; recrea `exercise_stats` añadiendo columna `abandonos`. |
| `migracion_v3.sql` | Crea tabla `estudiantes` (identidad LTI + `lis_result_sourcedid` y `lis_outcome_service_url`). |
| `migracion_v4.sql` | Extiende `cuadernillo_ratings` con `tiempo` (1–4), `freno` (6 valores cerrados), `entregado`, `origen`; crea vista `cuadernillo_rating_frenos`. |
| `migracion_v5.sql` | Añade `competencias.en_alcance` (`TRUE` inicial para `I1`, `I3`, `I4`, `I7`), trigger diferido `tope_competencias_por_ejercicio` (máx. 2 competencias por ejercicio), vista `senales_competencia` (con filtro corregido de stubs `NotImplementedError`) y tabla `corte_competencia`. |
| `migracion_v6.sql` | Alinea la descripción de `I1` (`mCP17`) con el alcance de primer semestre (*"Aplica conocimientos matemáticos para la solución de problemas usando programación."*), retirando menciones a álgebra lineal/cálculo/métodos numéricos. |
| `migracion_v7.sql` | Marca **`I7` (`mCP88`) con `en_alcance = FALSE`**: investigar y seleccionar fuentes confiables no se mide mediante celdas calificadas ni quices sin telemetría. **Quedan exactamente 3 microcompetencias en alcance: `I1` (`mCP17`), `I3` (`mCC87`) e `I4` (`mCC103`).** |

> **Cobertura empírica en `notebook/cuadernillos/competencias.json`:** En las 12 semanas (`semana_01`–`semana_12`) se registran **49 claves de ejercicio** (`69` relaciones en total: `29` de una sola etiqueta y `20` de doble etiqueta, respetando el trigger `<= 2`), distribuidas en **`I3` (`mCC87`): 47**, **`I1` (`mCP17`): 18** e **`I4` (`mCC103`): 4** (`semana_11` y `semana_12`, `ejercicio_2` y `ejercicio_3`). *(Nota: los `.ipynb` compilados en `notebook/notebook_semana/` contienen 44 ejercicios vivos; 5 entradas residuales de semanas 03–06 permanecen acumuladas en `competencias.json` hasta su próxima sincronización con `cargar-competencias`.)*

---

### 9B. Diagrama de Estados (`stateDiagram-v2`) — Clasificador `NivelCompetencia()`

El cálculo de nivel **no vive en SQL**: reside en Go (`backend/internal/service/nivelCompetencia.go:58-104`) invocado desde `nivelDe()` (`backend/internal/handler/panelDocenteHandler.go:221-244`), permitiendo recalibrar umbrales sin migrar la base y guardarlos en `corte_competencia.umbrales` para reproducibilidad científica.

```mermaid
stateDiagram-v2
    [*] --> EvaluarAlcance: Consulta senales reales (excluye stub puro NotImplementedError)

    state EvaluarAlcance <<choice>>
    EvaluarAlcance --> NoDisponible: en_alcance == NULL (falta migracion v5)
    EvaluarAlcance --> FueraDeAlcance: en_alcance == FALSE (I7/mCP88 en v7, I2/mCC85, I5/mCA14, I6/mCA65)
    EvaluarAlcance --> EvaluarEvidencia: en_alcance == TRUE (solo I3/mCC87, I1/mCP17, I4/mCC103)

    NoDisponible --> [*]: nivel = nil (despliegue incompleto)
    FueraDeAlcance --> [*]: nivel = nil (no se mide con trazas de actividad)

    state EvaluarEvidencia <<choice>>
    EvaluarEvidencia --> SinEvidencia: vistos < 3 (MinimoEvidencia)
    EvaluarEvidencia --> Clasificar: vistos >= 3 (cobertura = resueltos/vistos, costo = fallos/max(resueltos,1))

    SinEvidencia --> [*]: nivel = nil (distinto de N1)

    state Clasificar <<choice>>
    Clasificar --> N3: cobertura >= 0.80 Y costo < 2.0 Y abandonos < 3
    Clasificar --> N2: cobertura >= 0.40 (sin cumplir alguna condicion de N3)
    Clasificar --> N1: cobertura < 0.40

    N3 --> N2: Nuevo intento sube costo >= 2.0, abandonos >= 3 o baja cobertura < 0.80
    N2 --> N3: Resuelve ejercicios y logra cobertura >= 0.80, costo < 2.0 y abandonos < 3
    N2 --> N1: Baja cobertura < 0.40 al abrir nuevos ejercicios
    N1 --> N2: Alcanza cobertura >= 0.40
```

#### Constantes y semántica del clasificador (`backend/internal/service/nivelCompetencia.go:15-38`)

| Constante | Valor | Significado pedagógico y protección ante sesgos |
|---|---:|---|
| `MinimoEvidencia` | `3` | Debajo de 3 ejercicios vistos se devuelve `nil` (*sin evidencia suficiente*), evitando etiquetar erróneamente como `N1` a quien apenas empieza. |
| `CoberturaN3` | `0.80` | Proporción mínima `resueltos / vistos` para dominio alto. |
| `CoberturaN2` | `0.40` | Proporción mínima `resueltos / vistos` para nivel en desarrollo. |
| `CostoN3` | `2.0` | Tope de `fallos / max(resueltos, 1)`: distingue *"resolvió con soltura"* (`N3`) de *"resolvió a duras penas"* (`N2`), evitando inflación de `N3`. |
| `AbandonosN3` | `3` | Tope de **ejercicios distintos** abandonados en `sin_validar` y nunca resueltos después (evita que múltiples recargas de pestaña penalicen varias veces el mismo ejercicio). |

---

### 9C. Diagrama de Despliegue Dual (`flowchart TB`)

La infraestructura soporta dos modos de despliegue con un único `docker-compose.yml` base y un archivo de superposición (`servidor/docker-compose.tunel.yml`) que utiliza la directiva `!override` para no colisionar con puertos locales (`80/443`).

```mermaid
flowchart TB
    moodle["Moodle-UIS - https://lms.uis.edu.co"]

    subgraph pub["Modo 1: Servidor Publico (VM Hetzner / GCP con AVA_DOMINIO)"]
        p_dns["Internet HTTPS :80 / :443 - Certificado TLS Let's Encrypt automatico"]
        p_caddy["proxy_caddy (./Caddyfile) - {$AVA_DOMINIO} + CSP frame-ancestors"]
        p_hub["jupyterhub:8000 (stack interno identico: nbexchange, api_go, postgres-db)"]
        p_dns --> p_caddy
        p_caddy -->|"reverse_proxy jupyterhub:8000"| p_hub
    end

    subgraph tun["Modo 2: Tunel Privado (servidor/docker-compose.tunel.yml)"]
        t_edge["Tailscale Funnel / Cloudflare Tunnel - Termina TLS en el borde publico"]
        t_loop["Loopback host 127.0.0.1:8081 (!override sin :80/:443)"]
        t_caddy["proxy_caddy (servidor/Caddyfile.tunel) - HTTP plano + header_up X-Forwarded-Proto https"]
        t_hub["jupyterhub:8000 (stack interno identico; api_go ports !override [])"]
        t_edge --> t_loop
        t_loop --> t_caddy
        t_caddy -->|"reverse_proxy + X-Forwarded-Proto: https"| t_hub
    end

    moodle -->|"POST https://AVA_DOMINIO/hub/lti/launch"| p_dns
    moodle -->|"POST https://maquina.ts.net/hub/lti/launch"| t_edge
```

#### Requisitos operativos críticos comunes a ambos modos

- **Firma OAuth 1.0a y `X-Forwarded-Proto: https`:** Moodle calcula `oauth_signature` sobre la URL `https://...`. En el modo túnel el tráfico llega en HTTP plano a Caddy; omitir `header_up X-Forwarded-Proto https` (`servidor/Caddyfile.tunel:17`) hace que JupyterHub reconstruya `http://...` y rechace todo lanzamiento con **`401 Invalid oauth_signature`**.
- **Sincronización NTP (< 30 s):** LTI 1.1 valida la ventana temporal del `oauth_timestamp`; un reloj desfasado bloquea el acceso sin mensaje claro (`timedatectl set-ntp true`).
- **Cookies en `iframe` y `SameSite=None; Secure`:** Configuradas en `c.JupyterHub.tornado_settings` (`hub_config/jupyterhub_config.py:517`) y heredadas por cada servidor de alumno. Debido al bloqueo estricto de cookies de terceros en Safari y ciertos perfiles de Chrome, la mitigación recomendada en Moodle-UIS es abrir la herramienta en **Ventana nueva**.
- **Zonas horarias:** Todas las columnas temporales son `TIMESTAMPTZ` (almacenadas en UTC). Los contenedores corren sin `TZ` explícita, diferenciando 3 relojes (`attempt_at`/`occurred_at` del navegador, `received_at` de `api_go`, `submitted_at` sellado en `panel_bridge.py:961`).

---

## 10. Síntesis de Decisiones Arquitectónicas y Deudas Técnicas Transparentes

| Aspecto | Estado real en producción | Justificación / Recomendación futura |
|---|---|---|
| **LTI 1.1 vs. LTI 1.3** | LTI 1.1 (`OAuth 1.0a`) operativo | Viabilizó despliegue real en curso `41333` sin registro global en DSI; migración a LTI 1.3/AGS viable como evolución institucional. |
| **Notas hacia Moodle** | Captura de `sourcedid` + subida automática a PostgreSQL y paneles; `replaceResult` no activado | Decisión ética y experimental (50 % del salón en AVA vs. 50 % tradicional); infraestructura lista para activación en cohorte completa. |
| **Persistencia de chats Tutor IA** | Cuota (5 preguntas) e historial último turno en `/home/jovyan/work/.ava_tutor/estado.json` | Sobrevive recreaciones de contenedor; deuda documentada: migrar conteo y auditoría de turnos a una tabla SQL `tutor_consultas` en PostgreSQL. |
| **Anonimización estricta Gemini** | Sin `student_id`, `email`, notas ni `assert`s; aún envía `ALUMNO_NOMBRE` como saludo | Recomendado parametrizar a `"Estudiante"` en `tutor_bridge.py:48` para cero PII estricta en escalamiento. |
| **Reintento de telemetría** | Reencolado en `localStorage` para el siguiente intento o `sendBeacon` en `unload` | No existe cola con *backoff* en segundo plano; mitigación efectiva con pérdida mínima validada en operación real. |
| **Mapeo `competencias.json`** | 49 claves (`I3`=47, `I1`=18, `I4`=4); 44 ejercicios vivos en `.ipynb` | Reconstrucción limpia y recarga idempotente vía `cargar-competencias` al cerrar ajustes de semanas 03–06. |
| **Limpieza histórica** | `database/schema.sql` (v1), `plugins/api_export.py` y `STUDENT_METRICS_API_URL` permanecen sin uso | Mantener advertencia en documentación (ninguno es ejecutado en producción). |

---

*Documentos relacionados:* [01_INFORME_F1_ANALISIS_MOODLE_UIS.md](./01_INFORME_F1_ANALISIS_MOODLE_UIS.md) · [02_SRS_REQUERIMIENTOS_AVA.md](./02_SRS_REQUERIMIENTOS_AVA.md) · [04_MATRIZ_TRAZABILIDAD_AVA.md](./04_MATRIZ_TRAZABILIDAD_AVA.md) · [06_SELECCION_Y_JUSTIFICACION_TECNOLOGICA_A3_2.md](./06_SELECCION_Y_JUSTIFICACION_TECNOLOGICA_A3_2.md) · [07_MANUAL_DESPLIEGUE_Y_OPERACION_AVA.md](./07_MANUAL_DESPLIEGUE_Y_OPERACION_AVA.md) · [ARCHITECTURE.md](../ARCHITECTURE.md) · [API.md](../API.md) · [TELEMETRIA.md](../TELEMETRIA.md)
