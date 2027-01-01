<!-- =============================================================================
HYDRA-UMC-VISION-STREAMER - Multi-camera capture pipeline for the Vision AI Node
Copyright (C) JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="images/HYDRA_UMC_BANNER.svg" alt="HYDRA-UMC-VISION-STREAMER banner" width="100%">
</p>

# 🎥 HYDRA-UMC-VISION-STREAMER

<p align="center"><a href="README.md">🇺🇸 English</a> | 🇪🇸 <b>Español</b> | <a href="README_fra.md">🇫🇷 Français</a> | <a href="README_ita.md">🇮🇹 Italiano</a> | <a href="README_deu.md">🇩🇪 Deutsch</a> | <a href="README_zho.md">🇨🇳 简体中文</a> | <a href="README_jpn.md">🇯🇵 日本語</a> | <a href="README_por.md">🇵🇹 Português</a></p>

### 🚀 Pipeline GStreamer Optimizado para IA de Borde Multi-Cámara

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Framework-GStreamer-62B417.svg" alt="Framework">
  <img src="https://img.shields.io/badge/Platform-Raspberry%20Pi%20CM5-BC1142.svg" alt="Platform">
  <img src="https://img.shields.io/badge/Interface-8x%20USB%203.0-blue.svg" alt="Interface">
  <img src="https://img.shields.io/badge/Stage-Functional%20v0-green.svg" alt="Stage">
  <img src="https://img.shields.io/badge/Tests-385%20passing-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-0.3.0-0f6cbd.svg" alt="Version">
  <img src="https://img.shields.io/badge/Maturity-established-2EA44F.svg" alt="Maturity">
</p>

---

> **Estado de seguridad física y de ciberseguridad:** este ecosistema no es un sistema de seguridad certificado. Todavía no existe una ruta de E-STOP por hardware, ni límites ni enclavamientos aplicados por el firmware; los comandos de movimiento solo han movido máquinas reales en una impresora 3D y en una máquina de pick and place (no en una CNC ni en un láser), y ninguna parada de aquí es una función de seguridad; las imágenes de firmware se comprueban con CRC-32 y una firma Ed25519, y una compilación de versión rechaza las claves de desarrollo publicadas (los cargadores de URTC detrás del relé ya no usan una clave compartida: la placa principal verifica un registro Ed25519 contra una tabla de claves públicas, y una placa de expansión instala una imagen solo cuando la placa principal le ha confirmado esa imagen exacta); TLS y TLS mutuo son opcionales y están desactivados por defecto; aún no se ha poblado ni probado ninguna placa propia. Lee la [línea base de seguridad](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md) y el [modelo de amenazas](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md) antes de fiarte de cualquier afirmación de aquí para la seguridad de una persona.

---

## 📋 De un vistazo

| | |
|---|---|
| Versión | `0.3.0` |
| Madurez | Establecido |
| Tests | 385 (`python -m pytest -q tests`) |
| Tecnología | Python / GStreamer / MediaMTX |
| Destino | La Raspberry Pi CM5 de una celda HYDRA-UMC |
| En hardware real | Solo simulado: probado con emuladores, dobles de prueba o simuladores; no consta ninguna ejecución en hardware real para esta versión |

**Ir a:** [Resumen](#-resumen) · [Arquitectura](#-arquitectura) · [Inicio rápido](#-inicio-rápido) · [Pruebas](#-pruebas) · [Estructura del repositorio](#-estructura-del-repositorio) · [Proyectos relacionados](#-proyectos-relacionados)

## 🚦 Estado del proyecto

Cada línea es una parte de este repositorio y la luz dice hasta dónde llega hoy. Se escribe con lo que el repositorio puede demostrar (pruebas, compilaciones, ejecuciones), no con lo previsto.

🟢 Hecho y verificado · 🟡 Funciona, con límites conocidos · 🟠 Hecho a medias o sin verificar · 🔴 Sin hacer o sin funcionar

| Área | Estado | Qué significa aquí |
|---|---|---|
| Software | 🟢 | Completo para su propósito y estable; la comprobación de honestidad de este README lista los límites conocidos |
| Pruebas | 🟢 | 385 pruebas automáticas, ejecutadas en cada cambio |
| Hardware real | 🟠 | Solo simulado: probado con emuladores, dobles de prueba o simuladores; no consta ninguna ejecución en hardware real para esta versión |
| Interfaz y protocolos | 🟡 | Las rutas o los mensajes que ofrece están documentados y probados con un cliente; aún no los han usado todos los clientes |
| Integración | 🟠 | Sus mensajes y rutas se comprueban contra los contratos compartidos del SDK; no ha funcionado junto con el equipo real |
| Seguridad | 🟡 | El control de acceso, los límites de entrada o las firmas están implementados y probados en un ordenador; nadie ajeno al proyecto los ha revisado |
| Despliegue | 🟠 | Existe un instalador; todavía no se ha ejecutado en el banco de pruebas de la CM5 como servicio |
| Operación | 🟠 | Escribe registros; todavía no tiene punto de métricas ni de salud |
| Documentación | 🟢 | README en ocho idiomas, comprobado contra el manifiesto en cada cambio |

## 🎯 Resumen

**HYDRA-UMC-VISION-STREAMER** está pensado para ser la capa de ingesta de medios de alto rendimiento de la familia Vision AI Node. Su trabajo es la captura de bajo nivel, el pre-procesado y la distribución de hasta 8 flujos de cámara USB 3.0 concurrentes antes de que los fotogramas lleguen a la NPU Hailo-8. El pre-procesado (conversión de espacio de color, redimensionado, normalización) aún no tiene backend: el ISP de la Raspberry Pi 5 atiende cámaras del conector CSI, no cámaras USB, así que con cámaras USB el trabajo correría en la CPU o en un bloque V4L2 memoria a memoria que no se ha elegido.

**Varios espectadores, salud y credenciales:** cada espectador de una cámara recibe todos los fotogramas (el búfer compartido ya no lo consume el primer lector), `GET /health` responde `200` mientras llegan fotogramas y `503` en caso contrario (`connecting`, `stalled`, `given_up`), y si se agotan todos los reintentos de reconexión el proceso ahora termina con error en vez de servir un flujo vacío, de modo que su supervisor lo reinicia. Las contraseñas de las URL RTSP se enmascaran en registros y mensajes; pasa la URL con `--device-env VAR` (una variable de entorno) en lugar de `--device` para que no aparezca en la lista de procesos. Los hosts, dispositivos y rutas RTSP se validan antes de escribirlos en un pipeline generado, y el pipeline de una cámara IP usa `rtspsrc` con colas acotadas que descartan. Todo lo que registra el streamer pasa además por la redacción de secretos compartida (tokens, valores de `password=` y cabeceras bearer, además de las credenciales de las URL), el mismo módulo y los mismos vectores de prueba que los demás proyectos.

Este es uno de los 4 hijos de **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)**, el padre de integración de la familia: este proyecto solo posee la captura/pre-procesado, y no ejecuta su propia inferencia Hailo-8, API gRPC ni lógica de seguridad - eso está deliberadamente repartido entre sus 3 hermanos.

