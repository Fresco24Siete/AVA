# Matriz Maestra de Trazabilidad y Verificación — Proyecto AVA (`pg1435`)

> **Actividades oficiales del Plan `pg1435` (Tabla 2):**
> - **A2.4 (Fase 2 — `OE2`):** Validación y trazabilidad de requerimientos (`RF`, `RNF`, `RC`) frente a brechas de Moodle-UIS, historias de usuario y microcompetencias.
> - **A3.5 (Fase 3 — `OE3`):** Evidencia y tabla puente formal de pruebas unitarias, de integración y de aceptación del prototipo operativo.
>
> **Curso piloto:** `41333` — *Algoritmos y Programación* (Ingeniería en Inteligencia Artificial, EISI — UIS).  
> **Instancias documentadas:** Ensayo real en `lms.uis.edu.co` (curso `28053`, 23-ago-2026) y despliegue de cohorte en producción (curso `36074`, migraciones `v2`–`v7`).  
> **Base verificada en repositorio:** Commit `HEAD b5821e2` (03-nov-2026) y grafo AST local (`/home/bryan/AVA/graphify-out/graph.json`, `2.449` nodos, `5.262` aristas, `143` comunidades).  
> **Decisiones de alcance respetadas:**
> 1. **3 microcompetencias en alcance evaluativo** (`mCC87`/`I3`, `mCP17`/`I1`, `mCC103`/`I4`); exclusión deliberada de `mCP88` (`I7`) mediante `database/migracion_v7.sql` (`en_alcance = FALSE`).
> 2. **Sincronización de notas e integración LTI 1.1 Basic Outcomes:** subida automática tras *Autograde* a PostgreSQL y paneles (`admin_bridge.py`, `registrar_notas.py`, `cuadernillo_notas.enviado_a_moodle_en`) y captura/persistencia de `lis_result_sourcedid` + `lis_outcome_service_url`; devolución final `replaceResult` hacia el gradebook compartido de Moodle reservada y **no activada**, debido a que en el aula solo participó la mitad del salón (grupo experimental).

---

## 1. Metamodelo de Trazabilidad End-to-End

El siguiente diagrama vincula vertical y horizontalmente los objetivos específicos (`OE1`–`OE4`), las seis brechas detectadas en Moodle-UIS (`B1`–`B6`), el catálogo completo de **31 requerimientos** (`RF-01..14`, `RNF-01..10`, `RC-01..07`), las **18 historias de usuario** (`HU-01..HU-18`), los módulos verificados del repositorio AVA, las suites de aceptación (`A3.5`) y las **3 microcompetencias** evaluadas por trazas.

```mermaid
flowchart TD
    subgraph OE["Objetivos Específicos (Plan pg1435)"]
        OE1["OE1 / Fase 1: Diagnóstico Moodle-UIS"]
        OE2["OE2 / Fase 2: Ingeniería de Requerimientos"]
        OE3["OE3 / Fase 3: Arquitectura, Cuadernillos y Pruebas"]
        OE4["OE4 / Fase 4: Validación Experimental y Analítica"]
    end

    subgraph BR["Brechas Funcionales F1 (B1..B6)"]
        B1["B1: Ejecución Python sin instalación"]
        B2["B2: Puente pseudocódigo a Python"]
        B3["B3: Autocalificación multi-contenedor"]
        B4["B4: Tutor IA socrático sin regalar código"]
        B5["B5: Trazas por celda y analítica (3 mC)"]
        B6["B6: Gamificación y percepción sin impacto en nota"]
    end

    subgraph REQ["Requerimientos (31 en total)"]
        RFA["RF-01, RF-02: SSO LTI 1.1 y Spawner"]
        RFB["RF-03, RF-04: Build, publicación y _v2"]
        RFC["RF-05, RF-06: pseudo_uis y ava_motor"]
        RFD["RF-07, RF-08: Collect, Autograde y notas"]
        RFE["RF-09, RF-10: Telemetría y Tutor IA"]
        RFF["RF-11..RF-14: Valoración, paneles y cortes"]
        RNF["RNF-01..RNF-10: Calidad, seguridad y Ley 1581"]
        RC["RC-01..RC-07: Pedagogía, alcance 3 mC y aula"]
    end

    subgraph HU["Backlog Ágil Scrum (EP-01..EP-06 / HU-01..HU-18)"]
        H1["EP-01 (HU-01..HU-03): Acceso LTI y aislamiento"]
        H2["EP-02 (HU-04..HU-06): Ciclo de vida cuadernillos"]
        H3["EP-03 (HU-07..HU-09): Motor ABP y pseudocódigo"]
        H4["EP-04 (HU-10..HU-12): Entrega, autograde y notas"]
        H5["EP-05 (HU-13..HU-15): Telemetría y Tutor IA"]
        H6["EP-06 (HU-16..HU-18): Analítica N1/N2/N3 y cortes"]
    end

    subgraph COD["Implementación Real AVA (HEAD b5821e2)"]
        C1["hub_config/jupyterhub_config.py + Caddyfile"]
        C2["notebook/entrypoint.sh + Dockerfiles + nbexchange"]
        C3["notebook/cuadernillos/ (build, verificar, motor)"]
        C4["notebook/custom.js + bridges Python (Tornado)"]
        C5["backend/ Go 1.25 (router, middleware, service, tutor)"]
        C6["database/ PostgreSQL 16 (schema_v2 + v3..v7)"]
    end

    subgraph VER["Suites de Verificación (Entregable A3.5)"]
        V1["ENSAYO_REAL_2026-08-23.md (lms.uis.edu.co)"]
        V2["nbexchange/pruebas/prueba_integracion.sh"]
        V3["test_pseudo_uis.py + prueba_restricciones + prueba_huella"]
        V4["build.py (12/12) + verificar.py + retirados/versiones"]
        V5["INFORME_TELEMETRIA (79/79) + prueba_backend + customjs"]
        V6["prueba_fase7 (13/13) + Go tests + tutor_contexto"]
    end

    subgraph MC["Microcompetencias en Alcance (migracion_v7.sql)"]
        M1["mCC87 (I3): 36 vivos / 47 JSON"]
        M2["mCP17 (I1): 16 vivos / 18 JSON"]
        M3["mCC103 (I4): 4 vivos / 4 JSON"]
        M4["mCP88 (I7): EXCLUIDA (en_alcance = FALSE)"]
    end

    OE1 --> B1 & B2 & B3 & B4 & B5 & B6
    B1 --> RFA & RNF
    B2 --> RFC & RC
    B3 --> RFB & RFD
    B4 --> RFE & RC
    B5 --> RFE & RFF & RC
    B6 --> RFC & RFF & RC
    OE2 --> RFA & RFB & RFC & RFD & RFE & RFF & RNF & RC
    RFA --> H1
    RFB --> H2
    RFC --> H3
    RFD --> H4
    RFE --> H5
    RFF --> H6
    RNF --> H1 & H4 & H5 & H6
    RC --> H3 & H4 & H5 & H6
    OE3 --> C1 & C2 & C3 & C4 & C5 & C6
    H1 --> C1 & C2
    H2 --> C2 & C3
    H3 --> C3
    H4 --> C2 & C4 & C5 & C6
    H5 --> C4 & C5
    H6 --> C4 & C5 & C6
    C1 & C2 --> V1 & V2
    C3 --> V3 & V4
    C4 & C5 & C6 --> V5 & V6
    OE4 --> V1 & V6
    V4 & V6 --> M1 & M2 & M3
    M4 -. "No evaluable en notebooks" .- C6
```

