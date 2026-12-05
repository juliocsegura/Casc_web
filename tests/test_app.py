import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app as site  # noqa: E402
import content  # noqa: E402


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setitem(content.SITE, "whatsapp", "")
    monkeypatch.setitem(content.SITE, "phone", "")
    monkeypatch.setitem(content.SITE, "app_url", "")
    site.app.config["TESTING"] = True
    return site.app.test_client()


@pytest.mark.parametrize(
    "path", ["/", "/nosotros", "/servicios", "/galeria", "/contacto", "/acceso"]
)
def test_pages_load(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert "Content-Security-Policy" in response.headers


def test_healthz_and_404(client):
    assert client.get("/healthz").data == b"ok"
    assert client.get("/no-existe").status_code == 404


def test_contact_form_validates(client):
    response = client.post("/contacto", data={"nombre": "", "mensaje": ""})
    assert response.status_code == 200
    assert "Revisa los campos marcados" in response.get_data(as_text=True)


def test_contact_form_redirects_to_whatsapp(client, monkeypatch):
    monkeypatch.setitem(content.SITE, "whatsapp", "5216621234567")
    response = client.post(
        "/contacto",
        data={
            "nombre": "Ana",
            "relacion": content.RELACIONES[0],
            "mensaje": "¿Tienen lugar?",
        },
    )
    assert response.status_code == 302
    assert response.headers["Location"].startswith("https://wa.me/5216621234567?text=")


def test_phone_helpers():
    assert site.format_phone("5216621234567") == "+52 662 123 4567"
    assert site.format_phone("6621234567") == "662 123 4567"
    assert site.tel_href("5216621234567") == "tel:+526621234567"
    assert site.tel_href("6621234567") == "tel:+526621234567"


def test_url_helpers():
    assert site.normalize_url("casc.up.railway.app") == "https://casc.up.railway.app"
    assert site.normalize_url("") == ""
    iframe = '<iframe src="https://www.google.com/maps/embed?pb=1&amp;x=2"></iframe>'
    assert site.maps_embed(iframe) == "https://www.google.com/maps/embed?pb=1&x=2"
    assert site.maps_embed("https://ejemplo.com/mapa") == ""


def test_social_helpers():
    assert (
        site.instagram_embed("https://www.instagram.com/p/ABC123/?igsh=x")
        == "https://www.instagram.com/p/ABC123/embed/"
    )
    assert site.instagram_embed("https://ejemplo.com") is None
    assert site.facebook_timeline("https://www.facebook.com/casc").startswith(
        "https://www.facebook.com/plugins/page.php?href=https%3A%2F%2Fwww.facebook.com%2Fcasc"
    )
    assert site.facebook_timeline("https://ejemplo.com") is None


def test_icon_helper():
    svg = site.icon("whatsapp", 20)
    assert svg.startswith('<svg class="icon"') and 'aria-hidden="true"' in svg
    assert 'width="20"' in svg
    assert site.icon("no-existe") == ""
    assert site.icon("../app") == ""


def test_every_service_icon_exists():
    for service in content.SERVICES:
        assert site.icon(service["icon"]), service["title"]
