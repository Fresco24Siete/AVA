# Selección y Justificación Tecnológica del AVA — Actividad `A3.2` (Fase 3 / `OE3`)

**Plan Oficial:** `pg1435` — Tabla 2, Actividad `A3.2`: *"Selección y justificación tecnológica de entorno interactivo, motor de autocalificación, lenguaje del componente de servicio, motor de base de datos y asistente conversacional con IA"*.  
**Repositorio verificado:** `/home/bryan/AVA` (`HEAD b5821e2`), versiones leídas de `backend/go.mod`, `docker-compose.yml`, `notebook/Dockerfile`, `hub_config/Dockerfile.hub`, `nbexchange/Dockerfile` y `backend/pkg/tutor/connectionGeminiApi.go`.

> [!NOTE]
> El Plan dejó abierta deliberadamente la elección concreta de herramientas para la Fase 3. Este documento formaliza, con criterios derivados del SRS ([02_SRS_REQUERIMIENTOS_AVA.md](./02_SRS_REQUERIMIENTOS_AVA.md)), por qué se eligió cada componente. Los códigos `RF`, `RNF`, `RC` y `B1`–`B6` son los mismos de toda la suite.

---

## 1. Método de Evaluación

Cada eje se evalúa con una escala de 1 (insuficiente) a 5 (excelente) sobre criterios ponderados que salen directamente de los requerimientos:

| Criterio | Peso | Requerimientos de origen |
|---|---:|---|
| **C1** Ajuste pedagógico (programación *literate*, ABP, andamiaje) | 25 % | `RF-05`, `RF-06`, `RC-01`, `RC-02`, `RC-03` |
| **C2** Integración con Moodle-UIS sin trámite central DSI | 20 % | `RF-01`, `RF-08`, `RNF-01` |
| **C3** Seguridad, aislamiento y protección de datos (Ley 1581/2012) | 20 % | `RNF-05`, `RNF-06`, `RNF-07`, `RNF-09` |
| **C4** Capacidad y rendimiento con 25–30 estudiantes simultáneos | 15 % | `RNF-02`, `RNF-03`, `RNF-04` |
| **C5** Trazabilidad analítica por microcompetencia | 10 % | `RF-09`, `RF-13`, `RC-05`, `RC-06` |
| **C6** Costo operativo y portabilidad | 10 % | `RNF-10` |

Puntaje ponderado = Σ (peso × nota). La alternativa con mayor puntaje se adopta salvo que tenga una nota de 1 en un criterio de seguridad (C3), que se considera eliminatoria.

```mermaid
flowchart LR
    SRS["SRS: RF-01..14, RNF-01..10, RC-01..07"] --> CRIT["Criterios C1..C6 ponderados"]
    CRIT --> EJES["5 ejes A3.2 + decisiones complementarias"]
    EJES --> ALT["Alternativas evaluadas 1 a 5"]
    ALT --> DEC["Decisión adoptada y verificada en código"]
    DEC --> PRUEBAS["Suites A3.5 que la confirman"]
```

---

## 2. Eje 1 — Entorno Interactivo Multiusuario

**Necesidad (`B1`):** ejecutar Python en el navegador, sin instalación, con prosa + código + visualización en un mismo documento, aislando a cada estudiante.

| Alternativa | C1 | C2 | C3 | C4 | C5 | C6 | **Ponderado** |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **JupyterHub + DockerSpawner + nbclassic (adoptada)** | 5 | 5 | 5 | 4 | 5 | 4 | **4.75** |
| Google Colab | 4 | 1 | 2 | 5 | 1 | 5 | 2.95 |
| The Littlest JupyterHub (TLJH) | 5 | 4 | 2 | 3 | 4 | 4 | 3.70 |
| JupyterHub + JupyterLab 4 | 5 | 5 | 5 | 4 | 3 | 4 | 4.55 |

**Justificación:**
- **Colab** no tiene LTI ni identidad institucional, su asistente de IA genera código completo (contradice `RC-02`) y los datos salen a infraestructura de terceros (`RNF-09`).
- **TLJH** crea usuarios del sistema en un mismo host: un estudiante podría leer archivos de otro o las plantillas con solución. Nota 2 en seguridad.
- **JupyterLab 4** fue descartado frente a `nbclassic` (`notebook<7`) porque la telemetría (`custom.js`), el tutor (`tutor_ia.js`), la ayuda de `formgrader` y `nbgrader 0.8.5` dependen de la API de extensiones del notebook clásico (ver `notebook/nbexchange_cliente/ORIGEN.md`).
- **Adoptada:** JupyterHub 5.x con `dockerspawner` y `jupyterhub-ltiauthenticator` (`hub_config/Dockerfile.hub`), `SpawnerAva` (`hub_config/jupyterhub_config.py:19`) con contenedor desechable por persona, volumen `ava-trabajo-{username}`, límites `768M`/`1536M` e `idle-culler` a 3600 s. La separación de imágenes `Dockerfile` (alumno) y `Dockerfile.docente` garantiza que `/opt/plantillas` no exista en el contenedor del estudiante (`RNF-06`).