### Leyenda de Referencia Rápida de Historias de Usuario (`HU-01`–`HU-18`)

| Épica | Historias de Usuario (`HU-01`..`HU-18`) |
|---|---|
| `EP-01` Acceso y Entorno | `HU-01` Ingreso SSO LTI 1.1 con rol automático · `HU-02` Contenedor aislado por rol y volumen persistente · `HU-03` Recreación segura del contenedor ante cambio de rol o reinicio |
| `EP-02` Ciclo de Vida de Cuadernillos | `HU-04` Compilación y verificación automática de cuadernillos · `HU-05` Publicación, ventana de fechas y distribución HTTP · `HU-06` Versionado no destructivo (`_v2`) y resguardo ante retiradas breves |
| `EP-03` Experiencia ABP y Motores | `HU-07` Escritura y traza de pseudocódigo con `pseudo_uis` sin tracebacks · `HU-08` Gamificación formativa (`XP`, quices, pistas) sin impacto en nota · `HU-09` Validación `revisar()` SHA-256 y restricciones AST `sin_usar()` |
| `EP-04` Entregas y Calificación | `HU-10` Entrega/reentrega desde cuadernillo y *Collect* con aviso de tardías · `HU-11` *Autograde* y subida automática de notas a PostgreSQL y paneles · `HU-12` Captura de Basic Outcomes (`sourcedid`/`outcome_url`) con envío reservado |
| `EP-05` Telemetría y Tutor IA | `HU-13` Captura de telemetría por celda (`passed`/`failed`/`sin_validar`) · `HU-14` Consultas socráticas al Tutor IA sin fuga de pruebas ocultas (cuota 5) · `HU-15` Disponibilidad del Tutor IA mediante pool y failover entre modelos |
| `EP-06` Analítica y Estudio | `HU-16` Micro-valoración de percepción y frenos (`/panel/valorar`) · `HU-17` Tableros `/panel` (estudiante) y `/panel-docente` (`N1/N2/N3` y ficha) · `HU-18` Congelación de cortes `pre`/`post` en `corte_competencia` |

---

## 2. Tabla 1 — Matriz Maestra de Trazabilidad Bidireccional Completa (`31 requerimientos`)

Convenciones de estado:
- **Implementado y verificado:** respaldo directo en código y evidencia documentada en suites `A3.5` o ensayo real en `lms.uis.edu.co`.
- **Implementado / Parcialmente activado:** implementado en código y verificado hasta el límite de la política de aula compartida o con hallazgo menor no bloqueante abierto (se detalla explícitamente).

