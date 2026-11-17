"""
solicitud.py
Valida el formulario, arma el mensaje de WhatsApp y guarda la solicitud.
"""
import csv
import os
import re
import threading
import time
from datetime import datetime
from urllib.parse import quote

# ──────────────────────────────────────────────────────────────
#  CONFIGURA AQUÍ TU NÚMERO DE WHATSAPP
# ──────────────────────────────────────────────────────────────
# Formato internacional, solo dígitos, sin "+" ni espacios. Ejemplo Nicaragua: "505XXXXXXXX".
# También puedes definirlo como variable de entorno: WHATSAPP_NUMERO=505XXXXXXXX
NUMERO_WHATSAPP = os.environ.get("WHATSAPP_NUMERO", "")

ARCHIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "solicitudes.csv")
MAX_SOLICITUDES, VENTANA_SEG = 5, 3600   # límite por IP: 5 por hora

PERFILES = {
    "oficina": "Ofimática", "estudiante": "Estudiante", "conta": "Contabilidad y finanzas",
    "marketing": "Marketing y redes", "prog": "Programación", "datos": "Ciencia de datos e IA",
    "diseno": "Diseño gráfico", "foto": "Fotografía", "video": "Edición de video",
    "anim": "Animación y 3D", "arq": "Arquitectura y CAD", "ing": "Ingeniería y simulación",
    "musica": "Producción musical", "gaming": "Gaming y streaming"}
NIVELES = {"basico": "Básico", "medio": "Intermedio", "pro": "Profesional"}
CPU = {3: "Básico", 5: "Medio", 7: "Alto", 9: "Estación de trabajo"}
GPU = {0: "Integrada", 3: "Básica", 5: "Media", 7: "Alta", 9: "Extrema"}
RAM = (8, 16, 32, 64)
SSD = (256, 512, 1000, 2000)
MARCAS = ("Apple", "Dell", "HP", "Lenovo", "ASUS", "Acer", "MSI", "Samsung", "Microsoft", "Razer", "Gigabyte", "LG")
PRIORIDADES = {
    "bat": "Batería", "scr": "Pantalla", "por": "Portabilidad", "erg": "Ergonomía", "sil": "Silencio",
    "upg": "Ampliable", "prt": "Conectividad", "dur": "Resistencia", "cam": "Cámara y audio", "gar": "Garantía"}
FORMATOS = {"laptop": "Laptop", "torre": "Torre", "mini": "Mini PC", "cualquiera": "Cualquier formato"}

_lock = threading.Lock()
_intentos: dict[str, list[float]] = {}


# ──────────────────────────────────────────────────────────────
#  Validación
# ──────────────────────────────────────────────────────────────
def _texto(v, maximo: int, saltos: bool = False) -> str:
    patron = r"[\x00-\x09\x0b-\x1f\x7f]" if saltos else r"[\x00-\x1f\x7f]"
    return re.sub(patron, " ", str(v or "")).strip()[:maximo]


def _cercano(v, opciones, defecto):
    try:
        v = int(v)
    except (TypeError, ValueError):
        return defecto
    return min(opciones, key=lambda o: abs(o - v))


def validar(d: dict) -> tuple[dict, dict]:
    """Devuelve (datos_limpios, errores). Nunca confía en lo que manda el navegador."""
    e: dict[str, str] = {}
    nombre, apellido = _texto(d.get("nombre"), 60), _texto(d.get("apellido"), 60)
    correo, telefono = _texto(d.get("correo"), 100), re.sub(r"[^\d+\-() ]", "", _texto(d.get("telefono"), 30))
    notas = _texto(d.get("notas"), 500, saltos=True)

    if not nombre:
        e["nombre"] = "Escribe tu nombre."
    if not apellido:
        e["apellido"] = "Escribe tu apellido."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", correo):
        e["correo"] = "Escribe un correo válido."
    if not 7 <= len(re.sub(r"\D", "", telefono)) <= 15:
        e["telefono"] = "Teléfono no válido (7 a 15 dígitos)."
    if d.get("acepto") is not True:
        e["acepto"] = "Necesitamos tu autorización para contactarte."
    if d.get("perfil") not in PERFILES:
        e["general"] = "Falta elegir tu actividad. Vuelve al paso 1."

    try:
        presupuesto = max(100, min(20000, int(d.get("presupuesto", 1500))))
    except (TypeError, ValueError):
        presupuesto = 1500

    limpio = {
        "nombre": nombre, "apellido": apellido, "correo": correo, "telefono": telefono, "notas": notas,
        "perfil": d.get("perfil"), "nivel": d.get("nivel") if d.get("nivel") in NIVELES else "medio",
        "cpu": _cercano(d.get("cpu"), tuple(CPU), 5), "gpu": _cercano(d.get("gpu"), tuple(GPU), 0),
        "ram": _cercano(d.get("ram"), RAM, 16), "ssd": _cercano(d.get("ssd"), SSD, 512),
        "marcas": [m for m in (d.get("marcas") or []) if m in MARCAS][:len(MARCAS)],
        "prioridades": [k for k in (d.get("prioridades") or []) if k in PRIORIDADES][:3],
        "formato": d.get("formato") if d.get("formato") in FORMATOS else "cualquiera",
        "presupuesto": presupuesto}
    return limpio, e