### Puntos Clave

* 🔑 **Token Bearer opcional:** en loopback el stream no necesita token; fuera de loopback se niega a arrancar sin uno (`--token-file` o `HYDRA_UMC_VISION_STREAMER_TOKEN`). Con un token configurado, `/stream` debe pedirse con `Authorization: Bearer <token>` (comparación en tiempo constante); solo `GET /health` queda abierta. *(implementado)*
* ✅ **Real v0 - generación de config, pipeline y relay:** `config.py` valida una config JSON por cámara (dispositivo, resolución, fps, formato); `pipeline.py` genera la descripción real del pipeline GStreamer para una cámara; `mediamtx_config.py` genera el `paths.yml` de MediaMTX correspondiente. Expuesto vía `config validate`/`config gst`/`config mediamtx` más abajo - no hace falta runtime de GStreamer, V4L2 ni cámara física para ejecutarlo ni testearlo.
* 📷 **Real v0 - captura+servido de cámaras USB e IP por RTSP:** `stream serve` de `mjpeg_server.py` abre de verdad una cámara y sirve MJPEG real por HTTP - un dispositivo USB/V4L2 (`--device 0`) o una cámara IP real por RTSP (`--device rtsp://usuario:contraseña@host:puerto/ruta`, vía el backend `cv2.CAP_FFMPEG` de OpenCV, sin dependencia extra). El `CameraConfig` de `config.py` ahora tiene un `source_type` real (`"usb"` por defecto, o `"ip"` con `host`/`rtsp_port`/`rtsp_path`/`username`/`password` y un constructor `rtsp_url()` real con percent-encoding). Probado solo con el simulador y fuentes simuladas; la verificación con cámaras IP reales sigue PENDIENTE de banco. Nota para esa sesión de banco: un segundo par de cámaras puede necesitar su propia ruta RTSP (`profile0` en lugar de `/11`).
* 🔁 **Real v0 - buffer acotado y reconexión:** `buffer.py`'s `FrameBuffer` es una cola de capacidad fija que descarta el frame MÁS ANTIGUO (nunca el más nuevo) al llenarse - la política real de contrapresión que necesita un relay en vivo para que un consumidor lento nunca haga crecer la memoria de este proceso sin límite. `reconnect.py`'s `ConnectionTracker` es una política real y determinista de reconexión con backoff exponencial para un enlace de cámara/relay caído. La ruta de captura real de `mjpeg_server.py` almacena en buffer un `Frame` (no solo bytes crudos) - una identidad real de `frame_id`/`session_id`/`capture_ts`, con un `session_id` genuinamente nuevo en cada reconexión real, para que dos frames de antes/después de un enlace caído nunca se confundan como un único flujo continuo. Expuesto vía `stream simulate` más abajo - totalmente testeable sin GStreamer ni cámara física.
* 📡 **Soporte RTSP/WebRTC (parcialmente previsto):** la ruta de relay RTSP (`rtspclientsink` → MediaMTX) está diseñada y su config se genera de verdad arriba; ejecutarla de verdad necesita el runtime de GStreamer que este entorno no tiene. La salida WebRTC sigue siendo completamente prevista.
* 🔌 **Límite de integración con HailoRT, preparado antes que el módulo:** `hailo_runtime.py` está escrito contra la API real y confirmada de `hailo_platform` (`VDevice`, `HEF`, `ConfigureParams`) - importada de forma perezosa para que este repositorio se instale/testee limpiamente sin el paquete `hailort` ni un módulo Hailo-8 presente - más una validación real de pre-vuelo de que la resolución configurada de una cámara realmente coincide con la forma del tensor de entrada de un modelo cargado, antes de que se envíe un solo frame al dispositivo. *(implementado, solo límite de integración - ejecutar de verdad la inferencia y parsear la salida NMS real de un modelo sigue siendo trabajo futuro.)*
* ⚡ **Pipeline Zero-Copy (previsto):** transferencia de buffers entre V4L2 y HailoRT diseñada para evitar copias de fotogramas innecesarias. *(trabajo futuro - necesita el runtime V4L2/HailoRT real que este entorno no tiene.)*
* 🌈 **Pre-procesado (previsto, con el backend aún por elegir):** redimensionado y conversión de formato de píxel en tiempo real, descargando trabajo de la CPU por fotograma. El ISP de la Pi 5 (PiSP) atiende las cámaras del conector CSI mediante libcamera, no las cámaras USB; para cámaras USB la conversión se haría en la CPU o en un bloque V4L2 de memoria a memoria, algo que aún no se ha investigado ni elegido. *(trabajo futuro: necesita el runtime V4L2 real y una cámara que este entorno no tiene.)*
* 🪪 **Identidad del fotograma, último fotograma y varias cámaras en un proceso:** cada parte del flujo MJPEG lleva `X-Frame-Id`, `X-Session-Id` y `X-Capture-Ts` (milisegundos desde la época, tomados cuando el sensor entregó el fotograma), de modo que un consumidor puede calcular la antigüedad de un fotograma; `GET /latest.jpg` y `GET /latest.json` responden el último fotograma y su identidad y antigüedad sin mantener un flujo abierto. `stream serve --config cams.json --camera NOMBRE` toma el dispositivo, el tamaño y la tasa (y las credenciales RTSP de una cámara IP) de la lista, de modo que ni un fichero de unidad ni la lista de procesos las llevan, y `stream serve-all --config cams.json --port N` sirve todas las cámaras de la lista desde un proceso y un puerto (`/<nombre>/stream`, `/<nombre>/latest.jpg`, `/<nombre>/latest.json`, `/<nombre>/health`, `/health`) en lugar de un intérprete y una copia de OpenCV por cámara. *(probado con fuentes simuladas; no con cámaras reales)*
* 📼 **Grabación en anillo con disparo por evento (apagada por defecto):** `--recording FICHERO` guarda en memoria los últimos segundos de cada cámara y los escribe en disco, con un manifiesto que lleva el SHA-256 de cada fotograma, solo cuando llega `POST /<camera>/record/trigger` (la caja negra de un incidente); el tamaño, el post-roll, la carpeta, el número de incidentes conservados y el intervalo entre dos disparos están en el fichero. Probado con fotogramas sintéticos; todavía nada envía el disparo desde un servicio de seguridad.
* 📡 **Publicación a MediaMTX con GStreamer (apagada por defecto):** `--publish FICHERO` ejecuta `gst-launch-1.0` como proceso hijo por cámara, le pasa los fotogramas de la captura (la cámara se abre una vez y ninguna contraseña llega a un argumento), lo reinicia tras un fallo con los retardos de reconexión y muestra su estado en `GET /<camera>/publish`. Probado con un programa sustituto; falta probar con un GStreamer y un MediaMTX reales.
* 🛠️ **Configuración Dinámica:** resolución, framerate y formato de píxel por cámara son reales y se validan hoy (`config.py`); el control de exposición/ganancia necesita el dispositivo V4L2 real y es trabajo futuro.
* 🧩 **Por qué existe como proyecto separado:** el ajuste de captura/ISP es una habilidad distinta y un dominio de fallos distinto al de la inferencia de modelos o la lógica de seguridad - mantenerlo en su propio proceso significa que un fallo de captura no puede tumbar [HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES), y ambos se pueden desarrollar/probar de forma independiente.
* 🔐 **Modelo de detección desde bytes verificados:** el modelo de detección de Hailo puede construirse a partir de los bytes que `HYDRA-UMC-DETECTION-HEF` ya leyó y comprobó, con su hash calculado de nuevo aquí, y la ruta nunca se reabre; los bytes vacíos o distintos se rechazan. *(Todavía no se ha ejecutado ningún modelo en un chip Hailo.)*

