# Catálogo Curricular de Cuadernillos — Entorno AVA (Plan Oficial pg1435, curso 41333)

> **Contexto académico:** documentación formal del entregable de contenido didáctico (Actividad `A3.4` / Fase 3) del **Ambiente Virtual de Aprendizaje (AVA)** de la EISI-UIS.
>
> **Fuente de verdad (verificada contra el código, `HEAD b5821e2`):** los cuadernillos generados en `notebook/notebook_semana/semana_XX/cuadernillo.ipynb` (celdas `nbgrader` con `grade: true`), el mapeo [`competencias.json`](../../notebook/cuadernillos/competencias.json) y el estimador [`estimar_tiempo.py`](../../notebook/cuadernillos/estimar_tiempo.py). Todas las cifras de este documento se pueden regenerar con esos archivos.

---

## 1. Arquitectura pedagógica del cuadernillo autocontenido

Cada cuadernillo es el material de una semana lectiva (teoría de las dos clases, laboratorio y ejercicios autocalificados). El `.ipynb` es una **salida generada**: se edita `semana_XX/generador.py` + `contenido.py` y se construye con `build.py` (ver [README de cuadernillos](../../notebook/cuadernillos/README.md)). Al estudiante le llega **un solo archivo**, por eso el motor y los diagramas (SVG) van incrustados.

| Capa | Componente | Qué hace realmente |
|---|---|---|
| Formativa / lúdica | `motor/ava_motor.py` — clase `Motor` | Barra de XP, `quiz()`, `ordenar()`, `comprobar()`, `radar()`, botones de **pistas escalonadas** (`registrar_pistas` / `pista`) e insignia de cierre (`cerrar()`). No afecta la nota. |
| Sumativa | `nbgrader` (celdas `test_ejercicio_N`) | Pruebas visibles y ocultas que se ejecutan en `Autograde`; los puntos de cada celda suman la nota del cuadernillo. |
| Respuestas cerradas sin filtrar la solución | `revisar()` + `huella()` | En la celda solo viaja el **SHA-256 (16 hex) de la respuesta correcta** mezclado con ejercicio y llave; `revisar()` dice *cuáles* respuestas fallan (con su pista), nunca cuáles son las correctas. |
| Restricciones de solución | `sin_usar(funcion, *prohibido)` | Análisis **AST** de la función del estudiante (incluye auxiliares que invoque) para exigir, p. ej., «resuélvelo sin `for`». Pedido por el profesor en la reunión del 2026-09-22. |
| Pseudocódigo ejecutable | `motor/pseudo_uis.py` | Mini-intérprete de pseudocódigo en español (estilo PSeInt/Flowgorithm) que se ejecuta, se dibuja como diagrama de flujo y se traduce a Python. Errores del estudiante como catálogo pedagógico **`PS00`–`PS14`** (*qué pasó / por qué / cómo lo arreglas*), nunca traceback. Cubierto por `test_pseudo_uis.py`. |
| Calidad del contenido | `build.py` + `verificar.py` | `build.py` valida pares de celdas nbgrader, `grade_id` únicos, prefijo `test_`, `metadata.tutor_ia` y tope de 2 competencias por ejercicio. `verificar.py` comprueba que la solución **pasa** y que la plantilla del alumno **falla**. |

**Ajuste de duración:** a partir de la **semana 3** los cuadernillos se recortaron para ~**35–39 minutos** (semanas 1 y 2 quedaron de ~84–94 min por ser de arranque).

---

## 2. Tabla maestra de los 12 cuadernillos (`semana_01` a `semana_12`)