---

## 3. Eje 2 — Motor de Autocalificación e Intercambio

**Necesidad (`B2`, `B3`):** pruebas visibles formativas + pruebas ocultas sumativas, retroalimentación inmediata, puente pseudocódigo → Python, intercambio entre contenedores aislados.

| Alternativa | C1 | C2 | C3 | C4 | C5 | C6 | **Ponderado** |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **nbgrader 0.8.5 + nbexchange + `ava_motor` / `pseudo_uis` (adoptada)** | 5 | 4 | 5 | 4 | 5 | 4 | **4.55** |
| CodeRunner (plugin Moodle) `[16]` | 2 | 2 | 4 | 4 | 2 | 3 | 2.80 |
| VPL (Virtual Programming Lab) | 2 | 2 | 4 | 3 | 2 | 3 | 2.65 |
| nbgrader con carpeta `/exchange` compartida | 5 | 4 | 2 | 4 | 5 | 4 | 3.95 |

**Justificación (contraste prometido con CodeRunner en el Plan):**
- **CodeRunner y VPL** funcionan como jueces de caja negra: el estudiante envía código y recibe aprobado/fallido. No admiten narrativa *literate*, visualizaciones ni pseudocódigo ejecutable, y requieren instalación de plugin por la DSI en el Moodle central (`C2` = 2).
- **nbgrader** separa celdas de solución (`solution: true`) de celdas de prueba (`grade: true`, `locked: true`) con bloque `### INICIO PRUEBAS OCULTAS`, lo que da retroalimentación formativa inmediata sin revelar la evaluación sumativa.
- **Carpeta compartida** fue descartada: cada estudiante corre en su propio contenedor, y montar un volumen común permitiría leer entregas ajenas (C3 = 2). **`nbexchange`** (instalado desde `edina/nbexchange`, `nbexchange/Dockerfile`) resuelve el intercambio por HTTP autenticado contra el Hub; `UsuarioAva` (`nbexchange/nbexchange_config.py:45`) unifica la identidad con el `user_id` numérico de Moodle. El cliente se vendorizó en `notebook/nbexchange_cliente/` para compatibilidad con `nbgrader 0.8.5` y para corregir el descarte silencioso de entregas tardías en `collect.py`.
- **Motores propios** cierran lo que ninguna herramienta ofrece: `pseudo_uis.py` (intérprete de pseudocódigo UIS con 14 errores pedagógicos `PS01`–`PS14`, `RC-03`) y `ava_motor.py` (`revisar()` con huellas SHA-256 en L460, `sin_usar()` con inspección AST en L502, XP y pistas sin impacto en la nota, `RC-04`).

---

## 4. Eje 3 — Lenguaje del Componente de Servicio

**Necesidad:** API concurrente para telemetría de celdas, paneles, tokens y llamadas al LLM, con bajo consumo de memoria en un servidor compartido con 25–30 contenedores Jupyter.

| Alternativa | C1 | C2 | C3 | C4 | C5 | C6 | **Ponderado** |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **Go 1.25 + Gin 1.12 + sqlx 1.4 (adoptada)** | 4 | 4 | 5 | 5 | 4 | 5 | **4.45** |
| Python + FastAPI | 4 | 4 | 4 | 4 | 4 | 4 | 4.00 |
| Python + Django | 4 | 4 | 4 | 3 | 4 | 3 | 3.75 |
| Node.js + Express | 4 | 4 | 3 | 4 | 4 | 4 | 3.80 |

**Justificación:**
- Go compila a un **binario estático** de pocos MB y consumo de memoria del orden de decenas de MB, dejando la RAM del servidor a los kernels de los estudiantes (`RNF-02`).
- Las **goroutines** atienden en paralelo telemetría, paneles y tutor; el pool de clientes Gemini se controla con un **canal semáforo de capacidad 2** y conmutación a modelo alterno (`RNF-03`).
- La biblioteca estándar ofrece `crypto/hmac` y `subtle.ConstantTimeCompare` para los tokens `metricstoken` (`backend/internal/auth/metricstoken.go:43-93`) sin dependencias externas (`RNF-07`).
- `sqlx` mantiene SQL explícito y legible, lo que facilita auditar las consultas de analítica y el `JOIN` retroactivo de competencias (`RC-06`).
- **Desventaja aceptada:** curva de aprendizaje frente a Python para futuros mantenedores; mitigada con la documentación de `docs/API.md` y las pruebas `go test ./internal/...`.

---

## 5. Eje 4 — Motor de Base de Datos

