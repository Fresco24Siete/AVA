# Manual de Despliegue y Operación Unificado — Entorno AVA (Plan Oficial pg1435, curso 41333)

> **Contexto Académico e Institucional**: Este documento formaliza el procedimiento estándar de despliegue, configuración LTI, operación semanal docente, respaldos y diagnóstico del **Ambiente Virtual de Aprendizaje (AVA)** de la Escuela de Ingeniería de Sistemas e Informática (EISI) de la Universidad Industrial de Santander (UIS).

---

## 1. Requisitos de Hardware, Red y Sincronización NTP

Para garantizar una experiencia fluida e interactiva en las sesiones prácticas de los cursos de Inteligencia Artificial (curso 41333), el servidor que aloja el clúster de contenedores Docker del AVA debe cumplir con las siguientes especificaciones de dimensionamiento y sincronización:

### 1.1. Dimensionamiento de Hardware y RAM
* **Semanas 1 a 8 (Fundamentos, Algoritmos Básicos y Estructuras de Datos en Python)**:
  * **RAM**: Mínimo **4 GB** para un grupo concurrente de 25–30 estudiantes ejecutando cuadernillos Jupyter interactivos con validación local (`revisar()`).
  * **CPU**: 2 núcleos / 4 hilos (ej. vCPU estándar en VPS).
  * **Almacenamiento**: 20 GB SSD (NVMe recomendado para concurrencia de E/S en volúmenes Docker de JupyterHub).
* **Semanas 9 a 12 (Computación Numérica con NumPy, Manipulación de Datos con Pandas y Modelos Fundacionales)**:
  * **RAM**: Mínimo **8 GB** (recomendado 16 GB si se ejecutan notebooks pesados de procesamiento de matrices y dataframes en memoria por los 30 estudiantes simultáneos).
  * **CPU**: 4 vCPUs.
  * **Almacenamiento**: 40 GB SSD (para soportar los datasets, caché de dependencias y volúmenes persistentes de `nbgrader` y `nbexchange`).

### 1.2. Sincronización NTP Obligatoria
* **Requisito Crítico OAuth 1.0a / LTI**: La comunicación de Lanzamiento LTI 1.1 entre Moodle-UIS (`lms.uis.edu.co`) y el servidor AVA valida marcas de tiempo (`oauth_timestamp`). Si el reloj del servidor AVA difiere en **más de ±30 segundos** respecto al reloj oficial de Moodle, las peticiones serán rechazadas con errores de firma o autorización (`oauth_problem=oauth_timestamp_refused`).
* **Implementación**: Es obligatorio verificar la sincronización horaria mediante el demonio oficial del sistema operativo antes de habilitar el servidor en producción:
  ```bash
  sudo apt-get install -y chrony
  sudo systemctl enable --now chrony
  chronyc tracking
  ```

---

## 2. Modo 1 — Servidor Institucional o VPS con Dominio Público (`AVA_DOMINIO`)

Este modo está concebido para despliegues permanentes en infraestructura institucional (ej. servidores UIS o VPS cloud) con IP pública estática y un dominio registrado (ej. `ava.sistemas.uis.edu.co`).

### 2.1. Configuración DNS y Puertos
* **Registros DNS**: Apuntar un registro tipo `A` del dominio/subdominio hacia la dirección IPv4 pública del servidor.
* **Puertos de Red Requeridos**:
  * `80/TCP`: Redirección automática HTTP a HTTPS y validación ACME de Let's Encrypt por Caddy.
  * `443/TCP`: Tráfico seguro HTTPS para la interfaz web de JupyterHub, Hub LTI y Panel Docente.

### 2.2. Arquitectura de Red Docker y Seguridad (Aislamiento de Contenedores)
> [!IMPORTANT]
> **Advertencia de Seguridad Docker (`ports:` vs `ufw`/`iptables`)**: En la arquitectura del AVA, **ningún contenedor interno de base de datos o aplicación expone puertos directamente al host exterior**. 
> 
> * La base de datos PostgreSQL opera exclusivamente dentro de la red interna de Docker denominada `backend_db_net`, configurada con la directiva `internal: true`, lo que bloquea por completo cualquier enrutamiento hacia interfaces de red externas o públicas.
> * Únicamente el proxy reverso **Caddy** expone los puertos `80` y `443` hacia el exterior, actuando como pasarela segura que enruta las peticiones HTTP/HTTPS mediante proxy pass interno (`http://hub:8000`, `http://panel-docente:5000`, etc.).

