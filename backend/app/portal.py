"""Portal de candidatos: cuentas propias, separadas del personal."""

import time
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Request, UploadFile
from sqlmodel import Session, col, select

from . import config as cfg
from .models import (
    Bitacora,
    Candidato,
    Clave,
    Correo,
    CuentaCandidato,
    Cv,
    Entrada,
    Nota,
    Telefono,
    Texto,
    Vacante,
    ahora,
)
from .security import (
    HASH_FALSO,
    Cuenta,
    Sesion,
    crear_token_candidato,
    hash_clave,
    validar_clave,
    verificar,
)

router = APIRouter(prefix="/api/portal")

INTENTOS_PORTAL: dict[str, list[float]] = {}
MAX_REGISTROS_IP = 10
CV_MAX = 5 * 1024 * 1024
FINALES = ("contratado", "rechazado")
# El candidato solo ve un estado simplificado, nunca las etapas internas.
PUBLICO = {
    "nuevo": "Recibida",
    "revision": "En proceso",
    "entrevista": "En proceso",
    "tecnica": "En proceso",
    "oferta": "En proceso",
    "contratado": "Finalizada",
    "rechazado": "Finalizada",
}
GENERICO = (
    "No se pudo completar el registro. Si ya tienes un proceso con nosotros, "
    "comunícate con Recursos Humanos."
)


class RegistroIn(Entrada):
    nombre: Texto
    email: Correo
    telefono: Telefono
    clave: Clave
    vacante_id: int
    aviso_privacidad: bool = False


class LoginPortalIn(Entrada):
    email: Correo
    clave: Clave


class PerfilEdit(Entrada):
    nombre: Texto | None = None
    telefono: Telefono | None = None


def _ip(req: Request) -> str:
    return req.headers.get("x-real-ip") or (req.client.host if req.client else "?")


def _limitado(k: str, maximo: int) -> bool:
    t = time.time()
    INTENTOS_PORTAL[k] = [x for x in INTENTOS_PORTAL.get(k, []) if t - x < cfg.BLOQUEO_MIN * 60]
    return len(INTENTOS_PORTAL[k]) >= maximo


def _anotar(k: str) -> None:
    INTENTOS_PORTAL.setdefault(k, []).append(time.time())


def _candidato(s: Session, cu: CuentaCandidato) -> Candidato:
    c = s.get(Candidato, cu.candidato_id)
    if c is None:
        raise HTTPException(401, "Sesión inválida o caducada")
    return c


def _editable(c: Candidato) -> None:
    if c.estado in FINALES:
        raise HTTPException(409, "Tu proceso ya finalizó")


def _ruta_cv(cid: int) -> Path:
    base = (Path(cfg.DB_PATH).parent / "cv").resolve()
    ruta = (base / f"{int(cid)}.pdf").resolve()
    if ruta.parent != base:
        raise HTTPException(400, "Ruta no válida")
    return ruta


def _vista(s: Session, c: Candidato) -> dict[str, Any]:
    v = s.get(Vacante, c.vacante_id)
    return {
        "nombre": c.nombre,
        "email": c.email,
        "telefono": c.telefono,
        "vacante": v.titulo if v else "",
        "estado": PUBLICO.get(c.estado, "En proceso"),
        "tiene_cv": s.get(Cv, c.id) is not None,
        "registrado": c.creado,
    }


@router.get("/vacantes")
def vacantes(s: Sesion) -> list[dict[str, Any]]:
    q = select(Vacante).where(col(Vacante.abierta) == True).order_by(col(Vacante.id))  # noqa: E712
    return [{"id": v.id, "titulo": v.titulo, "area": v.area} for v in s.exec(q).all()]


@router.post("/registro", status_code=201)
def registro(d: RegistroIn, req: Request, s: Sesion) -> dict[str, Any]:
    ip = _ip(req)
    if _limitado(f"reg|{ip}", MAX_REGISTROS_IP):
        raise HTTPException(429, f"Demasiados intentos. Espera {cfg.BLOQUEO_MIN} minutos.")
    _anotar(f"reg|{ip}")
    if not d.aviso_privacidad:
        raise HTTPException(422, "Debes aceptar el aviso de privacidad")
    try:
        validar_clave(d.clave)
    except ValueError as e:
        raise HTTPException(422, str(e)) from None
    v = s.get(Vacante, d.vacante_id)
    if v is None or not v.abierta:
        raise HTTPException(422, "La vacante no existe o está cerrada")
    # Sin verificar el correo, NO se vincula a candidatos existentes.
    existe = s.exec(select(Candidato).where(col(Candidato.email) == d.email)).first()
    cuenta = s.exec(select(CuentaCandidato).where(col(CuentaCandidato.email) == d.email)).first()
    if existe or cuenta:
        raise HTTPException(409, GENERICO)
    c = Candidato(nombre=d.nombre, email=d.email, telefono=d.telefono, vacante_id=v.id or 0)
    s.add(c)
    s.flush()
    cu = CuentaCandidato(email=d.email, clave_hash=hash_clave(d.clave), candidato_id=c.id or 0)
    s.add(cu)
    accion = f"Registro desde el portal: {c.nombre}"
    s.add(Bitacora(usuario="portal", accion=accion, candidato_id=c.id))
    s.commit()
    s.refresh(cu)
    return {"token": crear_token_candidato(cu), "nombre": c.nombre}


