from fastapi.testclient import TestClient


def test_borrar_candidato_no_deja_datos_personales_en_la_bitacora(c: TestClient) -> None:
    r = c.post("/api/login", json={"usuario": "admin", "clave": "ClaveAdmin123"})
    h = {"Authorization": f"Bearer {r.json()['token']}"}
    vid = c.post("/api/vacantes", headers=h, json={"titulo": "Dev"}).json()["id"]
    cand = c.post(
        "/api/candidatos",
        headers=h,
        json={
            "nombre": "Zulema Quintanilla",
            "email": "zulema@ejemplo.mx",
            "telefono": "5512345678",
            "vacante_id": vid,
            "aviso_privacidad": True,
        },
    ).json()
    assert c.delete(f"/api/candidatos/{cand['id']}", headers=h).status_code == 204
    bitacora = str(c.get("/api/bitacora?limite=1000", headers=h).json())
    assert "Zulema" not in bitacora
    assert "zulema@ejemplo.mx" not in bitacora