| ID Req. | OE / Fase | Brecha F1 | Historia(s) HU | Microcompetencia(s) en alcance | Implementación real en AVA (`Archivo:Línea` / Símbolo Graphify) | Evidencia de Verificación (Suite / Caso A3.5) | Estado |
|---|---|---|---|---|---|---|---|
| **RF-01** | `OE2`/`F2`, `OE3`/`F3` | `B1` | `HU-01` | Transversal | `hub_config/jupyterhub_config.py:12,83-182` (`LTI11Authenticator`, `LTIRoleAuthenticator`); `:244-254` (`POST /internal/lti/ingreso`); `backend/internal/handler/ingresoHandler.go:27` (`RegistrarHandler()`) | `ENSAYO_REAL_2026-08-23.md` §2.1 #1.1 y §2.2 (2 cuentas reales en `lms.uis.edu.co`, curso `28053`); `nbexchange/pruebas/lti_falso.py` | Implementado y verificado *(ver nota `H10` en §4)* |
| **RF-02** | `OE2`/`F2`, `OE3`/`F3` | `B1` | `HU-02`, `HU-03` | Transversal | `hub_config/jupyterhub_config.py:19-38,71,380-382` (`SpawnerAva`, `mem_limit`); `notebook/entrypoint.sh:5-97` (`ALUMNO_ROL`); `notebook/jupyter_server_config.py:5,37,42` (`terminals_enabled = False`, `root_dir`) | `ENSAYO_REAL_2026-08-23.md` §2.2 #2.4, §2.7 (`H6`) y §2.9 #9.3; `nbexchange/pruebas/README.md` (`docker inspect Mounts`) | Implementado y verificado |
| **RF-03** | `OE2`/`F2`, `OE3`/`F3` | `B2`, `B3` | `HU-04` | `mCC87`, `mCP17`, `mCC103` | `notebook/cuadernillos/build.py:44-171` (`_estimar_minutos`, `_total_del_banner`, `_minutos_declarados`); `notebook/cuadernillos/verificar.py:102` (`verificar()`); `notebook/cuadernillos/constructor.py:306` (`Cuadernillo`) | `build.py` (`12/12` semanas en `HEAD b5821e2`); `validacion_fase7.md` §2 (`build.py` 6/6, `verificar.py` `37/37` en Fase 7) | Implementado y verificado |
| **RF-04** | `OE2`/`F2`, `OE3`/`F3` | `B3` | `HU-05`, `HU-06` | Transversal | `notebook/publicar_cuadernillo.py:45,66` (`_fecha`, `main`); `notebook/entregar_cuadernillo.py:103,114,233-304,433` (`_disponible`, `activo_de`, `_numero_version`, `versiones_en_disco`, `_limpiar_retirados`); `notebook/nbexchange_cliente/ava.py:315,332` (`liberar`, `retirar`); `notebook/panel_bridge.py:84,124-170` (`_numero_version`, `agrupar_por_tarea`) | `nbexchange/pruebas/prueba_integracion.sh` (pasos 1–3 y 6); `prueba_retirados.py` (`458` L, 6 escenarios / 38 `caso()`); `prueba_indice_versiones.py` (`224` L, 38 `caso()`) | Implementado y verificado *(ver nota `H11` en §4)* |
| **RF-05** | `OE2`/`F2`, `OE3`/`F3` | `B2` | `HU-07` | `mCC87`, `mCP17` | `notebook/cuadernillos/motor/pseudo_uis.py:247,351-965,2926,4013` (`Error`, códigos `PS01`–`PS14` y `PS00`, `ejecutar_pseudo()`, `usar_entradas()`) | `notebook/cuadernillos/motor/test_pseudo_uis.py` (`2.724` L, `206` métodos `def test_`, incluye `LoQueEscribieronLosAlumnos` y `EstructurasDeOtroDialecto`) | Implementado y verificado |
| **RF-06** | `OE2`/`F2`, `OE3`/`F3` | `B2`, `B6` | `HU-08`, `HU-09` | `mCC87`, `mCP17`, `mCC103` | `notebook/cuadernillos/motor/ava_motor.py:136-371,452-525` (`Motor`, `_sumar`, `quiz`, `ordenar`, `comprobar`, `pista`, `huella()`, `revisar()`, `sin_usar()`) | `prueba_huella.py` (`97` L, paridad `constructor.huella` ↔ `ava_motor.huella`); `prueba_restricciones.py` (`18 casos`, `224` L); `verificar.py` | Implementado y verificado |
| **RF-07** | `OE2`/`F2`, `OE3`/`F3` | `B3` | `HU-10` | Transversal | `notebook/custom.js:615-668`; `notebook/panel_bridge.py:767-819` (`EntregarHandler`, `CorreccionHandler`); `notebook/nbexchange_cliente/ava.py:340` (`entregar`); `notebook/nbexchange_cliente/collect.py:37-104,176` (`_get_duedate`, aviso de `tardias` / `before_duedate`) | `ENSAYO_REAL_2026-08-23.md` §2.8 (`H7`), §2.10 (`H9` tardías verificadas); `nbexchange/pruebas/prueba_integracion.sh` (paso 4) | Implementado y verificado |
| **RF-08** | `OE2`/`F2`, `OE3`/`F3` | `B3` | `HU-11`, `HU-12` | Transversal | `notebook/admin_bridge.py:78-162` (`NotasHandler`, `_subir_notas_en_segundo_plano`, `_enganchar_autograde`); `notebook/registrar_notas.py:34-141` (`_notas`, `registrar`); `backend/internal/handler/notasHandler.go:43` (`RegistrarHandler()`); `backend/internal/repository/notasRepository.go:24` (`enviado_a_moodle_en`); `backend/internal/models/cuadernilloNota.go:24`; `backend/internal/repository/estudiantesRepository.go:112-142,219` (`lis_result_sourcedid`, `lis_outcome_service_url`); `hub_config/jupyterhub_config.py:253-254,293-309` | `ENSAYO_REAL_2026-08-23.md` §2.1 #1.1 (`sourcedid=t`), §2.3 (`H4` corregido), §2.4 (subida tras *Autograde*); `nbexchange/pruebas/README.md` (`cuadernillo_notas`) | Implementado / Envío final a Moodle **reservado** (`RC-07`) |
| **RF-09** | `OE2`/`F2`, `OE3`/`F3` | `B5` | `HU-13` | `mCC87`, `mCP17`, `mCC103` | `notebook/custom.js:14-112,196-219,396-429` (`cookie_xsrf`, `sendBeacon`, `sin_validar`, `localStorage`); `notebook/metrics_bridge.py:70,177` (ruta `/nbgrader-metrics/evento`); `backend/internal/handler/exerciseHandler.go:42` (`CreateAttemptHandler()`); `database/schema_v2.sql:18-60` (`exercise_attempts`, `attempt_errors`) | `INFORME_TELEMETRIA.md` §0 (`79/79`: 41 backend + 20 puente + 18 custom.js); `prueba_backend.py` (`71/71` en Fase 7); `prueba_customjs.js` (`15/15` en Fase 7 / `18/18` post-fix) | Implementado y verificado |
| **RF-10** | `OE2`/`F2`, `OE3`/`F3` | `B4` | `HU-14` | Transversal | `notebook/tutor_ia.js:69-167,249-317` (filtro sin `assert`/pruebas ocultas, UI); `notebook/tutor_bridge.py:58,82,143-190,247-385` (`MAX_PREGUNTAS=5`, `/home/jovyan/work/.ava_tutor`, `TutorEstadoHandler`, `TutorPreguntaHandler`); `backend/internal/handler/tutorHub.go:13` (`ChatHandler()`) | `ENSAYO_REAL_2026-08-23.md` §2.7 (`H2`, `H3`, `H8` corregidos) y §2.9 #9.1–#9.3 (HTTP `429` en 6.ª pregunta + persistencia tras reinicio); `prueba_tutor_contexto.js` (`5` `assert`) | Implementado y verificado |
| **RF-11** | `OE2`/`F2`, `OE3`/`F3` | `B6` | `HU-16` | Transversal | `notebook/panel_bridge.py:223-241,442-450,612-728,845-989,1017` (`ValorarHandler`, `_html_valorar`, `/panel/valorar/([^/]+)`, `_enviar_valoracion`); `backend/internal/handler/cuadernilloRatingHandler.go:22` (`CreateCuadernilloHandler()`); `database/migracion_v4.sql:18-59` (`tiempo`, `freno`, `entregado`, `cuadernillo_rating_frenos`) | `INFORME_TELEMETRIA.md` §0 (fix identidad del token + validación `1..5` + tarjeta de valoración); `prueba_backend.py` (casos de rating y aislamiento) | Implementado y verificado |
| **RF-12** | `OE2`/`F2`, `OE3`/`F3` | `B5`, `B6` | `HU-17` | `mCC87`, `mCP17`, `mCC103` | `notebook/panel_bridge.py:170,394,499,745` (`_cuadernillos_en_disco`, `_tarjeta`, `_html`, `PanelHandler`); `backend/internal/handler/progresoHandler.go:26` (`MiProgresoHandler()`); `backend/internal/repository/progresoRepository.go:107-124` (JOIN `ejercicio_competencias`) | `INFORME_TELEMETRIA.md` §1 (casos `8a`–`8g`, sesión real); `ENSAYO_REAL_2026-08-23.md` §2.2 #2.9 y §2.7 (`H5`, `H7`); `prueba_indice_versiones.py` | Implementado y verificado |
| **RF-13** | `OE2`/`F2`, `OE3`/`F3` | `B5` | `HU-17` | `mCC87`, `mCP17`, `mCC103` | `notebook/panel_docente_bridge.py:465-486,1247-1274,1734,2276-2357,2462-2550,2602-2604` (`PanelDocenteHandler`, `FichaHandler`, `EstudianteDetalleHandler`, `_seccion_competencias`, `_html_ficha`); `backend/internal/handler/panelDocenteHandler.go:43,145,221` (`PanelHandler`, `FichaHandler`, `nivelDe`); `backend/internal/service/nivelCompetencia.go:58` (`NivelCompetencia()`) | `prueba_fase7.py` (`13/13`, casos 5–9); `nivelCompetencia_test.go` (`13` casos reportados en Fase 7; `14` + `1` en archivo actual); `ENSAYO_REAL_2026-08-23.md` §2.3 (`H4`) | Implementado y verificado |
| **RF-14** | `OE2`/`F2`, `OE3`/`F3`, `OE4`/`F4` | `B5` | `HU-18` | `mCC87`, `mCP17`, `mCC103` | `notebook/panel_docente_bridge.py:2229,2551,2605` (`CorteHandler`, `POST /panel-docente/corte`); `backend/internal/handler/panelDocenteHandler.go:267` (`CorteHandler()`); `backend/internal/server/router/route.go:125` (`POST /internal/curso/:curso/corte`); `database/migracion_v5.sql:177-199` (`corte_competencia`, `umbrales JSONB`) | `prueba_fase7.py` caso 10 (*«El corte congela el nivel junto con los umbrales que lo produjeron»*, `13/13` OK) | Implementado y verificado |
| **RNF-01** | `OE2`/`F2` | `B1` | `HU-01`, `HU-17` | Transversal | `hub_config/jupyterhub_config.py:181-182` (`username_key`), redirección por rol a `/formgrader` o `/panel`; `Caddyfile:15-16` (embebido en iframe Moodle); `notebook/custom.js:611` (`← Mis cuadernillos`) | `ENSAYO_REAL_2026-08-23.md` §2.1 #1.1–#1.2, §2.2 #2.1–#2.9 y §2.7 (`H1` pestañas *Formgrader* y *Courses*) | Implementado y verificado |
| **RNF-02** | `OE2`/`F2`, `OE3`/`F3` | `B1` | `HU-02` | Transversal | `hub_config/jupyterhub_config.py:375-382` (`spawner.mem_limit`: `1536M` instructor / `768M` estudiante); `:556-576` (`idle-culler`: `CULL_TIMEOUT=3600`, `CULL_EVERY=300`) | Verificado en configuración desplegada e inventario `ENSAYO_REAL_2026-08-23.md` §0 *(prueba activa del corte de 1 h listada en §4.1 como seguimiento)* | Implementado y verificado en config |
| **RNF-03** | `OE2`/`F2`, `OE3`/`F3` | `B4` | `HU-15` | Transversal | `backend/pkg/tutor/clientInit.go:28-47` (múltiples clientes); `backend/internal/handler/tutorHub.go:27-64` (`GeminiClientsPool`, `ErrCongestionado` → `503`); `backend/pkg/tutor/connectionGeminiApi.go:29-118` (`modeloTutor`, `modeloAlterno`, espera `500 * time.Millisecond`, failover ante `503`/`429`) | Inspección de contrato y código + `ENSAYO_REAL_2026-08-23.md` §2.9 (`tutor_bridge.py` timeout y mensajes de error claros) | Implementado y verificado en código/ensayo |
| **RNF-04** | `OE2`/`F2`, `OE3`/`F3` | `B5` | `HU-13`, `HU-17` | Transversal | `notebook/custom.js:97-112,196-219` (reposición de buffer si falla `resp.ok`, `localStorage['nbgrader-metrics:...']`); `notebook/tutor_ia.js:159-167` (`localStorage`, últimos 40 msgs); `notebook/panel_bridge.py:499` (banda de degradación); `notebook/panel_docente_bridge.py:232,1734` (aviso sin caída HTTP `500`) | `INFORME_TELEMETRIA.md` §0 Bug 3 (`prueba_customjs.js`: `18/18` incluyendo reposición del buffer); `ENSAYO_REAL_2026-08-23.md` §8–§9 | Implementado y verificado |
| **RNF-05** | `OE2`/`F2`, `OE3`/`F3` | `B3`, `B5` | `HU-02`, `HU-11` | Transversal | `docker-compose.yml:1-12,45,62,92,111,120,148-156,173` (redes `moodle_jupyter_net` y `backend_db_net` con `internal: true`; `api_go` y `nbexchange` sin `ports:`; `postgres-database` solo en `127.0.0.1:5436:5432`) | Inspección estática `docker-compose.yml` + `INFORME_TELEMETRIA.md` §4 (aislamiento verificado entre contenedores de alumno) | Implementado y verificado |
| **RNF-06** | `OE2`/`F2`, `OE3`/`F3` | `B1`, `B3` | `HU-02`, `HU-03` | Transversal | `notebook/Dockerfile:145-149` (sin `/opt/plantillas` en imagen alumno); `notebook/Dockerfile.docente:15-23` (`COPY notebook_semana/ /opt/plantillas/` y `competencias.json`); `hub_config/jupyterhub_config.py:19-38,130-161` (`SpawnerAva`, recreación si cambia `usuario.admin`) | `ENSAYO_REAL_2026-08-23.md` §2.2 #2.4 (alumno sin acceso a `nbgrader`/`/formgrader`/`/ava-admin`) y §2.7 (`H6` corregido con `dbcf336`); `nbexchange/pruebas/prueba_integracion.sh` paso 5 | Implementado y verificado |
| **RNF-07** | `OE2`/`F2`, `OE3`/`F3` | `B5` | `HU-01`, `HU-13`, `HU-17` | Transversal | `backend/internal/auth/metricstoken.go:14,32,55,64-93` (`Mint`, `MintConRol`, `Verify` HMAC-SHA256, `24h`, `RolDocente`); `backend/internal/middleware/metricsauth.go:29,65` (`RequireMetricsToken`, `IdentidadVerificada`); `backend/internal/middleware/tokenmaestro.go:34,62,105` (`RequireTokenMaestro`, `RequireMaestroODocente`, `CursoAutorizado`); `backend/internal/server/router/route.go:108-144` | `backend/internal/auth/metricstoken_test.go` (`7` tests: firma, expiración, rol docente); `INFORME_TELEMETRIA.md` §0 (docente `200`/`403`/`401`); `prueba_backend.py` (casos de aislamiento) | Implementado y verificado |
| **RNF-08** | `OE2`/`F2`, `OE3`/`F3` | `B1`, `B5` | `HU-01`, `HU-13` | Transversal | `Caddyfile:1-18` (TLS automático, `-X-Frame-Options`, `Content-Security-Policy "frame-ancestors 'self' {$AVA_MOODLE:https://lms.uis.edu.co}"`); `hub_config/jupyterhub_config.py:518` (`SameSite=None`, `Secure=True`); `notebook/jupyter_server_config.py:54-57`; `notebook/custom.js:14-15,102,404,714` (`X-XSRFToken` y `?_xsrf=`) | `ENSAYO_REAL_2026-08-23.md` §2.1 #1.1 (carga embebida en iframe Moodle); `INFORME_TELEMETRIA.md` §1 (`prueba_puente.sh`: `20/20`, rechazo `403` sin XSRF) | Implementado y verificado |
| **RNF-09** | `OE2`/`F2`, `OE3`/`F3` | `B4`, `B5` | `HU-13`, `HU-14`, `HU-16` | Transversal | `docker-compose.yml:153-173` (PostgreSQL 16 local en red interna); `notebook/tutor_bridge.py:307-312` (envía solo `nombre_estudiante`, `mensaje`, `historial` y `contexto`; **sin** `email`, `student_id`, `course_id` ni `sourcedid` a Gemini); `notebook/cuadernillos/semana_01/generador.py:102` (aviso de consentimiento y uso anónimo) | `prueba_tutor_contexto.js` (`5` `assert`, sin pruebas ocultas); `INFORME_TELEMETRIA.md` §4 (aislamiento de lectura/escritura por alumno); auditoría de payload en `tutor_bridge.py` | Implementado y verificado |
| **RNF-10** | `OE2`/`F2`, `OE3`/`F3` | `B1` | `HU-02`, `HU-05` | Transversal | `servidor/instalar.sh:49-80` (`MODO=publico` con `AVA_DOMINIO` vs. `MODO=tunel` con `servidor/docker-compose.tunel.yml`); `:134-138` (verificación NTP `timedatectl`); `:434-436` (bucle idempotente `migracion_v3..v7.sql`) | Verificación en despliegue dual (`lms.uis.edu.co` / VM y producción curso `36074`, `migracion_v7.sql:27-29`); `INFORME_TELEMETRIA.md` §1 (UTC vs. `America/Bogota`, casos `6.0`/`6.1`) | Implementado y verificado |
| **RC-01** | `OE2`/`F2`, `OE3`/`F3` | `B2` | `HU-04`, `HU-08` | `mCC87`, `mCP17`, `mCC103` | `notebook/cuadernillos/estimar_tiempo.py:7-53` (ritmo 200 palabras/min, 0,5 min/celda, dificultad 1★–4★ = 4/7/11/15 min; objetivo ABP ~30–35 min); `notebook/cuadernillos/build.py:44-171` (control contra tiempos declarados) | `docs/cuadernillos_semanas_7_a_16.md` (pautas 22-sep-2026); `build.py` (`12/12` cuadernillos validados en `HEAD b5821e2`) | Implementado y verificado |
| **RC-02** | `OE2`/`F2`, `OE3`/`F3` | `B4` | `HU-14` | Transversal | `backend/pkg/tutor/prompt.go:9-102` (`BuildTutorPrompt`: prohibición explícita de entregar código de solución, pistas socráticas); `notebook/tutor_ia.js:69-133` (omite `assert` y `### INICIO PRUEBAS OCULTAS`) | `prueba_tutor_contexto.js` (`5` `assert`); `ENSAYO_REAL_2026-08-23.md` §2.7 (`H3`: sin bloque interno de estado expuesto) | Implementado y verificado |
| **RC-03** | `OE2`/`F2`, `OE3`/`F3` | `B2` | `HU-07` | `mCC87`, `mCP17` | `notebook/cuadernillos/motor/pseudo_uis.py:22,247-326,958-965` (red de seguridad `PS00`, cero tracebacks en cualquier fallo léxico, sintáctico o de ejecución) | `notebook/cuadernillos/motor/test_pseudo_uis.py` (`2.724` L, `206` métodos `def test_`, incluye casos reales de alumnos) | Implementado y verificado |
| **RC-04** | `OE2`/`F2`, `OE3`/`F3` | `B6` | `HU-08`, `HU-16` | Transversal | `notebook/cuadernillos/motor/ava_motor.py:136-180` (`XP` e insignia estrictamente locales en memoria del cuadernillo); `notebook/formgrader_ayuda.js:84-85`; `database/schema_v2.sql:65-86,142-157` (tablas separadas `cuadernillo_ratings` vs. `cuadernillo_notas`) | `ENSAYO_REAL_2026-08-23.md` §10 y §2.3 (`cuadernillo_notas` toma solo nota oficial de `nbgrader`) | Implementado y verificado |
| **RC-05** | `OE2`/`F2`, `OE3`/`F3`, `OE4`/`F4` | `B5` | `HU-04`, `HU-17` | `mCC87`, `mCP17`, `mCC103` *(excluye `mCP88`)* | `database/migracion_v5.sql:32-70` (`en_alcance`, función `competencias_por_ejercicio()`, trigger `tope_competencias_por_ejercicio` ≤2); `database/migracion_v6.sql:55-60` (alineación `mCP17`); `database/migracion_v7.sql:31` (`I7`/`mCP88` → `en_alcance = FALSE`); `notebook/cuadernillos/competencias.json:1-193` | `prueba_fase7.py` (caso 8: fuera de alcance sin nivel); validación de `competencias.json` (máx. 2 competencias por ejercicio en 49/49 entradas); `HEAD b5821e2` | Implementado y verificado |
| **RC-06** | `OE2`/`F2`, `OE3`/`F3`, `OE4`/`F4` | `B5` | `HU-17`, `HU-18` | `mCC87`, `mCP17`, `mCC103` | `backend/internal/service/nivelCompetencia.go:21-104` (`MinimoEvidencia=3`, `CoberturaN3=0.80`, `CoberturaN2=0.40`, `CostoN3=2.0`, `AbandonosN3=3`); `database/migracion_v5.sql:108-158` (vista `senales_competencia`, filtro `NotImplementedError` y `JOIN ejercicio_competencias`); `backend/internal/repository/panelDocenteRepository.go:44-60,207` | `nivelCompetencia_test.go` (`13` casos en Fase 7; `14` + `1` en `HEAD b5821e2`, incluye caso real de 68 fallos); `prueba_fase7.py` (`13/13`, casos 5–7) | Implementado y verificado |
| **RC-07** | `OE2`/`F2`, `OE4`/`F4` | `B3` | `HU-12` | Transversal | `hub_config/jupyterhub_config.py:253-254,293-309`; `backend/internal/repository/estudiantesRepository.go:112-142,219`; `database/schema_v2.sql:155` (`enviado_a_moodle_en` reservada sin escritura automática a Moodle); `backend/internal/repository/notasRepository.go:24` (preserva timestamp si existe) | `ENSAYO_REAL_2026-08-23.md` §2.1 #1.1 (`sourcedid=t` persistido); `docs/flujos_obsoletos.md:21,126` (gancho intencional, 0 escrituras hacia gradebook compartido) | Implementado / Envío `replaceResult` **no activado** (aula compartida) |