**Necesidad:** escritura frecuente *append-only* de intentos y errores, consultas analíticas agregadas por microcompetencia, integridad referencial selectiva y custodia local de datos personales.

| Alternativa | C1 | C2 | C3 | C4 | C5 | C6 | **Ponderado** |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **PostgreSQL 16 en red `internal: true` (adoptada)** | 4 | 4 | 5 | 5 | 5 | 5 | **4.55** |
| SQLite | 4 | 4 | 3 | 2 | 3 | 5 | 3.50 |
| MySQL 8 | 4 | 4 | 4 | 4 | 4 | 5 | 4.10 |
| MongoDB | 3 | 4 | 4 | 4 | 3 | 4 | 3.65 |

**Justificación:**
- **SQLite** bloquea la base completa en cada escritura: con decenas de estudiantes enviando intentos a la vez la latencia crece (`C4` = 2). Se mantiene solo donde ya lo usa la herramienta (`gradebook.db` de nbgrader y la base interna de `nbexchange`).
- **MongoDB** facilita documentos flexibles, pero la analítica central es relacional (`intentos ⋈ ejercicio_competencias ⋈ competencias`).
- **PostgreSQL 16** (`postgres:16-alpine` en `docker-compose.yml`) aporta:
  - `CONSTRAINT TRIGGER ... DEFERRABLE` para imponer **máximo 2 competencias por ejercicio** (`migracion_v5.sql`, `RC-05`).
  - `JSONB` para las instantáneas congeladas de `corte_competencia` (`RF-14`).
  - `TIMESTAMPTZ` y `UPSERT` idempotente para notas y valoraciones.
  - Ingesta sin clave foránea rígida contra el catálogo de ejercicios, de modo que nunca se rechaza telemetría en vivo y el etiquetado se resuelve por `JOIN` al consultar (reclasificó intentos históricos sin migrarlos).
- Vive en `backend_db_net` (`internal: true`): solo `api_go` puede alcanzarla, y no publica puertos al host (`RNF-05`). La custodia local responde al principio de seguridad de la Ley 1581 de 2012 (`RNF-09`).

---

## 6. Eje 5 — Asistente Conversacional con IA

**Necesidad (`B4`):** tutor en español, latencia aceptable en aula, costo bajo, guía socrática sin entregar código ni filtrar pruebas.

| Alternativa | C1 | C2 | C3 | C4 | C5 | C6 | **Ponderado** |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **Google Gemini `3.5-flash` + failover `3.5-flash-lite` (adoptada)** | 4 | 5 | 4 | 4 | 3 | 5 | **4.20** |
| OpenAI GPT / Anthropic Claude (API comercial) | 5 | 5 | 4 | 4 | 3 | 2 | 4.15 |
| LLM local autoalojado (Llama, Mistral) | 3 | 5 | 5 | 1 | 3 | 2 | 3.40 |

**Justificación:**
- Un **LLM local** con calidad aceptable en español exige GPU; en CPU la latencia por respuesta haría inutilizable el tutor en una sesión de 35 minutos (`C4` = 1).
- Las **APIs comerciales premium** tienen calidad comparable pero mayor costo por token para un proyecto sin financiación.
- **Gemini** fue adoptado con un diseño de alta disponibilidad medido en producción: `gemini-3.5-flash` como modelo principal y `gemini-3.5-flash-lite` como alterno (`connectionGeminiApi.go:29-52`). El comentario del código documenta el caso real que motivó el cambio: el modelo principal respondía `503 high demand` a los 14–16 s mientras el alterno contestaba en 1 s.
- **Controles pedagógicos y de privacidad (independientes del proveedor):**
  - `tutor_ia.js` vacía el contexto si detecta celdas `test_`, `INICIO PRUEBAS OCULTAS` o `assert`.
  - `BuildTutorPrompt` (`backend/pkg/tutor/prompt.go:91`) impone un diálogo socrático de 5 pasos que no escribe la solución (`RC-02`).
  - `tutor_bridge.py` limita a 5 preguntas por cuadernillo y no envía correo, código estudiantil, curso ni notas (`RNF-09`).
- **Limitación reconocida:** las conversaciones no se persisten en PostgreSQL (`PENDIENTE_TUTOR_IA.md`); se documenta como trabajo futuro acotado.

---

## 7. Decisiones Arquitectónicas Complementarias

### 7.1 Protocolo de integración: LTI 1.1 en lugar de LTI 1.3 Advantage

| Criterio | LTI 1.1 (OAuth 1.0a) | LTI 1.3 Advantage (OIDC + JWT) |
|---|---|---|
| Configuración en `lms.uis.edu.co` | El docente crea una *Herramienta externa* en su curso | Requiere registro global de la herramienta (`client_id`, JWKS) por la administración central (DSI) |
| Seguridad del canal | Firma HMAC-SHA1 + TLS de Caddy + ventana NTP ±30 s | Firma RSA de JWT |
| Retorno de notas | Basic Outcomes (`replaceResult`) | AGS |
| Verificado en producción | Sí: cursos `28053` y `36074`, más de 124 lanzamientos | No disponible sin trámite DSI |

