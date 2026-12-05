"""Página web de la residencia CASC (Flask)."""

import os
import re
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote, urlparse

# Carga .env (solo en local) ANTES de importar content, que lee las variables.
try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover - python-dotenv es opcional
    pass

from flask import Flask, Response, redirect, render_template, request, url_for
from markupsafe import Markup, escape

import content

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
STATIC_IMG = STATIC_DIR / "img"
GALLERY_DIR = STATIC_IMG / "gallery"
ICONS_DIR = STATIC_DIR / "icons"
IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp", ".avif")

# Mientras DRAFT_MODE esté activo se muestra el aviso de borrador y se pide
# a los buscadores no indexar la página. Ponlo en 0 al publicar.
DRAFT_MODE = os.environ.get("DRAFT_MODE", "1") != "0"

MAX_LEN = {"nombre": 80, "relacion": 60, "mensaje": 800}

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def digits(value):
    return "".join(ch for ch in value if ch.isdigit())


def whatsapp_number():
    return digits(content.SITE["whatsapp"])


def whatsapp_link(message=""):
    """Enlace a WhatsApp con mensaje prellenado; sin número, lleva a Contacto."""
    number = whatsapp_number()
    if not number:
        return url_for("contacto")
    link = f"https://wa.me/{number}"
    if message:
        link += f"?text={quote(message)}"
    return link


def format_phone(value):
    """Número legible: '5216621234567' -> '+52 662 123 4567'."""
    num = digits(value)
    if len(num) == 10:
        return f"{num[:3]} {num[3:6]} {num[6:]}"
    if len(num) == 12 and num.startswith("52"):
        return f"+52 {num[2:5]} {num[5:8]} {num[8:]}"
    if len(num) == 13 and num.startswith("521"):
        return f"+52 {num[3:6]} {num[6:9]} {num[9:]}"
    return value.strip()


def tel_href(value):
    """Enlace tel: que funciona al tocarlo en el celular."""
    num = digits(value)
    if not num:
        return None
    if len(num) == 10:
        return f"tel:+52{num}"
    if len(num) == 13 and num.startswith("521"):
        return f"tel:+52{num[3:]}"
    return f"tel:+{num}"


def normalize_url(value):
    """Acepta 'miapp.up.railway.app' y la convierte en 'https://...'."""
    value = value.strip()
    if not value:
        return ""
    if not re.match(r"^https?://", value, re.I):
        value = "https://" + value
    parsed = urlparse(value)
    return value if parsed.netloc else ""


def maps_embed(value):
    """Acepta el src del mapa o el <iframe> completo que da Google Maps."""
    value = value.strip()
    match = re.search(r'src="([^"]+)"', value)
    if match:
        value = match.group(1)
    value = value.replace("&amp;", "&")
    parsed = urlparse(value)
    if parsed.scheme == "https" and parsed.netloc in {
        "www.google.com",
        "maps.google.com",
    }:
        return value
    return ""


def instagram_embed(url):
    """https://www.instagram.com/p/ABC123/ -> URL del iframe de esa publicación."""
    match = re.search(r"instagram\.com/(?:[\w.]+/)?(p|reel|tv)/([\w-]+)", url)
    if not match:
        return None
    kind, code = match.groups()
    return f"https://www.instagram.com/{kind}/{code}/embed/"


def facebook_timeline(page_url):
    """Muro de la página de Facebook (se actualiza solo, sin tokens)."""
    if "facebook.com/" not in page_url:
        return None
    return (
        "https://www.facebook.com/plugins/page.php?href="
        + quote(page_url, safe="")
        + "&tabs=timeline&width=500&height=640&small_header=true"
        "&adapt_container_width=true&hide_cover=false&show_facepile=false"
    )


def social_links():
    return [
        {"key": key, "label": label, "url": normalize_url(content.SOCIAL[key])}
        for key, label in content.SOCIAL_LABELS
        if content.SOCIAL.get(key)
    ]


def social_feed():
    posts = [e for e in (instagram_embed(u) for u in content.SOCIAL_POSTS) if e]
    return {
        "instagram": posts[:6],
        "facebook": facebook_timeline(content.SOCIAL.get("facebook", "")),
    }


def find_image(stem):
    for ext in IMAGE_EXT:
        if (STATIC_IMG / f"{stem}{ext}").is_file():
            return f"img/{stem}{ext}"
    return None


def gallery_images():
    """Fotos que se suban a static/img/gallery; el nombre del archivo es el pie."""
    if not GALLERY_DIR.is_dir():
        return []
    items = []
    for path in sorted(GALLERY_DIR.iterdir()):
        if path.suffix.lower() in IMAGE_EXT:
            caption = path.stem.replace("-", " ").replace("_", " ").strip()
            # El prefijo numérico solo sirve para ordenar: "01-fachada".
            parts = caption.split(" ", 1)
            if len(parts) == 2 and parts[0].isdigit():
                caption = parts[1]
            items.append(
                {
                    "src": f"img/gallery/{path.name}",
                    "caption": caption[:1].upper() + caption[1:],
                }
            )
    return items


@lru_cache(maxsize=None)
def _icon_svg(name):
    path = ICONS_DIR / f"{name}.svg"
    if not re.fullmatch(r"[a-z0-9-]+", name) or not path.is_file():
        return ""
    return path.read_text(encoding="utf-8").strip()