> **Verificación de completitud de Tabla 1:** `31/31` requerimientos trazados (`14` `RF` + `10` `RNF` + `7` `RC`), `0` requerimientos huérfanos, `18/18` historias de usuario enlazadas (`HU-01`..`HU-18`), `6/6` brechas F1 cubiertas (`B1`..`B6`) y `4/4` objetivos específicos cubiertos (`OE1`..`OE4`).

---

## 3. Tabla 2 — Matriz de Trazabilidad Didáctica por Microcompetencia en Alcance (`3` evaluables + exclusión de `mCP88`)

El catálogo institucional en `database/schema_v2.sql:108-115` conserva los siete indicadores del microcurrículo del curso `41333`. De ellos, **tres (`mCC87`, `mCP17`, `mCC103`)** permanecen en alcance (`en_alcance = TRUE`) para medición mediante trazas de actividad en notebooks interactivos, **una (`mCP88`)** fue excluida deliberadamente en la migración `v7`, y **tres (`mCC85`, `mCA14`, `mCA65`)** se encontraban fuera de alcance desde la migración `v5` por evaluarse mediante autorreporte, coevaluación o análisis conceptual no ejecutable.

| Código PEP | Indicador BD | Estado en BD (`en_alcance`) | Requerimientos `RF`/`RC` habilitantes | Semanas cubiertas (`competencias.json` / `.ipynb` vivos) | Ejercicios **vivos** | Ejercicios en **JSON** (`competencias.json`) | Medición en `service.NivelCompetencia()` (`nivelCompetencia.go`) |
|---|---|---|---|---|---:|---:|---|
| **`mCC87`** | **`I3`** | **`TRUE`** *(En alcance)* | `RF-03`, `RF-05`, `RF-06`, `RF-09`, `RF-12`, `RF-13`, `RF-14`, `RC-01`, `RC-03`, `RC-05`, `RC-06` | `semana_01` a `semana_12` *(12/12 semanas: 3, 5, 3, 3, 2, 3, 3, 3, 3, 2, 3, 3 vivos; 11 ejercicios retirados conservados en JSON en `semana_03`–`semana_06` para preservar el histórico por `JOIN`)* | **36** | **47** | `JOIN` por `(cuadernillo_id, exercise_id)` en vista `senales_competencia`: `MinimoEvidencia=3`; **N3** si `cobertura ≥ 0,80`, `costo = fallos/resueltos < 2,0` y `abandonos < 3`; **N2** si `cobertura ≥ 0,40` (motivo distingue costo vs. abandono); **N1** si `< 0,40`; `nil` si `vistos < 3`. Filtra solo intentos plantilla (`NotImplementedError` puro sin aprobar). |
| **`mCP17`** | **`I1`** | **`TRUE`** *(En alcance; texto alineado por `migracion_v6.sql`)* | `RF-03`, `RF-05`, `RF-06`, `RF-09`, `RF-12`, `RF-13`, `RF-14`, `RC-01`, `RC-03`, `RC-05`, `RC-06` | `semana_01`–`semana_07`, `semana_09`, `semana_10` *(9 semanas: 2, 4, 1, 2, 1, 1, 2, 0, 1, 2, 0, 0 vivos; 2 retirados en `semana_03`: `ejercicio_4` y `ejercicio_6`)* | **16** | **18** | Mismo pipeline `senales_competencia` → `NivelCompetencia()`. Descripción corregida por `migracion_v6.sql:55-58` a *«Aplica conocimientos matemáticos para la solución de problemas usando programación»* (eliminando la referencia a álgebra lineal/cálculo de niveles superiores). |
| **`mCC103`** | **`I4`** | **`TRUE`** *(En alcance)* | `RF-03`, `RF-06`, `RF-09`, `RF-12`, `RF-13`, `RF-14`, `RC-01`, `RC-05`, `RC-06` | `semana_11` (`ejercicio_2` y `ejercicio_3`) y `semana_12` (`ejercicio_2` y `ejercicio_3`) *(POO y modelado UML orientados a problemas organizacionales)* | **4** | **4** | Mismo pipeline `senales_competencia` → `NivelCompetencia()`. Con **4** ejercicios vivos supera `MinimoEvidencia=3`, cerrando la brecha señalada inicialmente en `docs/validacion_fase7.md` §5 (cuando `semana_01`–`semana_06` tenían `0` evidencias de `I4`). |
| **`mCP88`** | **`I7`** | **`FALSE`** *(**Excluida en `migracion_v7.sql`**)* | `RC-05` *(decisión de delimitación de alcance)* | Ninguna semana instrumentada | **0** | **0** | **No recibe nivel.** *«Investiga y selecciona fuentes confiables y relevantes»* **no es evaluable mediante notebooks interactivos de programación**: los quices de `ava_motor` dan XP pero no emiten telemetría (`custom.js` solo captura celdas `test_*`) y una pregunta aislada no alcanza `MinimoEvidencia=3`. Cambio deliberado de 4 a **3 microcompetencias** el 22-sep-2026 (`migracion_v7.sql:1-31`), aplicado en producción el 23-sep-2026 para mostrar *«no se mide con trazas de actividad»* en lugar de *«0 de 3»*. |

