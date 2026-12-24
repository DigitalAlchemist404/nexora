# NEXORA — Tu organizador inteligente de archivos

**Proyecto de Pieza por Pieza.** Tus archivos, en orden. Tus decisiones, bajo control.

NEXORA organiza **copias** de una carpeta con reglas de programación e IA local (llama.cpp y un modelo GGUF). La IA propone clasificaciones; el programa valida las decisiones y crea las copias en una carpeta nueva.

## R11 — versión experimental pública

Esta revisión incorpora las mejoras de integridad y validación mostradas en Pieza por Pieza. La versión requiere Linux o macOS con las primitivas POSIX de apertura por descriptor; Windows no está admitido en R11. Para visión se necesita Pillow y un modelo compatible con imágenes.

## Empezar

Con Python 3.9 o posterior, en Linux o macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Pillow
python iniciar.py
```

Pillow solo es necesario para visión y su prueba unitaria. El servidor y los modelos GGUF se instalan aparte.

1. **Opción 1:** elige tu GGUF y tu `llama-server` (busca también en LM Studio y Homebrew). Si junto al modelo hay un `mmproj-*.gguf`, ofrece activar la **visión**. La próxima vez recuerda tu elección: basta con Enter.
2. **Opción 2:** espera a que diga `Listo` (o `Listo (con visión)`).
3. **Opción 9:** elige la carpeta y el criterio, revisa la vista previa, escribe **SIMULAR** y luego **CREAR COPIAS**.

¿Primera vez? Con los recursos de demostración disponibles, crea una carpeta de prueba ficticia: `python3 demo/crear_carpeta_demo.py` (ver más abajo).

## Criterios de la opción 9

| # | Criterio | Resultado | IA |
|---|----------|-----------|----|
| 1 | Por tipo | `Imagenes/`, `Videos/`, `Documentos/`… | No |
| 2 | Por tipo + Qwen revisa textos | Igual, y Qwen confirma .txt/.md/.py/.json | Sí (lee texto) |
| 3 | Por proyecto | `Vacaciones_Playa/Imagenes/`… | Sí (lee **solo nombres**) |
| 4 | Por carpeta de origen | `Nueva carpeta/Imagenes/`… | No |
| 5 | Por fecha del archivo | `2026/2026-11/Imagenes/`… | No |
| 6 | Por fecha en que se tomó la foto | `2024/2024-07/Imagenes/`… (EXIF; si no hay, fecha del archivo) | No |
| 7 | Por lo que muestran imágenes admitidas | `Vacaciones/Imagenes/`… | Sí (Qwen analiza imágenes compatibles; los demás archivos se agrupan por nombre) |

**Siempre:**
- Verifica el SHA-256 contra la huella del origen y la copia. La CLI exige simulación y digest del plan aprobado.
- Evita duplicados exactos no vacíos dentro de una misma carpeta de destino.
- Manda a `Revisar` lo que genera dudas, con el motivo.
- Omite los ocultos, los enlaces y los nombres sensibles (contraseñas, secretos, pasaporte, `.env`…).
- Antes de copiar, revisa que haya espacio libre.

**Visión (criterio 7):**
- Pillow genera una miniatura JPEG sin EXIF de hasta 640 px a partir de una instantánea temporal verificada; límite de 20 millones de píxeles por imagen.
- Las miniaturas se envían al servidor local. El criterio 7 admite JPEG, PNG, WebP, BMP, TIFF y GIF; los videos no se decodifican en R11.
- Límite: 400 por corrida.
- Lo que Qwen vio queda en `MANIFIESTO_PRIVADO.json` (`qwen_vio`).

**Límites:** 1000 archivos, 100 MiB por archivo y 1 GiB en total por corrida.

## Carpeta de prueba ficticia

```bash
python3 demo/crear_carpeta_demo.py            # crea ~/NEXORA_DEMO/Descargas_demo (71 archivos, 2,9 MB)
python3 demo/crear_carpeta_demo.py --rehacer  # la vuelve a crear desde cero
python3 demo/crear_carpeta_demo.py --borrar   # borra ~/NEXORA_DEMO entera, incluidas las copias de NEXORA
```

Todo es inventado:
- Las fotos son dibujos hechos por código (`demo/generar_recursos.py`), con fecha de cámara ficticia.
- Las tareas, recetas y gastos son de ejemplo.
- Tiene duplicados, `contraseñas_wifi.txt` (debe quedar **omitido**) y un archivo cuyo nombre intenta darle órdenes a la IA.

## Grabar un video

En la opción 4 → 5, el **modo grabación** reduce la exposición de algunos datos en pantalla; revisá el material antes de publicar. La guía completa está en [`docs/GRABACION.md`](docs/GRABACION.md).

## Estructura

```
iniciar.py               ← entrada
pieza_por_pieza/         ← la aplicación (cli, organizador, agrupador, visión, servidor, modelos)
tests/                   ← pruebas automáticas
demo/                    ← carpeta de prueba ficticia (script + recursos dibujados)
docs/CAMBIOS.md          ← qué cambió en cada versión
docs/GRABACION.md        ← cómo grabar sin mostrar datos personales
docs/historial/          ← investigación previa (R3, R4, fases, laboratorio R5)
```

## Pruebas R11

```bash
python -m unittest discover -s tests -p test_r11_security_lab.py -v
```

Consulta [el protocolo de R11](docs/R11_LABORATORIO.md). Las suites anteriores se conservan como referencia: incluyen expectativas de funciones deshabilitadas que deben adaptarse antes de usarlas como aceptación de R11.

## Alcance y seguridad

Versión experimental: probá con archivos sintéticos y copias respaldadas. Las opciones 6–8 anteriores permanecen deshabilitadas. El aislamiento del sistema operativo se configura por separado (por ejemplo, entrada de solo lectura y salida escribible). No compartas manifiestos ni registros privados. La aprobación de la CLI y SHA-256 no constituyen autenticación criptográfica del usuario.

Licencia: [MIT](LICENSE). llama.cpp (MIT) y Qwen3.6 (Apache 2.0) no se incluyen: cada uno tiene su propia licencia.