# ──────────────────────────────────────────────────────────────
#  Mensaje de WhatsApp
# ──────────────────────────────────────────────────────────────
def construir_mensaje(c: dict) -> str:
    ssd = f"{c['ssd'] // 1000} TB" if c["ssd"] >= 1000 else f"{c['ssd']} GB"
    lineas = [
        "*Nueva solicitud de PC a medida*", "",
        "*Cliente*",
        f"Nombre: {c['nombre']} {c['apellido']}",
        f"Correo: {c['correo']}",
        f"Teléfono: {c['telefono']}", "",
        "*Perfil*",
        f"Actividad: {PERFILES[c['perfil']]}",
        f"Nivel: {NIVELES[c['nivel']]}", "",
        "*Especificaciones*",
        f"Procesador: {CPU[c['cpu']]}",
        f"Tarjeta gráfica: {GPU[c['gpu']]}",
        f"Memoria RAM: {c['ram']} GB",
        f"Almacenamiento: {ssd} SSD", "",
        "*Preferencias*",
        f"Marcas: {', '.join(c['marcas']) or 'Sin preferencia'}",
        f"Prioridades: {', '.join(PRIORIDADES[k] for k in c['prioridades']) or 'Ninguna'}",
        f"Formato: {FORMATOS[c['formato']]}",
        f"Presupuesto: hasta ${c['presupuesto']:,}"]
    if c["notas"]:
        lineas += ["", "*Notas*", c["notas"]]
    return "\n".join(lineas)


def enlace_whatsapp(mensaje: str) -> str:
    """Enlace wa.me con el mensaje ya escrito. Vacío si aún no configuraste tu número."""
    numero = re.sub(r"\D", "", NUMERO_WHATSAPP)
    return f"https://wa.me/{numero}?text={quote(mensaje)}" if numero else ""


# ──────────────────────────────────────────────────────────────
#  Registro y límite de uso
# ──────────────────────────────────────────────────────────────
def _seguro_csv(v) -> str:
    v = str(v)
    return "'" + v if v and v[0] in "=+-@\t\r" else v  # evita fórmulas al abrir en Excel


def guardar(c: dict, mensaje: str) -> None:
    nuevo = not os.path.exists(ARCHIVO)
    with _lock, open(ARCHIVO, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["fecha", "nombre", "apellido", "correo", "telefono", "mensaje"])
        w.writerow([_seguro_csv(x) for x in (datetime.now().isoformat(timespec="seconds"),
                    c["nombre"], c["apellido"], c["correo"], c["telefono"], mensaje)])


def _excede_limite(ip: str) -> bool:
    ahora = time.time()
    with _lock:
        recientes = [t for t in _intentos.get(ip, []) if ahora - t < VENTANA_SEG]
        recientes.append(ahora)
        _intentos[ip] = recientes
    return len(recientes) > MAX_SOLICITUDES


def procesar(datos: dict, ip: str) -> tuple[int, dict]:
    """Devuelve (código_http, respuesta_json)."""
    if datos.get("web"):                       # campo trampa: solo lo llenan los bots
        return 200, {"mensaje": "", "whatsapp_url": ""}
    if _excede_limite(ip):
        return 429, {"errores": {"general": "Demasiadas solicitudes. Intenta de nuevo más tarde."}}
    limpio, errores = validar(datos)
    if errores:
        return 422, {"errores": errores}
    mensaje = construir_mensaje(limpio)
    guardar(limpio, mensaje)
    return 200, {"mensaje": mensaje, "whatsapp_url": enlace_whatsapp(mensaje)}