### Nota sobre los otros 3 indicadores del catálogo institucional (`en_alcance = FALSE` desde `migracion_v5.sql`)

| Código PEP | Indicador BD | Estado | Razón de exclusión de medición por trazas |
|---|---|---|---|
| `mCC85` | `I2` | `FALSE` (`migracion_v5.sql:40`) | Complejidad computacional e impacto económico/ambiental; ratificada fuera del instrumento en `migracion_v7.sql:23-25` por no medirse en cuadernillos introductorios. |
| `mCA14` | `I5` | `FALSE` (`migracion_v5.sql:40`) | Comunicación efectiva a distintas audiencias; requiere evaluación humana/rúbrica. |
| `mCA65` | `I6` | `FALSE` (`migracion_v5.sql:40`) | Trabajo en equipo y roles; evaluable por coevaluación, no por telemetría individual. |

> **Consistencia aritmética verificada sobre el repositorio (`HEAD b5821e2`):**
> - **Ejercicios vivos en los 12 `.ipynb` compilados:** `44` totales (`38` etiquetados en `competencias.json` + `6` sin etiqueta en `semana_01` [`ej_1,2,4,6`] y `semana_02` [`ej_2,6`]).
> - **Entradas en `competencias.json`:** `49` (`38` vivas + `11` retiradas en `semana_03`–`semana_06` preservadas para `JOIN` histórico).
> - **Regla de cardinalidad (`RC-05`):** todas las `49` entradas cumplen `1 ≤ #competencias ≤ 2` (garantizado por el trigger diferido `tope_competencias_por_ejercicio` en `database/migracion_v5.sql:66-70`).