**Comprobación de honestidad - qué funciona hoy de verdad:** la validación de config, la generación de la descripción del pipeline GStreamer, la generación de la config de relay MediaMTX, la política real de buffer/reconexión, y el límite real de integración con HailoRT (`config.py`, `pipeline.py`, `mediamtx_config.py`, `buffer.py`, `reconnect.py`, `hailo_runtime.py`) son reales y están testeadas (385 tests). `stream serve` (`mjpeg_server.py`) es la única ruta que abre de verdad una cámara - un dispositivo USB/V4L2 o una cámara IP real por RTSP - y solo se ha probado con el simulador; todavía no se ha verificado contra cámaras IP reales ni contra una cámara USB físicamente conectada (ambas pendientes de banco). El pipeline completo GStreamer/PyGObject del que `config gst`/`config mediamtx` solo generan la descripción, y la inferencia real con Hailo-8, todavía necesitan ese runtime real y un módulo Hailo-8 real, que este entorno no tiene. Ver [`CHANGELOG.md`](CHANGELOG.md) para lo entregado exactamente hasta ahora, y "Estado Actual y Próximos Pasos" más abajo para lo que sigue abierto. `/stream` limita los espectadores simultáneos con `--max-clients` (por defecto 5, un 503 real a partir de ahí) para proteger el enlace Wi-Fi limitado de una CM5, y corta a un espectador que deja de leer a los 30 segundos (un tiempo límite de socket), de modo que un cliente atascado no ocupe para siempre uno de los puestos.

## 🧩 Papel en HYDRA-UMC

**HYDRA-UMC-VISION-STREAMER** es el lado de captura del Vision AI Node: valida la configuración de hasta ocho cámaras, describe la cadena de GStreamer y el relé MediaMTX de cada una y sirve un flujo MJPEG con un búfer de fotogramas acotado y una política de reconexión. La entrega al Hailo-8 es una frontera definida que necesita el entorno real.

> **Plataforma:** donde este README dice CM5, se refiere al banco piloto que funciona hoy; la plataforma objetivo de HYDRA-UMC es una NVIDIA Jetson Orin NX de 16 GB, un diseño que no se ha construido ni probado.

## 🏛️ Arquitectura

<p align="center">
  <img src="images/architecture.svg" alt="HYDRA-UMC-VISION-STREAMER architecture" width="100%">
</p>

<details>
<summary>Versión en texto del diagrama (Mermaid)</summary>

```mermaid
graph LR
    USB[8x Cámaras USB] --> V4L2[Captura V4L2]
    V4L2 --> ISP[Pre-procesado<br/>(backend por elegir)]
    ISP --> TEE[Elemento Tee]
    TEE --> HAI[Inferencia NPU Hailo]
    TEE --> DISP[Display Local / Stream]
```

</details>

### ARQUITECTURA DE PIPELINE PREVISTA

El diagrama de abajo es el flujo de datos objetivo hacia el que se construye este proyecto - la *forma* (qué elemento alimenta a cuál, la bifurcación `Tee`) está fijada por `pipeline.py` y se genera como sintaxis real `gst-launch-1.0` hoy, pero nada de este diagrama se ejecuta todavía: eso necesita el runtime V4L2/GStreamer/Hailo-8 real y cámaras USB físicas.

### INFORMACIÓN TÉCNICA AVANZADA

### Por qué no hay `hardware/`, `firmware/`, `os/` ni `models/` aquí

CM5 + Hailo-8 es hardware ya existente sin placa propia que diseñar, a diferencia de las placas STM32H757/STM32G474 a medida dentro de [HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC) - así que no existe carpeta `hardware/`/`firmware/` en ninguno de los 5 proyectos de Vision AI Node. `os/` (la imagen HydraOS compartida) y `models/` (los `.hef` compilados realmente servidos a la NPU) viven solo en el padre de integración, [HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE), porque es el proceso dueño de la imagen del host CM5 y del handle del dispositivo Hailo-8 - llevar copias separadas aquí sería solo estado extra que sincronizar sin ningún beneficio.

### Forma de pipeline prevista

