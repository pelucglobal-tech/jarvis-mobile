# Render local sin servicios de pago — Aula Digital piloto 01

**Objetivo:** producir un MP4 vertical de revisión en un ordenador propio, sin API, cuenta externa, subida ni publicación.

## Requisitos

- Python 3.10 o posterior.
- FFmpeg y FFprobe disponibles en PATH.
- eSpeak NG para la locución sintética en español (opcional si solo se quiere validar imagen y montaje).
- Pillow para crear las tarjetas gráficas.
- Tipografías DejaVu Sans instaladas.
- Espacio libre para los archivos temporales y el MP4.

No se necesita clave API ni servicio de render en la nube. El render usa CPU local y puede tardar según el equipo.

## Windows (PowerShell)

1. Instala Python desde python.org y FFmpeg desde una distribución confiable; añade ambos a PATH.
2. Instala eSpeak NG desde su distribución oficial si deseas voz sintética; añade `espeak-ng.exe` a PATH.
3. En la raíz del repositorio:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip pillow
python --version
ffmpeg -version
ffprobe -version
espeak-ng --version
python -m py_compile scripts\render_aula_pilot_01.py
python -m unittest discover -s scripts -p "test_render_aula_pilot_01.py" -v
```

Si PowerShell bloquea la activación del entorno, ejecuta Python directamente como `.venv\Scripts\python.exe`; no cambies políticas de seguridad del equipo solo para este paso.

## Linux (Debian/Ubuntu)

```bash
sudo apt-get install ffmpeg espeak-ng fonts-dejavu-core python3-venv python3-pil
python3 -m py_compile scripts/render_aula_pilot_01.py
python3 -m unittest discover -s scripts -p 'test_render_aula_pilot_01.py' -v
```

La instalación de paquetes puede requerir permisos de administrador. No instales nada si el equipo está gestionado por otra persona o no tienes autorización.

## Generar el borrador

Desde la raíz del repositorio:

```bash
python scripts/render_aula_pilot_01.py --silent
```

Genera un vídeo sin voz para revisar escenas, ritmo y duración. Para probar la locución sintética española:

```bash
python scripts/render_aula_pilot_01.py
```

Salida esperada:

- `output/aula-digital/AULA-PILOTO-01_es-ES.mp4`
- `output/aula-digital/render-manifest.json`

El manifiesto deja explícito que la revisión humana sigue pendiente y que la publicación no está autorizada. Si la voz sintética no cabe en un bloque, el programa se detiene; no acelera la voz automáticamente. En ese caso hay que revisar la locución o grabar una voz humana autorizada y volver a sincronizar.

## Control manual obligatorio

- Reproducir el MP4 completo, no solo el primer fotograma.
- Confirmar 720×1280, duración aproximada de 48 segundos, audio presente (salvo modo `--silent`) y ausencia de errores de reproducción.
- Escuchar pronunciación, pausas, volumen y naturalidad; la voz de eSpeak NG es sintética y puede sonar robótica.
- Revisar texto, contraste, márgenes seguros y ortografía en un teléfono.
- Comparar cada subtítulo con la locución final. El SRT de fuente se debe resincronizar si se modifica el audio.
- Revisar derechos de voz, fuentes y cualquier recurso añadido.

## Límites

El MP4 generado es un borrador local, no una pieza aprobada. No se conecta a YouTube ni a otras plataformas. No sube archivos, no abre cuentas, no envía mensajes, no publica y no incurre en costes de API. La aprobación del propietario sigue siendo necesaria antes de cualquier publicación.