---

## 4. Tabla 3 — Tabla Puente Formal de Pruebas de Integración y Aceptación (`Entregable A3.5`)

Cada suite está verificada en el repositorio, con diferenciación explícita entre el conteo histórico reportado en las actas (`ENSAYO_REAL_2026-08-23.md`, `INFORME_TELEMETRIA.md`, `docs/validacion_fase7.md`, `nbexchange/pruebas/README.md`) y el tamaño/estructura actual de cada archivo en `HEAD b5821e2`.

| # | Suite / Evidencia A3.5 | Capa / Tipo | Resultado documentado / Métrica en repo (`HEAD b5821e2`) | Requerimientos `RF`/`RNF`/`RC` verificados |
|---:|---|---|---|---|
| **1** | [`ENSAYO_REAL_2026-08-23.md`](../../ENSAYO_REAL_2026-08-23.md) | Aceptación E2E real en `lms.uis.edu.co` (curso `28053`, 2 cuentas reales: docente + estudiante) | Inventario completo (§0–§14) + registro real (commit `c6f08e5` + fixes `5fd252e`, `dbcf336`, `4f8659d`, `3e02af8`, `8b06906`): **9/11 hallazgos (`H1`–`H9`) corregidos y verificados**; **2 abiertos no bloqueantes (`H10`, `H11`)** | `RF-01`, `RF-02`, `RF-04`, `RF-07`, `RF-08`, `RF-10`, `RF-12`, `RF-13`, `RNF-01`, `RNF-02`, `RNF-06`, `RNF-08`, `RC-02`, `RC-04`, `RC-07` |
| **2** | [`INFORME_TELEMETRIA.md`](../../INFORME_TELEMETRIA.md) (`correr_todo.sh`) | Integración E2E de 3 tramos (navegador → puente → Go/PostgreSQL) | **`79/79` OK** post-correcciones (`41` backend + `20` puente + `18` `custom.js`), desde baseline `65/68` (8 de 9 bugs resueltos; bug 9 mantenido por política) | `RF-09`, `RF-11`, `RF-12`, `RNF-04`, `RNF-05`, `RNF-07`, `RNF-08`, `RNF-09`, `RNF-10` |
| **3** | `backend/tests/telemetria/prueba_backend.py` | Integración API Go ↔ PostgreSQL 16 (aislamiento, zonas horarias, ratings, concurrencia) | **`71/71` OK** en `docs/validacion_fase7.md` §2 (`892` líneas, `72` invocaciones `registrar()` en `HEAD b5821e2`) | `RF-09`, `RF-11`, `RF-12`, `RNF-05`, `RNF-07`, `RNF-10` |
| **4** | `backend/tests/telemetria/prueba_customjs.js` | Unitaria JS (Node VM sobre `notebook/custom.js` real) | **`15/15` OK** en `docs/validacion_fase7.md` §2 (`18/18` en `INFORME_TELEMETRIA.md`; `664` líneas, `31` `caso` + `3` `casoAsync` en `HEAD b5821e2`) | `RF-09`, `RF-11`, `RNF-04`, `RNF-08` |
| **5** | `backend/tests/telemetria/prueba_fase7.py` | Aceptación E2E del modelo de microcompetencias con datos reales | **`13/13` OK** en `docs/validacion_fase7.md` §1–§2 (`311` líneas, `14` llamadas `check`/`ok`) — incluye `JOIN`, filtro `NotImplementedError`, fuera de alcance y `corte_competencia` | `RF-09`, `RF-13`, `RF-14`, `RC-05`, `RC-06` |
| **6** | `notebook/cuadernillos/verificar.py` + `build.py` | Validación contractual y ejecución dual (solución pasa / plantilla falla) | `verificar.py`: **`37/37` OK** en Fase 7 (`225` L); `build.py`: **`12/12` semanas válidas** en `HEAD b5821e2` (`314` L; `6/6` en Fase 7) | `RF-03`, `RC-01`, `RC-05` |
| **7** | `backend/internal/service/nivelCompetencia_test.go` | Unitaria Go (fronteras de `MinimoEvidencia`, `CoberturaN2/N3`, `CostoN3`, `AbandonosN3`) | **`13 casos`** reportados en `docs/validacion_fase7.md` §2 (`123` L, **`14` subtests** en `TestNivelCompetencia` + **`1` `TestMotivoDistingueCostoDeAbandono`** en `HEAD b5821e2`, incluyendo el caso real de 68 fallos) | `RF-13`, `RC-06` |
| **8** | `backend/internal/auth/metricstoken_test.go` | Unitaria Go (tokens HMAC-SHA256, manipulación, expiración, rol docente) | **`7` funciones `Test*`** (`83` L): `TestMintYVerify`, `TestFirmaDetectaManipulacion`, `TestOtroSecretoNoValida`, `TestTokenExpirado`, `TestFormatosInvalidos`, `TestSinSecreto`, `TestRolDocente` | `RNF-07` |
| **9** | `notebook/cuadernillos/motor/test_pseudo_uis.py` | Unitaria Python exhaustiva del intérprete `pseudo_uis` | **`2.724` líneas**, **`206` métodos `def test_`** (incluye suites `EstructurasDeOtroDialecto`, `LoQueEscribieronLosAlumnos` y códigos `PS01`–`PS14`) | `RF-05`, `RC-03` |
| **10** | `backend/tests/telemetria/prueba_huella.py` | Unitaria de paridad (`constructor.huella` ↔ `ava_motor.huella` SHA-256) | **`97` líneas**, `7` verificaciones/muestras que impiden divergencia silenciosa entre compilación y ejecución | `RF-06` |
| **11** | `backend/tests/telemetria/prueba_restricciones.py` | Unitaria AST de `ava_motor.sin_usar()` | **`18/18` casos** (`224` L): ciclos, comprensiones, recursión, comentarios/cadenas, auxiliares y redefiniciones por línea | `RF-06` |
| **12** | `backend/tests/telemetria/prueba_retirados.py` | Integración unitaria de `_limpiar_retirados()` ante retiradas breves (`retirar→liberar`) | **`458` líneas**, `6` escenarios (`rebote_misma_version`, `rebote_con_correccion`, `retirada_de_verdad`, `no_pisa_lo_archivado`, `lista_vacia_o_servicio_caido`, `en_la_duda_no_tocar`; `38` aserciones `caso()`) | `RF-04` |
| **13** | `backend/tests/telemetria/prueba_indice_versiones.py` | Unitaria de deduplicación de versiones (`_v2`, `_v3`) en panel e índice `inicio.ipynb` | **`224` líneas**, **`38` aserciones `caso()`** sobre `panel_bridge._cuadernillos_en_disco` y `entregar_cuadernillo.main` | `RF-04`, `RF-12` |
| **14** | `backend/tests/telemetria/prueba_tutor_contexto.js` | Unitaria de seguridad/privacidad de contexto del Tutor IA | **`118` líneas**, **`5` `assert`**: garantiza que viajan enunciado y código del alumno, y **nunca** `assert` ni `### INICIO PRUEBAS OCULTAS` | `RF-10`, `RNF-09`, `RC-02` |
| **15** | [`nbexchange/pruebas/prueba_integracion.sh`](../../nbexchange/pruebas/prueba_integracion.sh) | Integración multi-contenedor sin Hub real (`hub_falso.py` + `nbexchange` + imágenes reales) | **`6` etapas E2E**: publicar → alumnos nuevos traen → republicar `--sin-activar` (`_v2`) → entregar y *Collect* (2 alumnos) → restricciones de rol alumno → retirar | `RF-04`, `RF-07`, `RNF-06` |