**Decisión:** LTI 1.1 con `LTIRoleAuthenticator(LTI11Authenticator)` (`hub_config/jupyterhub_config.py:83`). La debilidad relativa de OAuth 1.0a se compensa con TLS obligatorio y con tokens internos HMAC-SHA256 que hacen que la identidad la imponga el servidor (`IdentidadVerificada`, `backend/internal/middleware/metricsauth.go:65`).

### 7.2 Calificaciones: automatización en el AVA sin escribir aún en el gradebook de Moodle

**Qué quedó implementado:** al pulsar *Autograde*, `admin_bridge.py` invoca `registrar_notas.registrar()`, que lee `gradebook.db` y hace `POST /internal/notas`; `notasRepository.go` guarda la nota con `UPSERT` y protege la columna `enviado_a_moodle_en`. El Hub captura `lis_result_sourcedid` y `lis_outcome_service_url` y el backend los persiste en `estudiantes`.

**Qué no se activó y por qué:** el `POST replaceResult` hacia `https://lms.uis.edu.co/ava/mod/lti/service.php`. En el curso solo participó en el AVA aproximadamente la mitad del salón (grupo experimental); la otra mitad siguió la modalidad tradicional (grupo control). Escribir notas automáticas en el libro de calificaciones compartido habría modificado casillas oficiales solo para la mitad intervenida (`RC-07`). Además, Moodle asigna una sola columna por actividad LTI, y el curso usó un único enlace de acceso.

**Para institucionalizar con el 100 % del salón:** crear una actividad LTI por cuadernillo y añadir el envío firmado `replaceResult` usando los datos que ya están en la base.

### 7.3 Infraestructura: stack Docker Compose portátil en lugar de depender solo del servidor central DSI

| Modo | Uso real | Archivos |
|---|---|---|
| **Público con dominio** (`AVA_DOMINIO`) | Ensayo en GCP y piloto en Hetzner conectado a `lms.uis.edu.co` | `docker-compose.yml`, `Caddyfile` (Caddy 2.8, Let's Encrypt) |
| **Túnel Tailscale Funnel** | Equipo del docente o laboratorio detrás de NAT | `servidor/docker-compose.tunel.yml`, `servidor/Caddyfile.tunel` (`X-Forwarded-Proto: https`) |

Ambos se instalan con `servidor/instalar.sh` (idempotente, valida NTP, genera secretos, aplica migraciones `v3`–`v7`). La migración futura a una máquina virtual de la EISI o la DSI es un solo comando (`RNF-10`).

---

## 8. Resumen de Decisiones Adoptadas

| Eje `A3.2` | Tecnología adoptada (versión verificada) | Puntaje | Requerimientos que satisface |
|---|---|:-:|---|
| Entorno interactivo | JupyterHub 5.x + DockerSpawner + nbclassic (`notebook<7`) | 4.75 | `RF-01`, `RF-02`, `RNF-01`, `RNF-02`, `RNF-06` |
| Autocalificación e intercambio | nbgrader 0.8.5 + nbexchange (edina) + `ava_motor` + `pseudo_uis` | 4.55 | `RF-03`–`RF-07`, `RC-01`, `RC-03`, `RC-04` |
| Lenguaje de servicio | Go 1.25 + Gin 1.12 + sqlx 1.4 | 4.45 | `RF-08`–`RF-14`, `RNF-03`, `RNF-07` |
| Base de datos | PostgreSQL 16 (alpine) en red interna | 4.55 | `RF-09`, `RF-13`, `RF-14`, `RNF-05`, `RNF-09`, `RC-05`, `RC-06` |
| Asistente IA | Gemini `3.5-flash` → `3.5-flash-lite` | 4.20 | `RF-10`, `RNF-03`, `RNF-09`, `RC-02` |
| Integración LMS | LTI 1.1 OAuth 1.0a + Basic Outcomes persistido | — | `RF-01`, `RF-08`, `RC-07` |
| Infraestructura | Docker Compose dual (dominio / Tailscale Funnel) | — | `RNF-05`, `RNF-10` |

> [!IMPORTANT]
> Los puntajes son una herramienta de razonamiento comparativo hecha por los autores con base en los requerimientos, no una medición experimental. En el libro conviene presentarlos como "evaluación multicriterio de los autores" y apoyarlos con la evidencia de las suites `A3.5` listadas en [04_MATRIZ_TRAZABILIDAD_AVA.md](./04_MATRIZ_TRAZABILIDAD_AVA.md).
