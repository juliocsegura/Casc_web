"""Página web de la residencia CASC (Flask)."""

import os
from pathlib import Path
from urllib.parse import quote

from flask import Flask, Response, redirect, render_template, request, url_for
from markupsafe import Markup, escape

import content

BASE_DIR = Path(__file__).resolve().parent
STATIC_IMG = BASE_DIR / "static" / "img"
GALLERY_DIR = STATIC_IMG / "gallery"
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".avif"}

# Mientras DRAFT_MODE esté activo se muestra el aviso de borrador y se pide
# a los buscadores no indexar la página. Ponlo en 0 al publicar.
DRAFT_MODE = os.environ.get("DRAFT_MODE", "1") != "0"

MAX_LEN = {"nombre": 80, "relacion": 60, "mensaje": 800}

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def whatsapp_number():
    return "".join(ch for ch in content.SITE["whatsapp"] if ch.isdigit())


def whatsapp_link(message=""):
    """Enlace a WhatsApp con mensaje prellenado; sin número, lleva a Contacto."""
    number = whatsapp_number()
    if not number:
        return url_for("contacto")
    link = f"https://wa.me/{number}"
    if message:
        link += f"?text={quote(message)}"
    return link


def find_image(stem):
    for ext in (".jpg", ".jpeg", ".png", ".webp", ".avif"):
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
    app_url = site["app_url"]
    return {
        "SITE": site,
        "NAV": content.NAV,
        "DRAFT_MODE": DRAFT_MODE,
        "wa": whatsapp_link,
        "has_whatsapp": bool(whatsapp_number()),
        "app_href": app_url or url_for("acceso"),
        "app_external": bool(app_url),
        "contact_number": site["phone"] or site["whatsapp"] or "[Teléfono o WhatsApp]",
    }


@app.after_request
def security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; img-src 'self' data:; frame-src https://www.google.com; "
        "object-src 'none'; base-uri 'self'; frame-ancestors 'none'",
    )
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