### Notas Transparentes de Cierre (`A3.5`)

> [!NOTE]
> **Hallazgos menores no bloqueantes abiertos en `ENSAYO_REAL_2026-08-23.md` Parte 3 (`H10` y `H11`):**
> - **`H10` — Privilegios `admin` del docente en JupyterHub:** `hub_config/jupyterhub_config.py:161` asigna `auth_model['admin'] = es_instructor`, otorgando acceso a `/hub/admin` (44 permisos de plataforma). No bloquea la operación pedagógica ni afecta al rol estudiante (el alumno no es admin), pero queda documentado como endurecimiento recomendado (evaluar sustitución por roles granulares del grupo `formgrade-<curso>`).
> - **`H11` — Observabilidad de publicaciones en `nbexchange`:** en el ensayo del 23-ago se detectó un episodio en que `semana_01` y `semana_02` aparecieron con `active=0` tras `retirar→liberar` (la republicación restauró el servicio de inmediato). Mitigación parcial ya implementada en el lado alumno mediante `entregar_cuadernillo._limpiar_retirados()` y verificada por `prueba_retirados.py`; queda pendiente confirmación de lectura posterior en `publicar-cuadernillo` y alerta visible en `/panel-docente` cuando no haya cuadernillo activo.

> [!IMPORTANT]
> **Estado de la devolución automática de notas (`replaceResult` — LTI 1.1 Basic Outcomes):**  
> El AVA implementa de extremo a extremo (i) la captura y persistencia de `lis_result_sourcedid` y `lis_outcome_service_url` en `estudiantes` (`hub_config/jupyterhub_config.py:253-254,293-309`; `backend/internal/repository/estudiantesRepository.go:112-142`), (ii) la subida automática tras *Autograde* desde `admin_bridge.py` + `registrar_notas.py` hacia `cuadernillo_notas` en PostgreSQL y ambos paneles (`/panel`, `/panel-docente`), y (iii) la columna reservada `cuadernillo_notas.enviado_a_moodle_en` (`database/schema_v2.sql:155`; preservada ante recalificaciones en `notasRepository.go:24`). El **envío final `replaceResult` hacia el gradebook oficial de Moodle-UIS no fue activado** de forma deliberada porque durante la intervención solo participó la mitad del curso (grupo experimental), mientras la otra mitad cursó la modalidad tradicional sobre el mismo libro de calificaciones compartido (`RC-07`). Cuando la asignatura adopte el AVA para el 100 % de los estudiantes matriculados, únicamente resta habilitar el despacho XML OAuth 1.0a firmado contra `lis_outcome_service_url` y estampar `enviado_a_moodle_en`.