El elemento `Tee` del diagrama de arriba es la decisión de diseño clave ya tomada antes de la implementación: los fotogramas capturados/pre-procesados están pensados para bifurcarse hacia dos consumidores a la vez - la ruta de inferencia Hailo-8 (alimentando a [HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)) y un stream opcional local/RTSP-WebRTC para monitorización humana - sin que la ruta de monitorización añada latencia a la ruta de inferencia.

### Decisiones de diseño ya tomadas

* **La versión se lee de los metadatos del paquete instalado, no está fija en el código** - `main.py` llama a `importlib.metadata.version("hydra-umc-vision-streamer")` en vez de una segunda cadena `__version__`, así `bump_version.py` solo tiene un lugar que editar y nunca pueden desincronizarse.
* **El bump cuentakilómetros solo toca `PATCH`/`MINOR` automáticamente** - `bump_version.py` acarrea `PATCH` a `MINOR` al pasar de 9 y `MINOR` a `MAJOR` al pasar de 9, pero nunca incrementa `MAJOR` por sí mismo; es una decisión humana deliberada, misma convención que `HYDRA-UMC-EDITOR-URDF/bump_version.py` y `HYDRA-UMC-SUITE/bump_version.py`.
* **El YAML de MediaMTX está hecho a mano, no sobre PyYAML** - la forma de salida de `mediamtx_config.py` (un mapa plano `paths:`, una entrada `source: publisher` por cámara) es lo bastante simple y fija como para que una dependencia real todavía no se justifique. Revisar si la config por cámara crece con campos anidados o de tipo lista.
* **El pipeline y la config de MediaMTX deben coincidir en una única ruta RTSP por cámara** - `rtsp_url_for()` es el único lugar que la deriva (a partir del nombre de la cámara), así `config gst` y `config mediamtx` nunca pueden discrepar sobre dónde vive el stream de una cámara.
* **`FrameBuffer` descarta el frame más antiguo, no el más nuevo, al llenarse.** El vídeo en vivo no tiene ningún uso para un backlog creciente de frames obsoletos - el frame más fresco es siempre el útil. Una cola que bloqueara a los productores en su lugar arriesgaría el propio hilo de captura real, y una cola que simplemente siguiera creciendo arriesgaría exactamente el fallo de memoria sin límite que esta verja existe para prevenir.
* **`reconnect.py` nunca duerme ni toca un socket real por sí mismo.** `ConnectionTracker` solo rastrea estado y devuelve cuánto debe esperar quien lo llama - esa división es lo que hace que todo el calendario de backoff (incluyendo rendirse honestamente tras `max_attempts`) sea exactamente reproducible en un test, sin reloj real ni enlace de cámara real involucrado.

## 🖼️ Capturas de pantalla

Capturadas en un banco de pruebas con datos de ejemplo inventados y sin ninguna instalación real detrás.

<p align="center">
  <img src="images/screenshots/stream.png" alt="Configuración de cámaras" width="100%">
</p>

<p align="center"><em>`config validate` y `config gst` comprueban una lista de cámaras e imprimen su pipeline, y `stream simulate` ejecuta la política de búfer y reconexión sin cámara.</em></p>

## 🚀 Inicio rápido

Requiere Python 3.10 o superior.

```bash
./build.sh  # Linux, macOS (build.bat on Windows)
./run.sh config validate --config cameras.json
./run.sh config gst --config cameras.json --camera cam0
./run.sh config mediamtx --config cameras.json --out mediamtx.yml
./run.sh stream serve-all --config cameras.json --port 8100
```

## 🧪 Pruebas

385 pruebas automáticas se ejecutan con `python -m pytest -q tests`. No necesitan hardware ni nada fuera de esta máquina.

El CI ejecuta `HYDRA_UMC_CI=1 python tools/ci_validate.py`, que comprueba el manifiesto, los documentos, los ocho README y las imágenes.

## 🏗️ Compilación y publicación

### Requisitos previos

* **Python 3.10 o superior** en el `PATH` (los scripts prueban `python3` y luego `python`).
* No hace falta GStreamer, herramientas V4L2 ni otra dependencia nativa todavía - **cero dependencias de terceros en tiempo de ejecución** en esta etapa (`dependencies = []` en `pyproject.toml`).
* Unas pocas decenas de MB de espacio en disco para un entorno virtual local en `.venv/`.

### Paso a paso

```bash
# Linux / macOS
./build.sh
```

1. **Lectura de la versión** - lee e imprime la versión del proyecto; compilar nunca la cambia (solo `python tools/hydra_project_tool.py bump` la sube).
2. **Entorno virtual** - crea `.venv/` si falta; lo reutiliza si ya existe.
3. **Instalación editable** - `pip install -e ".[dev]"` para que los cambios en `src/` tengan efecto inmediato, instala `pytest`, y registra el entry point de consola `hydra-umc-vision-streamer`.
4. **Compile-check** - `python -m compileall -q src` compila a bytecode cada archivo bajo `src/`, detectando errores de sintaxis en todo el paquete.
5. **Suite de tests real** - `python -m pytest tests/ -q` (385 tests que cubren config (incluido el parseo real de cámaras IP y el percent-encoding de `rtsp_url()`), pipeline, generación de MediaMTX, la política de buffer/reconexión, el límite de integración con HailoRT, la ruta de captura+servido MJPEG, y el CLI).

`set -euo pipefail` detiene el script en el primer paso que falle; el build solo reporta éxito si los 5 pasos tienen éxito.

```bash
./run.sh
```

Localiza el intérprete dentro de `.venv` (soporta ambos layouts, POSIX y Windows) y ejecuta `python -m hydra_umc_vision_streamer.main`, reenviando cualquier argumento - la invocación desnuda imprime nombre + versión + rol.

Ejemplo real - validar una config de cámaras, generar su pipeline GStreamer, y generar la config de relay MediaMTX correspondiente:

```bash
./run.sh config validate --config cameras.json
# 2 camera(s) in cameras.json
#   cam0: /dev/video0 1920x1080@30 MJPG
#   cam1: /dev/video1 640x480@15 YUYV
# config OK

./run.sh config gst --config cameras.json --camera cam0
# v4l2src device=/dev/video0 ! image/jpeg,width=1920,height=1080,framerate=30/1 ! jpegdec ! videoconvert ! tee name=t t. ! queue ! appsink name=cam0_hailo_sink t. ! queue ! rtspclientsink location=rtsp://localhost:8554/cam0

./run.sh config mediamtx --config cameras.json
# paths:
#   cam0:
#     source: publisher
#   cam1:
#     source: publisher
```

