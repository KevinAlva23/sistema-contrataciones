from fastapi.testclient import TestClient

PDF = b"%PDF-1.4\n%%EOF"


def admin(c: TestClient) -> dict[str, str]:
    r = c.post("/api/login", json={"usuario": "admin", "clave": "ClaveAdmin123"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


def vacante(c: TestClient) -> int:
    return c.post("/api/vacantes", headers=admin(c), json={"titulo": "Dev"}).json()["id"]


def registrar(c: TestClient, vid: int, email: str = "luis@ejemplo.mx", **extra: object):
    cuerpo = {
        "nombre": "Luis Pérez",
        "email": email,
        "telefono": "5512345678",
        "clave": "ClaveLuis123",
        "vacante_id": vid,
        "aviso_privacidad": True,
        **extra,
    }
    return c.post("/api/portal/registro", json=cuerpo)


def cab(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_registro_y_estado_simplificado(c: TestClient) -> None:
    vid = vacante(c)
    r = registrar(c, vid)
    assert r.status_code == 201, r.text
    yo = c.get("/api/portal/yo", headers=cab(r.json()["token"])).json()
    assert yo["estado"] == "Recibida" and yo["vacante"] == "Dev"
    for oculto in ("evaluacion", "notas", "salario", "motivo_rechazo", "oferta_aprobada"):
        assert oculto not in yo
    lista = c.get("/api/candidatos", headers=admin(c)).json()
    assert [x["email"] for x in lista] == ["luis@ejemplo.mx"]


def test_token_de_candidato_no_entra_a_rutas_del_personal(c: TestClient) -> None:
    vid = vacante(c)
    h = cab(registrar(c, vid).json()["token"])
    for ruta in ("/api/candidatos", "/api/yo", "/api/vacantes", "/api/usuarios", "/api/bitacora"):
        assert c.get(ruta, headers=h).status_code == 401, ruta


def test_token_del_personal_no_entra_al_portal(c: TestClient) -> None:
    assert c.get("/api/portal/yo", headers=admin(c)).status_code == 401


def test_correo_existente_no_se_vincula(c: TestClient) -> None:
    h = admin(c)
    vid = vacante(c)
    c.post(
        "/api/candidatos",
        headers=h,
        json={
            "nombre": "Ana",
            "email": "ana@ejemplo.mx",
            "telefono": "5512345678",
            "vacante_id": vid,
            "aviso_privacidad": True,
        },
    )
    r = registrar(c, vid, email="ana@ejemplo.mx")
    assert r.status_code == 409 and "token" not in r.text


def test_validaciones_de_registro(c: TestClient) -> None:
    vid = vacante(c)
    assert registrar(c, vid, aviso_privacidad=False).status_code == 422
    assert registrar(c, vid, clave="debil").status_code == 422
    assert registrar(c, 999).status_code == 422
    assert registrar(c, vid, telefono="123").status_code == 422
    assert registrar(c, vid).status_code == 201
    assert registrar(c, vid).status_code == 409


def test_login_y_bloqueo(c: TestClient) -> None:
    registrar(c, vacante(c))
    ok = {"email": "luis@ejemplo.mx", "clave": "ClaveLuis123"}
    assert c.post("/api/portal/login", json=ok).status_code == 200
    for _ in range(5):
        r = c.post("/api/portal/login", json={**ok, "clave": "Mala12345x"})
        assert r.status_code == 401
    assert c.post("/api/portal/login", json=ok).status_code == 429


def test_editar_perfil(c: TestClient) -> None:
    h = cab(registrar(c, vacante(c)).json()["token"])
    r = c.patch("/api/portal/yo", headers=h, json={"telefono": "5598765432"})
    assert r.status_code == 200 and r.json()["telefono"] == "5598765432"
    assert c.patch("/api/portal/yo", headers=h, json={"telefono": "12"}).status_code == 422


def test_cv_del_candidato(c: TestClient) -> None:
    h = cab(registrar(c, vacante(c)).json()["token"])
    assert c.get("/api/portal/cv/info", headers=h).json() is None
    malo = c.post("/api/portal/cv", headers=h, files={"archivo": ("x.pdf", b"no soy pdf")})
    assert malo.status_code == 422
    ok = c.post("/api/portal/cv", headers=h, files={"archivo": ("cv.pdf", PDF)})
    assert ok.status_code == 201
    assert c.get("/api/portal/cv/info", headers=h).json()["nombre"] == "cv.pdf"
    assert c.get("/api/portal/yo", headers=h).json()["tiene_cv"] is True


def test_proceso_finalizado_no_se_edita(c: TestClient) -> None:
    h = cab(registrar(c, vacante(c)).json()["token"])
    cid = c.get("/api/candidatos", headers=admin(c)).json()[0]["id"]
    r = c.post(
        f"/api/candidatos/{cid}/avanzar",
        headers=admin(c),
        json={"estado": "rechazado", "motivo": "Otro"},
    )
    assert r.status_code == 200, r.text
    assert c.get("/api/portal/yo", headers=h).json()["estado"] == "Finalizada"
    assert c.patch("/api/portal/yo", headers=h, json={"nombre": "Otro"}).status_code == 409


def test_borrar_candidato_borra_su_cuenta(c: TestClient) -> None:
    h = cab(registrar(c, vacante(c)).json()["token"])
    cid = c.get("/api/candidatos", headers=admin(c)).json()[0]["id"]
    assert c.delete(f"/api/candidatos/{cid}", headers=admin(c)).status_code == 204
    assert c.get("/api/portal/yo", headers=h).status_code == 401


def test_eliminar_cuenta_borra_todo(c: TestClient) -> None:
    from app.portal import _ruta_cv

    h = cab(registrar(c, vacante(c)).json()["token"])
    c.post("/api/portal/cv", headers=h, files={"archivo": ("cv.pdf", PDF)})
    cid = c.get("/api/candidatos", headers=admin(c)).json()[0]["id"]
    assert _ruta_cv(cid).exists()
    r = c.post("/api/portal/eliminar-cuenta", headers=h, json={"clave": "ClaveLuis123"})
    assert r.status_code == 200, r.text
    assert not _ruta_cv(cid).exists()
    assert c.get("/api/candidatos", headers=admin(c)).json() == []
    assert c.get("/api/portal/yo", headers=h).status_code == 401
    login = {"email": "luis@ejemplo.mx", "clave": "ClaveLuis123"}
    assert c.post("/api/portal/login", json=login).status_code == 401
    bit = c.get("/api/bitacora", headers=admin(c)).json()
    assert not any("Luis" in b["accion"] or "luis@" in b["accion"] for b in bit)
    assert any("eliminado a solicitud propia" in b["accion"] for b in bit)


def test_eliminar_cuenta_exige_contrasena(c: TestClient) -> None:
    h = cab(registrar(c, vacante(c)).json()["token"])
    r = c.post("/api/portal/eliminar-cuenta", headers=h, json={"clave": "Mala12345x"})
    assert r.status_code == 403
    assert c.get("/api/portal/yo", headers=h).status_code == 200


def test_eliminar_cuenta_bloqueada_con_oferta(c: TestClient) -> None:
    h = cab(registrar(c, vacante(c)).json()["token"])
    cid = c.get("/api/candidatos", headers=admin(c)).json()[0]["id"]
    for estado in ("revision", "entrevista", "tecnica", "oferta"):
        r = c.post(f"/api/candidatos/{cid}/avanzar", headers=admin(c), json={"estado": estado})
        assert r.status_code == 200, r.text
    r = c.post("/api/portal/eliminar-cuenta", headers=h, json={"clave": "ClaveLuis123"})
    assert r.status_code == 409
    assert c.get("/api/portal/yo", headers=h).status_code == 200
