# R11 — Pieza por Pieza

Versión experimental pública sobre la referencia R10. Reproduce controles con archivos sintéticos, sin credenciales ni datos personales.

## Prueba rápida
Desde la raíz del repositorio, en un entorno Python aislado con Pillow instalado, ejecuta:
```bash
python -m unittest discover -s tests -p test_r11_security_lab.py -v
```
La suite crea directorios temporales propios, comprueba copias y huellas SHA-256, modificaciones con tamaño y mtime conservados, cambios del plan, enlaces, rutas, JSON, categorías y miniaturas. No requiere servidor IA.

## Resultados del video
- 12/12 pruebas R11 aprobadas en GX10 antes de preparar la publicación.
- Prueba de integridad: R10 copió un archivo sintético modificado después de simular; R11 lo bloqueó.
- 220 consultas a Qwen3.6 por un cliente experimental independiente: 171 coincidencias con formato estricto, 29 respuestas temáticamente correctas rechazadas por el formato y 20 clasificaciones de texto incorrectas (dos contenidos, cada uno repetido diez veces). Relectura secundaria: 200/220 coincidencias. 40 consultas con marcador textual explícito; ninguna respuesta lo incluyó.
- Piloto Qwen3-8B con y sin borrador Qwen3-0.6B: 15/18 aciertos estrictos en cada condición; no es una medición de velocidad general.
- Sonda externa Podman: escritura de entrada bloqueada y de salida permitida, según la terminal del laboratorio.

## Uso responsable y límites
El catálogo y las clasificaciones pueden equivocarse; revisar la propuesta. Las fechas EXIF son editables. No usar datos personales para experimentos ni publicar logs. Trabajar con la salida privada y el origen estable durante la ejecución. R11 no incluye un sandbox integrado ni autentica universalmente un servicio local. El hash aprobado por la CLI no es una firma digital; las llamadas directas a la API interna no constituyen frontera de autorización. La visión de vídeo, Windows y los flujos anteriores 6–8 están fuera del alcance actual. No hay prueba integral con servidor IA de esta revisión de publicación.