Ejemplo real - captura+sirve de verdad una cámara como MJPEG por HTTP (el único subcomando que abre un dispositivo real):

```bash
# Dispositivo USB/V4L2
./run.sh stream serve --device 0 --port 8100

# Cámara IP real por RTSP (probado con simulador; la verificación con hardware real está pendiente)
CAMERA_URL="rtsp://admin:secret@192.168.0.211:554/11" ./run.sh stream serve --device-env CAMERA_URL --port 8100 --width 1920 --height 1080 --fps 15
```

Ejemplo real - simula un consumidor lento contra un buffer acotado, y una conexión caída llevada a través de la política real de reconexión:

```bash
./run.sh stream simulate --buffer-size 8 --frames 1000 --consumer-rate 1000
# Pushed 1000 frame(s) through a buffer capped at 8
# Max buffer size observed: 8 (must never exceed 8)
# Frames dropped by backpressure: 972
#
# Simulated disconnect at frame 500
# Reconnect backoff schedule (s): [0.5, 1.0, 2.0, 4.0]
# Final connection state: given_up
```

```bat
:: Windows - mismos pasos, sintaxis batch
build.bat
run.bat
```

### Solución de problemas

* **No se encuentra `python`/`python3`** - instala Python 3.10+ y asegúrate de que está en el `PATH`.
* **`compileall` falla** - se introdujo un error de sintaxis real bajo `src/`; el build se detiene sin tocar la instalación, a propósito.
* **"No `.venv` found" en `run.sh`/`run.bat`** - ejecuta `build.sh`/`build.bat` al menos una vez antes; `run` nunca crea el entorno por sí mismo.
* **Instalación editable desactualizada** - borra `.venv/` y reconstruye; rara vez hace falta.

## 📂 Estructura del repositorio

<p align="center">
  <img src="images/repository-structure.svg" alt="Repository structure of HYDRA-UMC-VISION-STREAMER" width="100%">
</p>

<details>
<summary>Versión en texto del árbol</summary>

```text
HYDRA-UMC-VISION-STREAMER/
├── tools/                      código fuente
│   ├── build_test.py           Comprobación de compilación sin versionado
│   ├── ci_validate.py          Validación de manifiesto/CHANGELOG/docs usada por CI
│   ├── _doc_policy.py          Reglas de documentación compartidas por la familia (copia de la de HYDRA-UMC-SDK, mantenida en sincronía)
│   ├── _readme_parity.py       Comprobación de que los ocho README comparten estructura (copia de la de HYDRA-UMC-SDK, mantenida en sincronía)
│   ├── hydra_project_tool.py   Los mismos comandos en todos los repositorios: validate, test, ci, version, status, bump
│   └── extra_build_steps.py    Los pasos de compilación propios de este repositorio además de la prueba de compilación compartida (sus tests unitarios)
├── src/                        Código fuente (paquete hydra_umc_vision_streamer)
├── tests/                      Suite pytest real (config, pipeline, mediamtx, buffer, reconnect, hailo_runtime, mjpeg_server, CLI)
├── docs/                       Documentación y guías de ajuste
├── images/                     Banner y capturas del README
├── systemd/                    unidad de servicio
├── .github/                    flujo de CI y plantillas de incidencias
├── pyproject.toml              Metadatos del paquete, dependencias, versión cuentakilómetros
├── bump_version.py             Incremento de versión tipo cuentakilómetros (solo lo ejecuta el comando `bump` explícito)
├── bump_manifest_version.py    Sincroniza la versión de hydra-umc.project.json con la nativa (--sync)
├── build.sh / build.bat        venv + instalación editable + compile-check + tests
├── run.sh / run.bat            Ejecuta el entry point desde el venv local
├── CHANGELOG.md                Historial versión a versión (esquema cuentakilómetros, sin fechas)
├── Dockerfile                  imagen de contenedor
├── build-test.sh               comprobación de compilación sin cambios
├── hydra-umc.project.json      manifiesto: versión, madurez, familia
└── test.sh                     ejecuta las pruebas
```

</details>

## 🗺️ Hoja de ruta y límites conocidos

**Límites conocidos hoy**

**Qué funciona hoy:** la validación de config por cámara, la generación de la descripción del pipeline GStreamer, y la generación de la config de relay MediaMTX (`config.py`, `pipeline.py`, `mediamtx_config.py`), un buffer real y comprobablemente acotado y una política real y determinista de reconexión (`buffer.py`, `reconnect.py`, `stream simulate`), un límite real de integración con HailoRT (`hailo_runtime.py`) listo para un módulo Hailo-8 real en cuanto se conecte, y un camino real v0 de captura+servido (`mjpeg_server.py`, `stream serve`) que abre un dispositivo USB/V4L2 real **o una cámara IP real por RTSP** (`source_type: "ip"` en `config.py`, `cv2.CAP_FFMPEG` en `mjpeg_server.py`) vía OpenCV y sirve MJPEG real por HTTP - instalable en una CM5 vía `provisioning/install_vision_streamer.sh` de `HYDRA-UMC-OS` (una instancia systemd por cada slot de cámara asignado por el administrador, `systemd/hydra-umc-vision-streamer@.service`) y ya consumido en vivo por el proxy `GET /api/camera/:id/stream` de `HYDRA-UMC-SERVER` y las vistas de cámara de `HYDRA-UMC-STUDIO`. La ruta de cámara IP solo está cubierta con pruebas de simulador (la verificación con cámaras IP reales sigue pendiente de banco) - 385 tests en total, más un paquete Python real e instalable con un entry point verificado y un comando `bump` explícito, de estilo cuentakilómetros, que sube la versión (compilar nunca la cambia). Ver [`CHANGELOG.md`](CHANGELOG.md) para la salida de build/run capturada.

**Qué sigue abierto, sin orden particular, sin calendario comprometido, y bloqueado por hardware real:**

