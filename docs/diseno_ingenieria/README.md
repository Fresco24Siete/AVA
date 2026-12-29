# Suite de Diseño de Ingeniería y Documentación Metodológica — Proyecto AVA (`pg1435`)

**Proyecto de Grado (Modalidad: Práctica en la Docencia — EISI-UIS):**  
*Diseño, implementación y evaluación de un Ambiente Virtual de Aprendizaje (AVA) en Moodle-UIS con notebooks interactivos, autocalificación e inteligencia artificial para el curso de Algoritmos y Programación (`41333`) del programa de Ingeniería en Inteligencia Artificial.*

**Autores:** Diego Alejandro López Camacho (`2200162`) y Bryan Andrey Silva Vergel (`2221102`)  
**Director:** Jheyston Omar Serrano Luna, MSc  
**Trazabilidad contra código:** Generado y verificado contra el grafo AST del repositorio (`HEAD b5821e2`, `2.449 nodos`, `5.262 aristas`, `143 comunidades`).

---

## Índice de Entregables de Ingeniería (Fases 1, 2 y 3 del Plan Oficial `pg1435`)

| Orden | Archivo | Fase / OE / Actividad | Entregable del Plan que cubre |
|---:|---|---|---|
| **01** | [01_INFORME_F1_ANALISIS_MOODLE_UIS.md](./01_INFORME_F1_ANALISIS_MOODLE_UIS.md) | **Fase 1 (`OE1`)** · `A1.1`–`A1.4` | **Informe F1:** Caracterización funcional de Moodle-UIS (`lms.uis.edu.co`), políticas operativas DSI, Matriz `Capacidades Moodle-UIS × Microcompetencias` (con delimitación formal a **3 microcompetencias evaluables en notebooks**: `mCC87`, `mCP17`, `mCC103`) y Lista priorizada de brechas (`B1`–`B6`). |
| **02** | [02_SRS_REQUERIMIENTOS_AVA.md](./02_SRS_REQUERIMIENTOS_AVA.md) | **Fase 2 (`OE2`)** · `A2.1`–`A2.4` | **Documento SRS del AVA:** Requerimientos Funcionales (`RF-01`..`RF-14`), No Funcionales (`RNF-01`..`RNF-10`), **Cumplimiento normativo de la Ley Estatutaria 1581 de 2012** y Requerimientos Complementarios (`RC-01`..`RC-07`) con criterios de aceptación verificables. |
| **03** | [03_HISTORIAS_DE_USUARIO_AVA.md](./03_HISTORIAS_DE_USUARIO_AVA.md) | **Fase 2/3 (`§5.1`)** · Scrum | **Backlog Ágil Scrum:** 6 Épicas (`EP-01`..`EP-06`), planificación en 5 sprints quincenales y 18 Historias de Usuario (`HU-01`..`HU-18`) con criterios Gherkin (*Dado / Cuando / Entonces*) e implementación real `archivo:línea`. |
| **04** | [04_MATRIZ_TRAZABILIDAD_AVA.md](./04_MATRIZ_TRAZABILIDAD_AVA.md) | **Fase 2 y 3** · `A2.4` y `A3.5` | **Matriz de Trazabilidad End-to-End y Tabla Puente de Pruebas:** cruce bidireccional `OE ↔ Brecha ↔ RF/RNF/RC ↔ HU ↔ 3 Microcompetencias ↔ Código AVA ↔ Suites de aceptación A3.5`. |
| **05** | [05_DISENO_ARQUITECTONICO_Y_DIAGRAMAS_C4.md](./05_DISENO_ARQUITECTONICO_Y_DIAGRAMAS_C4.md) | **Fase 3 (`OE3`)** · `A3.1` | **Diseño Arquitectónico Modelo C4 y Diagramas UML:** C4 Nivel 1 (Contexto con LTI 1.1 y Gemini), C4 Nivel 2 (Contenedores y 2 redes Docker), C4 Nivel 3 (Componentes Go y Jupyter/Tornado), 4 Diagramas de Secuencia, Diagrama ER PostgreSQL 16 (`v2`–`v7`), Máquina de Estados `N1/N2/N3` y Despliegue Dual. |
| **06** | [06_SELECCION_Y_JUSTIFICACION_TECNOLOGICA_A3_2.md](./06_SELECCION_Y_JUSTIFICACION_TECNOLOGICA_A3_2.md) | **Fase 3 (`OE3`)** · `A3.2` | **Selección y Justificación Tecnológica:** evaluación multicriterio de los 5 ejes de la Tabla 2 (JupyterHub/DockerSpawner/nbclassic, `nbgrader`+`nbexchange`+motores propios vs. *CodeRunner*, Go 1.25, PostgreSQL 16, Google Gemini con failover) + LTI 1.1 y estrategia de notas en aula compartida. |
| **07** | [07_MANUAL_DESPLIEGUE_Y_OPERACION_AVA.md](./07_MANUAL_DESPLIEGUE_Y_OPERACION_AVA.md) | **Fase 3 (`OE3`)** · Tabla 2 F3 | **Manual de Despliegue y Operación Institucional:** Modo servidor público (`AVA_DOMINIO`) y modo túnel (`Tailscale Funnel`), configuración LTI 1.1 en Moodle-UIS, rutina semanal docente, congelación de cortes `pre`/`post` y respaldos de volúmenes. |
| **08** | [08_CATALOGO_CURRICULAR_CUADERNILLOS.md](./08_CATALOGO_CURRICULAR_CUADERNILLOS.md) | **Fase 3 (`OE3`)** · `A3.4` | **Catálogo Curricular de Contenidos Didácticos:** ficha técnica y pedagógica de los 12 cuadernillos semanales (`semana_01`–`semana_12`, 44 ejercicios vivos, 370 pts, motores `ava_motor` y `pseudo_uis`) y mapeo a `mCC87`, `mCP17` y `mCC103`. |