def icon(name, size=22, cls=""):
    """Ícono de Bootstrap Icons (los mismos que usa Casc WebApp) en línea,
    decorativo y del color del texto."""
    svg = _icon_svg(name)
    if not svg:
        return Markup("")
    classes = f"icon {cls}".strip()
    svg = re.sub(
        r"<svg[^>]*?(viewBox=\"[^\"]+\")[^>]*>",
        lambda m: (
            f'<svg class="{classes}" {m.group(1)} width="{size}" height="{size}" '
            'fill="currentColor" aria-hidden="true" focusable="false">'
        ),
        svg,
        count=1,
    )
    return Markup(svg)


def asset(filename):
    """URL de un archivo estático con versión, para que el navegador no use
    una copia vieja después de publicar cambios."""
    path = STATIC_DIR / filename
    version = int(path.stat().st_mtime) if path.is_file() else 0
    return url_for("static", filename=filename, v=version)


@app.template_filter("pend")
def pend(value):
    """Resalta los datos pendientes (los que empiezan con '[')."""
    text = str(value)
    if text.startswith("["):
        return Markup('<span class="pending">') + escape(text) + Markup("</span>")
    return escape(text)


@app.context_processor
def inject_globals():
    site = content.SITE
    app_url = normalize_url(site["app_url"])
    raw_number = site["phone"] or site["whatsapp"]
    return {
        "SITE": site,
        "NAV": content.NAV,
        "DRAFT_MODE": DRAFT_MODE,
        "wa": whatsapp_link,
        "asset": asset,
        "icon": icon,
        "has_whatsapp": bool(whatsapp_number()),
        "app_url": app_url,
        "app_href": app_url or url_for("acceso"),
        "app_external": bool(app_url),
        "contact_number": format_phone(raw_number) if raw_number else "[Teléfono o WhatsApp]",
        "contact_tel": tel_href(raw_number) if raw_number else None,
        "social": social_links(),
    }


@app.after_request
def security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; img-src 'self' data:; "
        "frame-src https://www.google.com https://maps.google.com "
        "https://www.facebook.com https://www.instagram.com; "
        "object-src 'none'; base-uri 'self'; frame-ancestors 'none'",
    )
    if request.path.startswith("/static/"):
        # Con ?v=... el archivo cambia de URL al cambiar, así que se puede
        # guardar mucho tiempo; sin versión, solo un día.
        max_age = 31536000 if request.args.get("v") else 86400
        response.headers["Cache-Control"] = f"public, max-age={max_age}"
    if DRAFT_MODE:
        response.headers.setdefault("X-Robots-Tag", "noindex, nofollow")
    return response


# ---------------------------------------------------------------------------
# Páginas
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    return render_template(
        "home.html",
        hero_image=find_image("hero"),
        services=content.SERVICES[:4],
        values=content.VALUES,
        feed=social_feed(),
    )


@app.route("/nosotros")
def nosotros():
    return render_template(
        "nosotros.html", intro=content.ABOUT_INTRO, values=content.VALUES
    )


@app.route("/servicios")
def servicios():
    return render_template("servicios.html", services=content.SERVICES)


@app.route("/galeria")
def galeria():
    address = content.SITE["address"]
    maps_search = None
    if not address.startswith("["):
        maps_search = (
            "https://www.google.com/maps/search/?api=1&query=" + quote(address)
        )
    return render_template(
        "galeria.html",
        gallery=gallery_images(),
        slots=content.GALLERY_SLOTS,
        maps_search=maps_search,
        maps_embed_url=maps_embed(content.SITE["maps_embed_url"]),
    )


@app.route("/contacto", methods=["GET", "POST"])
def contacto():
    form = {"nombre": "", "relacion": "", "mensaje": ""}
    errors = {}

    if request.method == "POST":
        form = {
            key: request.form.get(key, "").strip()[:limit]
            for key, limit in MAX_LEN.items()
        }
        if not form["nombre"]:
            errors["nombre"] = "Escribe tu nombre."
        if form["relacion"] not in content.RELACIONES:
            errors["relacion"] = "Elige el motivo de tu mensaje."
        if not form["mensaje"]:
            errors["mensaje"] = "Cuéntanos en qué podemos ayudarte."

        if not errors:
            if not whatsapp_number():
                errors["general"] = (
                    "Todavía no está configurado el número de WhatsApp de la "
                    "residencia. Intenta más tarde."
                )
            else:
                text = (
                    f"Hola, soy {form['nombre']}. {form['relacion']}. "
                    f"{form['mensaje']}"
                )
                # Nada se guarda: el mensaje se abre en WhatsApp para enviarlo.
                return redirect(whatsapp_link(text))

    return render_template(
        "contacto.html", form=form, errors=errors, relaciones=content.RELACIONES
    )


@app.route("/acceso")
def acceso():
    return render_template("acceso.html")


@app.route("/healthz")
def healthz():
    return "ok", 200, {"Content-Type": "text/plain; charset=utf-8"}


@app.route("/robots.txt")
def robots():
    body = "User-agent: *\nDisallow: /\n" if DRAFT_MODE else "User-agent: *\nAllow: /\n"
    return Response(body, mimetype="text/plain")


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 5000)))
