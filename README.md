# Página web de la residencia CASC (Casa Centenario)

Sitio informativo hecho con Flask: inicio, quiénes somos, servicios, galería y ubicación, contacto y un acceso a la app (Casc WebApp). No tiene base de datos: el formulario de contacto abre WhatsApp con el mensaje ya escrito y no guarda datos.

## Correr en tu computadora

```bash
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # opcional: tus datos para probar
python app.py                    # http://localhost:5000
```

Pruebas automáticas:

```bash
pip install pytest
python -m pytest
```

## Qué completar

Lo que falta aparece resaltado en amarillo en la página mientras `DRAFT_MODE=1`.

1. **Datos de contacto**: en Railway (Variables) o en `content.py`. Están en `.env.example`:
   `RESIDENCE_SHORT_NAME` (por defecto "Casa Centenario"), `RESIDENCE_NAME`, `RESIDENCE_CITY`, `RESIDENCE_ADDRESS`, `VISIT_HOURS`, `RESIDENCE_PHONE`, `RESIDENCE_EMAIL`.
2. **WhatsApp**: `WHATSAPP_NUMBER` con lada de país y sin signos (ej. `5216621234567`). Con eso funcionan todos los botones.
3. **App**: `APP_URL` con la dirección de Casc WebApp (`https://...`). Activa el botón "Acceso a la app".
4. **Mapa**: en Google Maps, Compartir, Insertar un mapa, y pega en `MAPS_EMBED_URL` el valor de `src="..."` (también acepta el `<iframe>` completo).
5. **Textos**: servicios, quiénes somos y valores están en `content.py`. Los servicios son ejemplos: deja solo los que sean reales.
6. **Fotos**:
   - Portada: guarda una foto vertical como `static/img/hero.jpg` (también sirve `.webp` o `.png`).
   - Galería: guarda las fotos en `static/img/gallery/`. El nombre del archivo es el pie de foto (`01-fachada.jpg` se muestra como "Fachada"; el número solo ordena). Conviene que pesen menos de 400 KB cada una.
7. **Redes sociales**: `FACEBOOK_URL`, `INSTAGRAM_URL`, `TIKTOK_URL`, `YOUTUBE_URL` con el enlace de cada perfil. Aparecen como íconos en el pie y en la sección "Novedades" del inicio.
   - Con `FACEBOOK_URL` (una página pública de Facebook) se muestra su muro, que se actualiza solo.
   - En `INSTAGRAM_POSTS` pon hasta 6 enlaces de publicaciones (`https://www.instagram.com/p/...`) separados por comas. Instagram no deja mostrar el perfil completo sin conectar su API, así que estas se eligen a mano.
8. **Publicar sin aviso de borrador**: pon `DRAFT_MODE=0`. Mientras esté en 1, la página pide a los buscadores no indexarla.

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
static/icons/     íconos SVG de Bootstrap Icons 1.11.3 (los mismos de Casc WebApp, licencia MIT)
static/img/logo/  logo y favicons de Casa Centenario (copiados de Casc WebApp)
static/img/       fotos (hero.jpg y gallery/)
static/js/        menú, animaciones al hacer scroll y visor de fotos
tests/            pruebas automáticas (pytest)
```

## Detalles del diseño

- La identidad viene de Casc WebApp: la casita dorada del logo (redibujada en vector para que se vea nítida a cualquier tamaño), los favicons y los íconos de Bootstrap Icons.
- Para usar otro ícono, copia su `.svg` de [icons.getbootstrap.com](https://icons.getbootstrap.com) (versión 1.11.3) a `static/icons/` y úsalo con `{{ icon("nombre") }}` o en el campo `icon` de los servicios en `content.py`.

- Las animaciones se apagan solas si el teléfono o la computadora tiene activado "reducir movimiento".
- Sin JavaScript la página se ve completa: las animaciones, el menú plegable y el visor de fotos son extras.
- Las fotos de la galería se abren en grande al tocarlas; en el celular se pasa de una a otra deslizando.
- El botón flotante de WhatsApp aparece al bajar por la página (si hay `WHATSAPP_NUMBER`).