* Ejecutar de verdad el *pipeline generado* - el tee completo GStreamer/PyGObject hacia una rama de inferencia Hailo-8, no el v0 más simple de OpenCV (`stream serve` de arriba) - a través de un runtime real.
* Pre-procesado por hardware (redimensionado/conversión de formato): el ISP de la Pi 5 no atiende cámaras USB, así que primero hay que elegir el backend.
* Ejecutar de verdad la inferencia vía `hailo_runtime.py` (necesita un módulo Hailo-8 real y un `.hef` compilado real), y parsear el formato de salida NMS de ese modelo real - deliberadamente no adivinado sin el dispositivo para verificarlo.
* Salida WebRTC, y control de exposición/ganancia por cámara (necesita el dispositivo V4L2 real).
* `stream serve` todavía no se ha verificado contra una cámara USB física realmente conectada - solo contra `cv2.VideoCapture` mockeado en el límite del módulo (ver `tests/test_mjpeg_server.py`).

## 🌍 Idiomas

Este README y los documentos del repositorio existen en ocho idiomas: inglés, español, alemán, francés, italiano, japonés, chino y portugués (Portugal). Se escriben a la vez y el CI comprueba que los ocho ficheros tengan las mismas secciones y los mismos enlaces. Este repositorio no tiene pantalla ni catálogo de mensajes propios, así que no hay cadenas de interfaz que traducir.

## 🔗 Proyectos relacionados

Este proyecto es parte del ecosistema de robótica HYDRA-UMC del mismo autor (JuanenRac / Electro Hobby 3D). Vale la pena conocerlo, ya que una petición podría en realidad ser sobre alguno de estos en vez de sobre este repositorio.