| Semana | Título (encabezado del notebook) | Insignia | Ejercicios calificables (`test_*`) | Puntos | Tiempo estimado* |
|:---:|---|---|:---:|:---:|:---:|
| 01 | Hola, máquina | — (insignia por defecto) | 7 | 25 | 84 min |
| 02 | Del problema al algoritmo | — (insignia por defecto) | 8 | 80 | 94 min |
| 03 | Decidir | «Quien decide» | 3 (E1, E2, E5) | 35 | 35 min |
| 04 | Repetir | «Quien automatiza» | 3 | 25 | 36 min |
| 05 | Consolidar | «Media vuelta» | 2 | 30 | 36 min |
| 06 | Buscar y ordenar | «Quien ordena» | 3 | 25 | 34 min |
| 07 | Matrices | «Quien tabula» | 3 | 25 | 37 min |
| 08 | Funciones y colecciones | «Quien empaqueta» | 3 | 25 | 39 min |
| 09 | Archivos y arreglos | «Quien persiste» | 3 | 25 | 39 min |
| 10 | Análisis y comunicación de datos | «Quien comunica» | 3 | 25 | 39 min |
| 11 | Programación orientada a objetos | «Quien modela» | 3 | 25 | 39 min |
| 12 | Modelado de sistemas (UML) | — | 3 | 25 | 38 min |
| **Total** | | | **44** | **370** | |

\* Salida de `python3 notebook/cuadernillos/estimar_tiempo.py` (leer + ejecutar + resolver).

Todos los cuadernillos llevan `metadata.tutor_ia.enabled = true` y `metadata.ava = {cuadernillo, semana, puntos}`; el nombre de carpeta es el `cuadernillo_id` usado por nbexchange, el tutor IA (cuota de 5 preguntas por cuadernillo) y la telemetría.

---

## 3. Mapeo curricular hacia las 3 microcompetencias en alcance

Equivalencias (ver [modelo_microcompetencias.md](../modelo_microcompetencias.md)): `I3 → mCC87`, `I1 → mCP17`, `I4 → mCC103`, `I7 → mCP88` (fuera de alcance, `en_alcance = FALSE` en `database/migracion_v7.sql`). Un ejercicio puede medir **máximo 2** competencias (lo fuerza la base de datos).

Conteo sobre los **ejercicios vivos** (los 44 `test_*` presentes en los notebooks) cruzados con `competencias.json`:

| Microcompetencia | Indicador | Ejercicios vivos que la miden | Puntos asociados | Semanas | Ejercicios |
|---|---|:---:|:---:|---|---|
| **mCC87** | `I3` | 36 | 327 | 1–12 | S01.3, S01.5, S01.7, S02.1, S02.3, S02.5, S02.7, S02.8, S03.1, S03.2, S03.5, S04.1–3, S05.1–2, S06.1–3, S07.1–3, S08.1–3, S09.1–3, S10.2–3, S11.1–3, S12.1–3 |
| **mCP17** | `I1` | 16 | 153 | 1–7, 9, 10 | S01.5, S01.7, S02.3, S02.4, S02.7, S02.8, S03.2, S04.1, S04.2, S05.2, S06.3, S07.2, S07.3, S09.3, S10.1, S10.3 |
| **mCC103** | `I4` | 4 | 40 | 11, 12 | S11.2, S11.3, S12.2, S12.3 |
| *mCP88* | `I7` | 0 | 0 | — | Excluida: no evaluable mediante notebooks |

Observaciones para el libro y la sustentación:

- **6 ejercicios vivos no tienen etiqueta de competencia** (S01.1, S01.2, S01.4, S01.6, S02.2, S02.6): son de calentamiento y cuentan para la nota pero no para la analítica de microcompetencias.
- Las entradas de `competencias.json` que no aparecen en los notebooks (p. ej. S03.3, S03.4, S03.6, S04.4–6) corresponden a **ejercicios retirados** en el recorte a 35 minutos; `build.py` las conserva para no romper el histórico de la base.
- `mCC103` pasó de 0 a 4 ejercicios con las semanas 11 (POO) y 12 (UML) — commit `ea9ebe8`. Sigue siendo la competencia con menos evidencia; conviene declararlo como limitación en el análisis de OE4.

---

*Documentos relacionados:* [04_MATRIZ_TRAZABILIDAD_AVA.md](./04_MATRIZ_TRAZABILIDAD_AVA.md) · [05_DISENO_ARQUITECTONICO_Y_DIAGRAMAS_C4.md](./05_DISENO_ARQUITECTONICO_Y_DIAGRAMAS_C4.md) · [cuadernillos_semanas_7_a_16.md](../cuadernillos_semanas_7_a_16.md)
