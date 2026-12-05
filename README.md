# Página web de la residencia CASC

Sitio informativo hecho con Flask: inicio, quiénes somos, servicios, galería y ubicación, contacto y un acceso a la app (Casc WebApp). No tiene base de datos: el formulario de contacto abre WhatsApp con el mensaje ya escrito y no guarda datos.

## Correr en tu computadora

```bash
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                    # http://localhost:5000
```

## Qué completar

Lo que falta aparece resaltado en amarillo en la página mientras `DRAFT_MODE=1`.

1. **Datos de contacto**: en Railway (Variables) o en `content.py`. Están en `.env.example`:
   `RESIDENCE_NAME`, `RESIDENCE_CITY`, `RESIDENCE_ADDRESS`, `VISIT_HOURS`, `RESIDENCE_PHONE`, `RESIDENCE_EMAIL`.
2. **WhatsApp**: `WHATSAPP_NUMBER` con lada de país y sin signos (ej. `5216621234567`). Con eso funcionan todos los botones.
3. **App**: `APP_URL` con la dirección de Casc WebApp (`https://...`). Activa el botón "Acceso a la app".
4. **Mapa**: en Google Maps, Compartir, Insertar un mapa, y copia solo el valor de `src="..."` en `MAPS_EMBED_URL`.
5. **Textos**: servicios, quiénes somos y valores están en `content.py`. Los servicios son ejemplos: deja solo los que sean reales.
6. **Fotos**:
   - Portada: guarda una foto vertical como `static/img/hero.jpg` (también sirve `.webp` o `.png`).
   - Galería: guarda las fotos en `static/img/gallery/`. El nombre del archivo es el pie de foto (`01-fachada.jpg` se muestra como "Fachada"; el número solo ordena). Conviene que pesen menos de 400 KB cada una.
7. **Publicar sin aviso de borrador**: pon `DRAFT_MODE=0`. Mientras esté en 1, la página pide a los buscadores no indexarla.

## Desplegar en Railway

Usa un proyecto de Railway aparte del de Casc WebApp, para que los datos de los residentes queden aislados de la página pública.

1. En Railway: New Project, Deploy from GitHub repo, elige este repositorio.
2. Railway detecta Python por `requirements.txt` y arranca con el `Procfile` (gunicorn).
3. En Variables agrega las de la lista de arriba.
4. En Settings, Networking, genera un dominio o conecta el dominio propio (por ejemplo la página en el dominio principal y la app en un subdominio como `app.`).
5. Revisa `/healthz`: debe responder `ok`.

## Estructura

```
app.py            rutas y utilidades
content.py        textos y datos editables
templates/        páginas (Jinja)
static/css/       estilos
static/fonts/     tipografías (Young Serif y Atkinson Hyperlegible, licencia OFL)
static/img/       fotos (hero.jpg y gallery/)
```