**Proyecto Padre**
- **[HYDRA-UMC-VISION-NODE](https://github.com/JuanenRac/HYDRA-UMC-VISION-NODE)** — nodo de integración para el pipeline de visión Hailo-8, con una comprobación real de disponibilidad de hardware por etapa; el padre del que este repositorio es una etapa o consumidor específico, dentro de su propio pipeline de percepción.

**Proyectos Hermanos** — las demás etapas/consumidores del propio pipeline de percepción Hailo-8 de HYDRA-UMC-VISION-NODE
- **[HYDRA-UMC-DETECTION-HEF](https://github.com/JuanenRac/HYDRA-UMC-DETECTION-HEF)** — registro real de modelos compilados con verificación de carga segura por arquitectura Hailo/checksum.
- **[HYDRA-UMC-SAFETY-ZONES](https://github.com/JuanenRac/HYDRA-UMC-SAFETY-ZONES)** — lógica v0 de invasión de zona, vigencia de calibración y solicitud de E-STOP que toma las posiciones de los objetos de un fichero; ningún detector la alimenta y todavía no hay un E-STOP físico conectado.
- **[HYDRA-UMC-VISUAL-SERVOING-API](https://github.com/JuanenRac/HYDRA-UMC-VISUAL-SERVOING-API)** — ley de corrección Position-Based Visual Servoing con autorización condicionada al estado de zona; todavía sin estimación de pose por cámara.

**También Forma Parte del Ecosistema**

*Hardware y Plataforma Base*
- **[HYDRA-UMC](https://github.com/JuanenRac/HYDRA-UMC)** — el diseño de la placa madre del brazo robótico: host NVIDIA Jetson Orin NX + STM32H757 de doble núcleo (la CM5 queda como banco piloto), pensado para coordinar hasta 8 brazos herramienta por CAN-OTA/SPI-OTA (firmware en fase temprana; todavía no hay ninguna placa poblada).
- **[HYDRA-UMC-OS](https://github.com/JuanenRac/HYDRA-UMC-OS)** — capa de producto reproducible sobre Raspberry Pi OS para el CM5: agente de solo lectura, config/perfiles validados, aprovisionamiento WiFi de primer contacto.
- **[HYDRA-UMC-SDK](https://github.com/JuanenRac/HYDRA-UMC-SDK)** — el contrato JSON-Schema compartido y la barrera de software de puerta de trabajos contra la que cada bridge valida sus comandos (no es una función de seguridad certificada).
- **[HYDRA-UMC-CONNECTOR-HUB](https://github.com/JuanenRac/HYDRA-UMC-CONNECTOR-HUB)** — registro declarativo y validador de manifiestos de adaptador para conectores de máquinas externas; extiende la propia idea de contrato del SDK a máquinas externas sin sustituir a los proyectos de pasarela industrial.

*Backend Central y Clientes*
- **[HYDRA-UMC-SERVER](https://github.com/JuanenRac/HYDRA-UMC-SERVER)** — el backend headless real (REST/WebSocket) con el que habla de verdad cada cliente de control.
- **[HYDRA-UMC-STUDIO](https://github.com/JuanenRac/HYDRA-UMC-STUDIO)** — panel de control web con visualización 3D multi-robot en tiempo real.
- **[HYDRA-UMC-SUITE](https://github.com/JuanenRac/HYDRA-UMC-SUITE)** — centro de mando de enjambre de escritorio (PySide6) para varios servidores a la vez, empaquetado como ejecutable independiente.
- **[HYDRA-UMC-ANDROID-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-ANDROID-CONTROL)** — app nativa de control para Android con inicio de sesión biométrico y un compañero Wear OS emparejado.
- **[HYDRA-UMC-IOS-CONTROL](https://github.com/JuanenRac/HYDRA-UMC-IOS-CONTROL)** — app de control para iOS/iPadOS (SwiftUI) con sincronización en tiempo real por WebSocket.
- **[HYDRA-UMC-DSI](https://github.com/JuanenRac/HYDRA-UMC-DSI)** — interfaz táctil nativa para la pantalla táctil DSI de 7" a bordo, embebida en el propio CM5.
- **[HYDRA-UMC-EDITOR-URDF](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-URDF)** — creador/editor gráfico de URDF de escritorio que envía los modelos terminados al propio catálogo de STUDIO.
- **[HYDRA-UMC-EDITOR-STL](https://github.com/JuanenRac/HYDRA-UMC-EDITOR-STL)** — editor de escritorio de modelos STL, que transforma/reemplaza/quita/añade piezas reales en el mismo catálogo de modelos que también edita HYDRA-UMC-EDITOR-URDF.
- **[HYDRA-UMC-BRIDGE-AMR](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-AMR)** — barrera de coordinación para flotas AGV/AMR mediante un publicador MQTT VDA 5050 (probado solo contra una flota emulada).
- **[HYDRA-UMC-BRIDGE-CNC](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-CNC)** — coordinador de alto nivel para celdas CNC con acceso a estado/bytes de control GRBL (probado solo contra un emulador).
- **[HYDRA-UMC-BRIDGE-DROIDS](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-DROIDS)** — barrera de coordinación para droides con patas/humanoides, con un emisor de comandos para Boston Dynamics Spot (probado solo contra un emulador).
- **[HYDRA-UMC-BRIDGE-LASER](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-LASER)** — coordinador de celdas láser que lee 3 señales GPIO de llave/carcasa/enclavamiento (probado solo contra un chip simulado; no puede armar ni disparar un láser).
- **[HYDRA-UMC-BRIDGE-OPENPNP](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-OPENPNP)** — coordinador de alto nivel seguro para el flujo de placas de pick-and-place OpenPnP.
- **[HYDRA-UMC-BRIDGE-PRINTER3D](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-PRINTER3D)** — barrera de coordinación segura para impresoras 3D Moonraker/Klipper, con comandos de trabajo reales y controlados.
- **[HYDRA-UMC-BRIDGE-ROS2](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-ROS2)** — coordinador con un transporte ROS 2 rclpy importado de forma perezosa (todavía no ejecutado contra una instalación de ROS 2).
- **[HYDRA-UMC-BRIDGE-UAV](https://github.com/JuanenRac/HYDRA-UMC-BRIDGE-UAV)** — barrera de coordinación para UAV equipados con cámara, con un emisor de comandos MAVLink (probado solo contra un emulador).

*Plataforma de Herramientas URTC*
- **[URTC](https://github.com/JuanenRac/URTC)** — firmware para la placa física del Universal Robot Tool Controller, más de 25 perfiles de herramienta por bus CAN.
- **[URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER)** — herramienta de escritorio con GUI para flashear placas URTC, CAN-OTA más SWD/JTAG de chip completo.
- **[URTC-TESTER](https://github.com/JuanenRac/URTC-TESTER)** — herramienta de escritorio de diagnóstico CAN-bus en vivo para placas URTC, un panel por perfil de herramienta.
- **[URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO)** — alternativa basada en navegador a URTC-TESTER mediante la Web Serial API, sin instalación local.
- **[URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY)** — pasarela delante del bus CAN de URTC: lista de identificadores permitidos, límite de tasa y clave de sesión; software probado en ordenador, aún no en un bus real.

*Nodo IA Cognitivo (Hailo-10)*
- **[HYDRA-UMC-COGNITIVE-NODE](https://github.com/JuanenRac/HYDRA-UMC-COGNITIVE-NODE)** — nodo de integración para el pipeline cognitivo Hailo-10 (orquestación de LLM/VLA/voz).
- **[HYDRA-UMC-VLA-ENGINE](https://github.com/JuanenRac/HYDRA-UMC-VLA-ENGINE)** — codificación/decodificación real de tokens de acción y generación de trayectoria para un modelo Vision-Language-Action.
- **[HYDRA-UMC-VOICE-UI](https://github.com/JuanenRac/HYDRA-UMC-VOICE-UI)** — front-end de voz real (VAD + analizador de intención) con un relé a Watch acotado y con confirmación.
- **[HYDRA-UMC-SEMANTIC-PLANNER](https://github.com/JuanenRac/HYDRA-UMC-SEMANTIC-PLANNER)** — descomposición real de tareas basada en reglas y recuperación semántica de errores sobre códigos de error del MCU.
- **[HYDRA-UMC-DOCS-QA](https://github.com/JuanenRac/HYDRA-UMC-DOCS-QA)** — búsqueda real de documentos TF-IDF (solo librería estándar) sobre los propios documentos Markdown de este ecosistema.
- **[HYDRA-UMC-LOCAL-TECHNICIAN](https://github.com/JuanenRac/HYDRA-UMC-LOCAL-TECHNICIAN)** — técnico de mantenimiento con IA local y con puertas de política para el propio ecosistema - observa, diagnostica y propone arreglos; los dos niveles de riesgo más altos están deliberadamente sin implementar todavía.

*Orquestación y Enjambre*
- **[HYDRA-UMC-ORCHESTRATOR](https://github.com/JuanenRac/HYDRA-UMC-ORCHESTRATOR)** — nodo de integración con un contrato real de informe de salud gRPC/Protobuf y una máquina de estados de misión.
- **[HYDRA-UMC-JOB-DISPATCHER](https://github.com/JuanenRac/HYDRA-UMC-JOB-DISPATCHER)** — cola de trabajos real basada en prioridad con deduplicación, sobre una API HTTP real.
- **[HYDRA-UMC-NODE-HEALING](https://github.com/JuanenRac/HYDRA-UMC-NODE-HEALING)** — watchdog de salud de flota real basado en gRPC, con reintento/backoff y detección de discrepancia de identidad.
- **[HYDRA-UMC-PATH-PLANNER-3D](https://github.com/JuanenRac/HYDRA-UMC-PATH-PLANNER-3D)** — planificador de rutas 3D real basado en RRT, con validación real de colisión de obstáculos/espacio de trabajo.
- **[HYDRA-UMC-SWARM-SYNC](https://github.com/JuanenRac/HYDRA-UMC-SWARM-SYNC)** — sincronización de estado real mediante CRDT LWW-Element-Map, con pruebas de propiedades para convergencia multi-celda.

*Gemelo Digital y Simulación*
- **[HYDRA-UMC-TWIN](https://github.com/JuanenRac/HYDRA-UMC-TWIN)** — nodo de integración para el motor de gemelo digital, con un contrato real de sincronización por compatibilidad de versión.
- **[HYDRA-UMC-HIL-BRIDGE](https://github.com/JuanenRac/HYDRA-UMC-HIL-BRIDGE)** — enrutador hardware-in-the-loop con un enclavamiento de software por colisión entre simulación y hardware real (probado sin hardware real).
- **[HYDRA-UMC-PHYSICS-REPLICA](https://github.com/JuanenRac/HYDRA-UMC-PHYSICS-REPLICA)** — cinemática directa real y validación de límites articulares sobre un subconjunto real de URDF.
- **[HYDRA-UMC-SYNTHETIC-DATA-GEN](https://github.com/JuanenRac/HYDRA-UMC-SYNTHETIC-DATA-GEN)** — generador real de escenas 2D procedurales con exportación de anotaciones YOLO/COCO.

*Datos y Analítica*
- **[HYDRA-UMC-DATALAKE](https://github.com/JuanenRac/HYDRA-UMC-DATALAKE)** — almacén de series temporales real respaldado por sqlite3, con una API HTTP real de ingesta/consulta.
- **[HYDRA-UMC-ANOMALY-DETECTOR](https://github.com/JuanenRac/HYDRA-UMC-ANOMALY-DETECTOR)** — detector de anomalías real basado en FFT + línea base estadística, con monitorización de deriva.
- **[HYDRA-UMC-PRODUCTION-REPORTS](https://github.com/JuanenRac/HYDRA-UMC-PRODUCTION-REPORTS)** — cálculo real de OEE/disponibilidad sobre el histórico de DATALAKE, con exportación CSV reproducible.
- **[HYDRA-UMC-TELEMETRY-COLLECTOR](https://github.com/JuanenRac/HYDRA-UMC-TELEMETRY-COLLECTOR)** — pipeline real de ingesta CAN/WebSocket hacia DATALAKE, con deduplicación por secuencia.

*Pasarela Industrial*
- **[HYDRA-UMC-GATEWAY-INDUSTRIAL](https://github.com/JuanenRac/HYDRA-UMC-GATEWAY-INDUSTRIAL)** — nodo de integración que retransmite a protocolos industriales, con una capa real de lista blanca de comandos/contrapresión.
- **[HYDRA-UMC-OPCUA-SERVER](https://github.com/JuanenRac/HYDRA-UMC-OPCUA-SERVER)** — espacio de direcciones OPC-UA real, verificado con una sesión de cliente real del protocolo binario.
- **[HYDRA-UMC-MQTT-BROKER](https://github.com/JuanenRac/HYDRA-UMC-MQTT-BROKER)** — broker MQTT real con autenticación por cliente opcional y ACL de tópicos.
- **[HYDRA-UMC-MTCONNECT-ADAPTER](https://github.com/JuanenRac/HYDRA-UMC-MTCONNECT-ADAPTER)** — endpoints XML reales `/probe` y `/current` de MTConnect, con salida en modo degradado.

*Herramientas Complementarias y Operaciones del Ecosistema*
- **[HYDRA-UMC-DASHBOARD-AI](https://github.com/JuanenRac/HYDRA-UMC-DASHBOARD-AI)** — paneles de Resúmenes Inteligentes y Resaltado de Anomalías sobre DATALAKE/ANOMALY-DETECTOR, con un respaldo estadístico honesto.
- **[HYDRA-UMC-TOOL-CLI](https://github.com/JuanenRac/HYDRA-UMC-TOOL-CLI)** — CLI de flota con un contrato real y estable de códigos de salida, cliente real y en vivo de la propia API de HYDRA-UMC-SERVER.
- **[HYDRA-UMC-WATCH](https://github.com/JuanenRac/HYDRA-UMC-WATCH)** — app compañera de WearOS con patrones de alerta háptica y un relé de voz al teléfono emparejado (todavía no ejecutada en un reloj físico).
- **[URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK)** — firmware para un rack de montaje de placas con decodificación real de ID de herramienta y lógica de precalentamiento Smart Idle.
- **[URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL)** — firmware más un compañero de visión real en Python para un cabezal de inspección térmica/RGB.
- **[HYDRA-UMC-UPDATER](https://github.com/JuanenRac/HYDRA-UMC-UPDATER)** — herramienta administrativa de escritorio que descubre, clona y actualiza cada repositorio de este ecosistema.
- **[HYDRA-UMC-OS-REBUILDER](https://github.com/JuanenRac/HYDRA-UMC-OS-REBUILDER)** — herramienta de escritorio Windows/Linux que construye una imagen de la CM5 lista para grabar, precargada con las versiones más actuales del ecosistema, con configuración de primer arranque de Wi-Fi/usuario/SSH al estilo de Raspberry Pi Imager.
- **[HYDRA-UMC-OPS-AGENT](https://github.com/JuanenRac/HYDRA-UMC-OPS-AGENT)** — coordinador de incidencias de mantenimiento: un rol edge de bajo privilegio recopila un snapshot de inventario/salud saneado, un rol control-plane lo renderiza de solo lectura y pide a un proveedor de IA que sugiera un diagnóstico - nunca aplica un parche ni despliega nada.
- **[HYDRA-UMC-DEV-SERVER](https://github.com/JuanenRac/HYDRA-UMC-DEV-SERVER)** — host de desarrollo reproducible (Raspberry Pi 5 / CM5) que almacena el código del ecosistema y ejecuta tareas acotadas de compilación/pruebas bajo una cola duradera; un rol de desarrollo dedicado, explícitamente distinto de un CM5 operativo.

## 📚 Documentación

Dónde leer más:

* **[docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)** — cada subcomando (`config validate`/`gst`/`mediamtx`, `stream simulate`/`serve`, incluidos ejemplos reales de cámara USB e IP por RTSP), con salida real capturada.
* [Base de seguridad del ecosistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/SECURITY_BASELINE.md)
* [Modelo de amenazas del ecosistema](https://github.com/JuanenRac/HYDRA-UMC-DOCS/blob/main/docs/THREAT_MODEL.md)
* [Historial de cambios de este repositorio](CHANGELOG.md)
* [Licencia de este repositorio](LICENSE.md)

## 🤝 Contribuir y comunidad

* Antes de un pull request ejecuta `HYDRA_UMC_CI=1 py -3 tools/ci_validate.py` (o `HYDRA_UMC_CI=1 python3 tools/ci_validate.py`): debe imprimir `CI_VALIDATION=PASS`. No ejecutes `build.sh` ni `build.bat` para esta comprobación; compilar no es comprobar.
* Los ocho README se escriben desde una sola fuente en HYDRA-UMC-DOCS; no los edites a mano. Cambia la fuente y vuelve a escribirlos con `tools/make_readmes.py`.
* No afirmes en un README lo que no se ha ejecutado: di «simulado» o «sin probar en hardware» cuando esa sea la verdad.
* Mira [CONTRIBUTING.md](CONTRIBUTING.md), el [código de conducta](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md) y [SUPPORT.md](SUPPORT.md).

## 👤 AUTOR

**JuanenRac (Electro Hobby 3D)** · electrohobby3d@gmail.com

## 📜 LICENCIA

GPL-3.0-or-later - [LICENSE](LICENSE).