---

## 3. Modo 2 — Servidor Local / PC del Docente detrás de NAT con `Tailscale Funnel`

Para escenarios de demostración rápida, talleres en aulas sin IP pública o uso en la estación de trabajo del docente detrás de un enrutador NAT/firewall institucional restrictivo, el AVA soporta el despliegue mediante túneles seguros.

### 3.1. Procedimiento de Instalación Local
El script automatizado [instalar-servidor.sh](file:///home/bryan/AVA/servidor/instalar-servidor.sh) (ejecutado sobre la rama `main`) gestiona la verificación de prerequisitos, despliegue de volúmenes y orquestación con Docker Compose:
```bash
git clone -b main https://github.com/uis-sistemas/AVA.git /home/bryan/AVA
cd /home/bryan/AVA
bash servidor/instalar-servidor.sh
```

### 3.2. Caddyfile para Túneles (`Caddyfile.tunel`)
Cuando se opera detrás de `Tailscale Funnel`, el archivo [Caddyfile.tunel](file:///home/bryan/AVA/servidor/Caddyfile.tunel) configura adecuadamente las cabeceras de reenvío proxy, garantizando que el protocolo seguro sea transmitido correctamente a los servicios internos mediante la cabecera `X-Forwarded-Proto: https`.

### 3.3. Indicador Gráfico de Estado (GNOME Tray / `ava_indicador.py`)
Para facilitar la supervisión en entornos de escritorio Linux, el AVA incluye un script de barra de tareas ([ava_indicador.py](file:///home/bryan/AVA/servidor/ava_indicador.py)) que reporta en tiempo real la salud de los contenedores Docker y el estado de la conexión Tailscale.

---

## 4. Configuración Paso a Paso de la Actividad LTI 1.1 en Moodle-UIS

La integración del AVA con el LMS institucional Moodle-UIS (`lms.uis.edu.co`) se realiza mediante el estándar interoperable **IMS LTI 1.1 (Learning Tools Interoperability)**:

1. **Creación de la Actividad en Moodle**:
   * En el curso respectivo (`41333`), activar edición y seleccionar **Añadir una actividad o recurso** -> **Herramienta externa** (External Tool).
2. **Parámetros de Conexión**:
   * **Nombre de la herramienta**: `Ambiente Virtual de Aprendizaje (AVA) - EISI UIS`.
   * **URL de la herramienta / URL de lanzamiento**: `https://<AVA_DOMINIO>/hub/lti/launch` (o la URL pública provista por Tailscale Funnel).
   * **Clave de consumidor (Consumer Key) / `LTI_CLIENT_KEY`**: Definida en el archivo `.env` del servidor AVA (ej. `uis_eisi_ava_key_2026`).
   * **Secreto compartido (Shared Secret) / `LTI_CLIENT_SECRET`**: Clave criptográfica configurada en el `.env` del servidor.
3. **Mitigación de Bloqueo de Cookies (`SameSite=None`) en Navegadores Modernos**:
   * **Contenedor de lanzamiento**: Configurar explícitamente **"Ventana nueva"** (New Window). Esta medida mitiga las restricciones de seguridad de Safari, Chrome y Firefox respecto a cookies de terceros y políticas `SameSite=None`, garantizando que la sesión OAuth / JupyterHub no sea bloqueada al abrirse dentro de un marco `iframe` incrustado en Moodle.
4. **Opciones de Privacidad y Calificaciones**:
   * **Compartir nombre del usuario con la herramienta**: Seleccionar *Siempre*.
   * **Compartir dirección email del usuario con la herramienta**: Seleccionar *Siempre*.
   * **Aceptar calificaciones de la herramienta**: Habilitar (permite registrar la retroalimentación y calificaciones sumativas evaluadas por `nbgrader`).

---

## 5. Operación Semanal del Docente

El ciclo de vida pedagógico y técnico de cada semana de clases se gestiona desde el panel de control docente (`https://<AVA_DOMINIO>/panel-docente`), operando mediante una rutina estandarizada de 4 fases:

```mermaid
flowchart LR
    A["1. Collect\n(Recoger Cuadernillos)"] --> B["2. Autograde\n(Calificación Automática + Subida a Postgres)"]
    B --> C["3. Generate Feedback\n(Generar Retroalimentación)"]
    D["Publicar Semana\n(Generate -> Release)"] -.-> A
    C --> D
```

1. **Rutina de Cierre de Actividades (4 Botones)**:
   * **Collect**: Recoge de forma centralizada las entregas de los cuadernillos de los estudiantes desde el sistema de intercambio de tareas (`nbexchange`).
   * **Autograde**: Ejecuta la suite de pruebas unitarias automatizadas de `nbgrader` sobre los cuadernillos entregados. *Nota crítica*: Este proceso dispara automáticamente la subida de notas al esquema PostgreSQL (`admin_bridge.py`, `registrar_notas.py`, columna `cuadernillo_notas.enviado_a_moodle_en`), persistiendo los identificadores `lis_result_sourcedid` y `lis_outcome_service_url` recolectados durante el lanzamiento LTI 1.1.
   * **Generate Feedback**: Compila los reportes detallados de errores, puntajes y pistas utilizadas por cada estudiante.
   * **Release Feedback**: Libera y publica las calificaciones y retroalimentaciones para que los estudiantes puedan consultarlas en su interfaz de usuario.
2. **Publicación de Nueva Semana**:
   * Mediante las acciones `Generate` -> `Release / publicar-cuadernillo`, el docente despliega los materiales correspondientes a la semana en curso.
3. **Carga de Microcompetencias**:
   * Uso del comando o botón `cargar-competencias` para sincronizar las definiciones curriculares del archivo `competencias.json` con la base de datos de evaluación.
4. **Congelación de Cortes (`pre` / `post`)**:
   * En los periodos de evaluación parcial, el panel permite la congelación formal de los estados de entrega mediante los modos `pre` y `post` para auditoría académica.

---

## 6. Respaldo, Restauración y Diagnóstico

Para garantizar la continuidad operativa y la integridad de las calificaciones de los estudiantes, el administrador del servidor dispone de rutinas automatizadas de respaldo y verificación.

### 6.1. Volúmenes Docker Críticos
El sistema gestiona 4 volúmenes persistentes fundamentales que deben incluirse en cualquier política de respaldos (cron nocturno):
1. `postgres_data`: Contenedor de la base de datos relacional (usuarios, calificaciones LTI, auditoría de envíos).
2. `nbgrader_shared`: Repositorio compartido de evaluaciones, bases de cuadernillos y configuraciones de tareas.
3. `nbexchange_data`: Directorio de intercambio donde se depositan y recogen los cuadernillos de los estudiantes.
4. `ava-trabajo-*`: Espacios de trabajo persistentes asignados a los contenedores individuales de JupyterHub por cada alumno.

### 6.2. Comandos de Respaldo y Restauración
* **Respaldo de Base de Datos y Volúmenes**:
  ```bash
  docker exec -t ava-postgres-1 pg_dump -U postgres ava_db > /opt/ava_backup_$(date +%F).sql
  tar -czvf /opt/ava_volumes_backup_$(date +%F).tar.gz /var/lib/docker/volumes/ava_*
  ```
* **Restauración**:
  ```bash
  cat /opt/ava_backup_YYYY-MM-DD.sql | docker exec -i ava-postgres-1 psql -U postgres ava_db
  ```

### 6.3. Verificación de Salud del Sistema
Para validar que todos los servicios, puertos y contenedores operan dentro de los parámetros esperados, ejecute la herramienta de diagnóstico integrada:
```bash
bash servidor/diagnostico.sh
# O la comprobación integral de instalación:
bash servidor/instalar.sh --verificar
```