@router.post("/login")
def login(d: LoginPortalIn, req: Request, s: Sesion) -> dict[str, Any]:
    k = f"login|{d.email}|{_ip(req)}"
    if _limitado(k, cfg.MAX_INTENTOS):
        raise HTTPException(429, f"Demasiados intentos. Espera {cfg.BLOQUEO_MIN} minutos.")
    cu = s.exec(select(CuentaCandidato).where(col(CuentaCandidato.email) == d.email)).first()
    valido = verificar(d.clave, cu.clave_hash if cu else HASH_FALSO)
    if cu is None or not cu.activo or not valido:
        _anotar(k)
        raise HTTPException(401, "Correo o contraseña incorrectos")
    INTENTOS_PORTAL.pop(k, None)
    c = _candidato(s, cu)
    return {"token": crear_token_candidato(cu), "nombre": c.nombre}


@router.get("/yo")
def yo(cu: Cuenta, s: Sesion) -> dict[str, Any]:
    return _vista(s, _candidato(s, cu))


@router.patch("/yo")
def editar(d: PerfilEdit, cu: Cuenta, s: Sesion) -> dict[str, Any]:
    c = _candidato(s, cu)
    _editable(c)
    for k, v in d.model_dump(exclude_unset=True).items():
        if v is not None:
            setattr(c, k, v)
    c.actualizado = ahora()
    accion = "Datos actualizados por el candidato"
    s.add(Bitacora(usuario=f"candidato:{c.id}", accion=accion, candidato_id=c.id))
    s.commit()
    s.refresh(c)
    return _vista(s, c)


@router.get("/cv/info")
def info_cv(cu: Cuenta, s: Sesion) -> dict[str, Any] | None:
    cv = s.get(Cv, _candidato(s, cu).id)
    return None if cv is None else {"nombre": cv.nombre, "tamano": cv.tamano, "fecha": cv.fecha}


@router.post("/cv", status_code=201)
def subir_cv(archivo: UploadFile, cu: Cuenta, s: Sesion) -> dict[str, Any]:
    c = _candidato(s, cu)
    _editable(c)
    datos = archivo.file.read(CV_MAX + 1)
    if len(datos) > CV_MAX:
        raise HTTPException(413, "El archivo supera los 5 MB")
    if not datos.startswith(b"%PDF-"):
        raise HTTPException(422, "El archivo debe ser un PDF")
    ruta = _ruta_cv(c.id or 0)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix(".tmp")
    tmp.write_bytes(datos)
    tmp.replace(ruta)
    nombre = Path(archivo.filename or "cv.pdf").name[:120]
    cv = s.get(Cv, c.id)
    if cv is None:
        cv = Cv(candidato_id=c.id or 0, nombre=nombre, tamano=len(datos), autor="candidato")
    else:
        cv.nombre, cv.tamano, cv.autor, cv.fecha = nombre, len(datos), "candidato", ahora()
    s.add(cv)
    accion = "CV adjuntado por el candidato"
    s.add(Bitacora(usuario=f"candidato:{c.id}", accion=accion, candidato_id=c.id))
    s.commit()
    return {"nombre": cv.nombre, "tamano": cv.tamano}


class EliminarIn(Entrada):
    clave: Clave


@router.post("/eliminar-cuenta")
def eliminar_cuenta(d: EliminarIn, cu: Cuenta, s: Sesion) -> dict[str, str]:
    """Derecho de cancelación: borra cuenta, candidato, notas, CV y su nombre en la bitácora."""
    c = _candidato(s, cu)
    k = f"del|{cu.id}"
    if _limitado(k, cfg.MAX_INTENTOS):
        raise HTTPException(429, f"Demasiados intentos. Espera {cfg.BLOQUEO_MIN} minutos.")
    if not verificar(d.clave, cu.clave_hash):
        _anotar(k)
        raise HTTPException(403, "Contraseña incorrecta")
    if c.estado in ("oferta", "contratado") or c.oferta_solicitada:
        raise HTTPException(
            409,
            "Tu proceso tiene una oferta. Para eliminar tus datos comunícate con Recursos Humanos.",
        )
    cid, nombre, email = c.id or 0, c.nombre, c.email
    for b in s.exec(select(Bitacora).where(col(Bitacora.candidato_id) == cid)).all():
        b.accion = b.accion.replace(nombre, "[eliminado]").replace(email, "[eliminado]")
        if b.usuario.startswith("candidato:"):
            b.usuario = "candidato:eliminado"
        b.candidato_id = None
        s.add(b)
    cv = s.get(Cv, cid)
    if cv:
        s.delete(cv)
    for n in s.exec(select(Nota).where(col(Nota.candidato_id) == cid)).all():
        s.delete(n)
    s.delete(cu)
    s.flush()
    s.delete(c)
    s.add(Bitacora(usuario="portal", accion="Candidato eliminado a solicitud propia"))
    s.commit()
    _ruta_cv(cid).unlink(missing_ok=True)
    return {"estado": "eliminado"}
