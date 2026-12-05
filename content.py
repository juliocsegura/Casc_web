"""Contenido editable de la página de la residencia CASC.

Todo lo que dice "[entre corchetes]" es un dato pendiente: la página lo
muestra resaltado en amarillo para que se vea qué falta por completar.

Los datos de contacto se pueden poner aquí o, mejor, como variables de
entorno en Railway (así no hay que tocar el código para cambiarlos).
"""

import os


def env(name, default=""):
    return os.environ.get(name, default).strip()


# ---------------------------------------------------------------------------
# Datos de la residencia
# ---------------------------------------------------------------------------
SITE = {
    # Nombre corto que se ve en el logo, el título de la pestaña y los textos.
    "short_name": env("RESIDENCE_SHORT_NAME", "Casa Centenario"),
    "full_name": env("RESIDENCE_NAME", "[Nombre completo de la residencia]"),
    "city": env("RESIDENCE_CITY", "[Ciudad]"),
    "address": env("RESIDENCE_ADDRESS", "[Dirección de la residencia]"),
    "visit_hours": env("VISIT_HOURS", "[Horario de visitas]"),
    # Teléfono para mostrar en la página (opcional).
    "phone": env("RESIDENCE_PHONE", ""),
    "email": env("RESIDENCE_EMAIL", ""),
    # Número de WhatsApp con lada de país y sin signos. Ej.: 5216621234567
    "whatsapp": env("WHATSAPP_NUMBER", ""),
    # Dirección de Casc WebApp (la app en Railway).
    "app_url": env("APP_URL", ""),
    # URL del mapa: en Google Maps > Compartir > Insertar un mapa > copia
    # solo el valor de src="..." del iframe.
    "maps_embed_url": env("MAPS_EMBED_URL", ""),
}

NAV = [
    ("home", "Inicio"),
    ("nosotros", "Quiénes somos"),
    ("servicios", "Servicios"),
    ("galeria", "Galería y ubicación"),
    ("contacto", "Contacto"),
]

# ---------------------------------------------------------------------------
# Servicios (EJEMPLO: confirma que cada uno sea real antes de publicar)
# "icon" es el nombre de un archivo de static/icons (Bootstrap Icons, los mismos
# de Casc WebApp). Para agregar otro, copia su .svg de icons.getbootstrap.com.
# ---------------------------------------------------------------------------
SERVICES = [
    {
        "title": "Cuidado diario",
        "icon": "person-heart",
        "text": "Apoyo con el aseo, el vestido y el desplazamiento dentro de la "
        "residencia, según lo que necesite cada persona.",
    },
    {
        "title": "Medicamentos",
        "icon": "capsule",
        "text": "Los medicamentos de cada residente se preparan en pastilleros "
        "semanales y se registra lo que se administra.",
    },
    {
        "title": "Signos vitales",
        "icon": "heart-pulse",
        "text": "Registramos de forma periódica los signos vitales de cada "
        "residente, para detectar a tiempo cualquier cambio.",
    },
    {
        "title": "Alimentación",
        "icon": "cup-hot",
        "text": "Comidas preparadas en la residencia, ajustadas a las "
        "indicaciones de cada persona.",
    },
    {
        "title": "Actividades y compañía",
        "icon": "people",
        "text": "[Describe aquí las actividades que hacen los residentes: "
        "convivencia, ejercicio, música, manualidades, etc.]",
    },
    {
        "title": "Visitas de la familia",
        "icon": "house-heart",
        "text": "Las familias pueden visitar en horarios definidos y agendar su "
        "visita con anticipación.",
    },
]

# ---------------------------------------------------------------------------
# Quiénes somos (EJEMPLO)
# ---------------------------------------------------------------------------
ABOUT_INTRO = [
    "[Cuenta aquí la historia de la residencia: quién la fundó, desde cuándo "
    "opera y por qué nació.]",
    "[Explica en pocas líneas cómo es el día a día y qué hace diferente a la "
    "residencia.]",
]

VALUES = [
    {
        "title": "Trato cercano",
        "text": "Somos una empresa familiar: conocemos a cada residente y a su "
        "familia por su nombre.",
    },
    {
        "title": "Orden y registro",
        "text": "Lo importante queda anotado: signos vitales, medicamentos, "
        "visitas e insumos, para que nada dependa de la memoria.",
    },
    {
        "title": "Tranquilidad para la familia",
        "text": "Puedes preguntar, visitar y estar al tanto de cómo está tu "
        "familiar.",
    },
]

# ---------------------------------------------------------------------------
# Galería: nombres sugeridos para las fotos que faltan
# ---------------------------------------------------------------------------
GALLERY_SLOTS = [
    "Fachada",
    "Sala de convivencia",
    "Comedor",
    "Habitación",
    "Patio o jardín",
    "Área de actividades",
]

# ---------------------------------------------------------------------------
# Redes sociales
# ---------------------------------------------------------------------------
# Enlaces a los perfiles (variables de entorno o aquí). Los que estén vacíos
# no se muestran.
SOCIAL = {
    "facebook": env("FACEBOOK_URL", ""),
    "instagram": env("INSTAGRAM_URL", ""),
    "tiktok": env("TIKTOK_URL", ""),
    "youtube": env("YOUTUBE_URL", ""),
}

SOCIAL_LABELS = [
    ("facebook", "Facebook"),
    ("instagram", "Instagram"),
    ("tiktok", "TikTok"),
    ("youtube", "YouTube"),
]

# Publicaciones de Instagram para la sección "Novedades" (máximo 6).
# Copia el enlace de cada publicación: https://www.instagram.com/p/XXXXXXX/
# También se pueden poner en la variable INSTAGRAM_POSTS separadas por comas.
SOCIAL_POSTS = [
    url.strip() for url in env("INSTAGRAM_POSTS", "").split(",") if url.strip()
] or [
    # "https://www.instagram.com/p/XXXXXXX/",
]

# ---------------------------------------------------------------------------
# Formulario de contacto
# ---------------------------------------------------------------------------
RELACIONES = [
    "Busco lugar para un familiar",
    "Soy familiar de un residente",
    "Quiero trabajar con ustedes",
    "Tengo otra pregunta",
]
