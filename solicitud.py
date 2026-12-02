"""
solicitud.py

Responsabilidades:
- Validar los datos recibidos.
- Limpiar la información.
- Construir el mensaje de WhatsApp.
- Generar el enlace wa.me.
- Guardar las solicitudes en CSV.
- Controlar la cantidad de solicitudes por IP.
"""

import csv
import os
import re
import threading
import time

from datetime import datetime
from urllib.parse import quote

from dotenv import load_dotenv


# --------------------------------------------------
# Configuración
# --------------------------------------------------

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
ARCHIVO = os.path.join(DATA_DIR, "solicitudes.csv")

# Número internacional sin + ni espacios.
# Ejemplo Nicaragua: 505XXXXXXXX
NUMERO_WHATSAPP = os.getenv("WHATSAPP_NUMERO", "").strip()

# Límite: 5 solicitudes por IP cada hora.
MAX_SOLICITUDES = 5
VENTANA_SEG = 3600

_lock = threading.Lock()
_intentos = {}


# --------------------------------------------------
# Opciones permitidas
# --------------------------------------------------

PERFILES = {
    "oficina": "Ofimática",
    "estudiante": "Estudiante",
    "conta": "Contabilidad y finanzas",
    "marketing": "Marketing y redes",
    "prog": "Programación",
    "datos": "Ciencia de datos e IA",
    "diseno": "Diseño gráfico",
    "foto": "Fotografía",
    "video": "Edición de video",
    "anim": "Animación y 3D",
    "arq": "Arquitectura y CAD",
    "ing": "Ingeniería y simulación",
    "musica": "Producción musical",
    "gaming": "Gaming y streaming"
}

NIVELES = {
    "basico": "Básico",
    "medio": "Intermedio",
    "pro": "Profesional"
}

CPU = {
    3: "Básico",
    5: "Medio",
    7: "Alto",
    9: "Estación de trabajo"
}

GPU = {
    0: "Integrada",
    3: "Básica",
    5: "Media",
    7: "Alta",
    9: "Extrema"
}

RAM = (8, 16, 32, 64)
SSD = (256, 512, 1000, 2000)

MARCAS = (
    "Apple",
    "Dell",
    "HP",
    "Lenovo",
    "ASUS",
    "Acer",
    "MSI",
    "Samsung",
    "Microsoft",
    "Razer",
    "Gigabyte",
    "LG"
)

PRIORIDADES = {
    "bat": "Batería",
    "scr": "Pantalla",
    "por": "Portabilidad",
    "erg": "Ergonomía",
    "sil": "Silencio",
    "upg": "Ampliable",
    "prt": "Conectividad",
    "dur": "Resistencia",
    "cam": "Cámara y audio",
    "gar": "Garantía"
}

FORMATOS = {
    "laptop": "Laptop",
    "torre": "Torre",
    "mini": "Mini PC",
    "cualquiera": "Cualquier formato"
}


# --------------------------------------------------
# Utilidades
# --------------------------------------------------

def _texto(valor, maximo, saltos=False):
    """
    Limpia caracteres de control y limita la longitud.

    saltos=True permite conservar saltos de línea
    y tabulaciones en las notas.
    """

    patron = (
        r"[\x00-\x09\x0b-\x1f\x7f]"
        if saltos
        else r"[\x00-\x1f\x7f]"
    )

    return re.sub(
        patron,
        " ",
        str(valor or "")
    ).strip()[:maximo]


def _cercano(valor, opciones, defecto):
    """
    Ajusta un valor numérico a la opción permitida
    más cercana.
    """

    try:
        valor = int(valor)
    except (TypeError, ValueError):
        return defecto

    return min(
        opciones,
        key=lambda opcion: abs(opcion - valor)
    )


def _lista_segura(valor):
    """
    Evita procesar strings u otros tipos como listas.
    """

    return valor if isinstance(valor, list) else []


# --------------------------------------------------
# Validación
# --------------------------------------------------

def validar(datos):
    """
    Devuelve:
        (datos_limpios, errores)

    No se confía en los valores enviados por JavaScript.
    """

    errores = {}

    nombre = _texto(datos.get("nombre"), 60)
    apellido = _texto(datos.get("apellido"), 60)
    correo = _texto(datos.get("correo"), 100)

    telefono = re.sub(
        r"[^\d+\-() ]",
        "",
        _texto(datos.get("telefono"), 30)
    )

    notas = _texto(
        datos.get("notas"),
        500,
        saltos=True
    )

    # Datos personales
    if not nombre:
        errores["nombre"] = "Escribe tu nombre."

    if not apellido:
        errores["apellido"] = "Escribe tu apellido."

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        correo
    ):
        errores["correo"] = "Escribe un correo válido."

    digitos_telefono = re.sub(r"\D", "", telefono)

    if not 7 <= len(digitos_telefono) <= 15:
        errores["telefono"] = (
            "Teléfono no válido (7 a 15 dígitos)."
        )

    if datos.get("acepto") is not True:
        errores["acepto"] = (
            "Necesitamos tu autorización para contactarte."
        )

    # Actividad
    perfil = datos.get("perfil")

    if perfil not in PERFILES:
        errores["general"] = (
            "Falta elegir tu actividad. Vuelve al paso 1."
        )

    # Presupuesto
    try:
        presupuesto = int(datos.get("presupuesto", 1500))
        presupuesto = max(100, min(20000, presupuesto))
    except (TypeError, ValueError):
        presupuesto = 1500

    # Listas recibidas desde el navegador
    marcas_recibidas = _lista_segura(datos.get("marcas"))
    prioridades_recibidas = _lista_segura(
        datos.get("prioridades")
    )

    marcas = [
        marca
        for marca in marcas_recibidas
        if isinstance(marca, str) and marca in MARCAS
    ][:len(MARCAS)]

    prioridades = [
        prioridad
        for prioridad in prioridades_recibidas
        if isinstance(prioridad, str)
        and prioridad in PRIORIDADES
    ][:3]

    # Información validada
    limpio = {
        "nombre": nombre,
        "apellido": apellido,
        "correo": correo,
        "telefono": telefono,
        "notas": notas,

        "perfil": perfil,
        "nivel": (
            datos.get("nivel")
            if datos.get("nivel") in NIVELES
            else "medio"
        ),

        "cpu": _cercano(datos.get("cpu"), tuple(CPU), 5),
        "gpu": _cercano(datos.get("gpu"), tuple(GPU), 0),

        "ram": _cercano(datos.get("ram"), RAM, 16),
        "ssd": _cercano(datos.get("ssd"), SSD, 512),

        "marcas": marcas,
        "prioridades": prioridades,

        "formato": (
            datos.get("formato")
            if datos.get("formato") in FORMATOS
            else "cualquiera"
        ),

        "presupuesto": presupuesto
    }

    return limpio, errores


# --------------------------------------------------
# Mensaje de WhatsApp
# --------------------------------------------------

def construir_mensaje(datos):
    """
    Construye el mensaje que recibirá el negocio
    cuando el cliente abra WhatsApp.
    """

    ssd = (
        f"{datos['ssd'] // 1000} TB"
        if datos["ssd"] >= 1000
        else f"{datos['ssd']} GB"
    )

    lineas = [
        "*Nueva solicitud de PC a medida*",
        "",
        "*Cliente*",
        f"Nombre: {datos['nombre']} {datos['apellido']}",
        f"Correo: {datos['correo']}",
        f"Teléfono: {datos['telefono']}",
        "",
        "*Perfil*",
        f"Actividad: {PERFILES[datos['perfil']]}",
        f"Nivel: {NIVELES[datos['nivel']]}",
        "",
        "*Especificaciones*",
        f"Procesador: {CPU[datos['cpu']]}",
        f"Tarjeta gráfica: {GPU[datos['gpu']]}",
        f"Memoria RAM: {datos['ram']} GB",
        f"Almacenamiento: {ssd} SSD",
        "",
        "*Preferencias*",
        f"Marcas: {', '.join(datos['marcas']) or 'Sin preferencia'}",
        (
            "Prioridades: "
            + (
                ", ".join(
                    PRIORIDADES[k]
                    for k in datos["prioridades"]
                )
                or "Ninguna"
            )
        ),
        f"Formato: {FORMATOS[datos['formato']]}",
        f"Presupuesto: hasta ${datos['presupuesto']:,}"
    ]

    if datos["notas"]:
        lineas.extend([
            "",
            "*Notas*",
            datos["notas"]
        ])

    return "\n".join(lineas)


def enlace_whatsapp(mensaje):
    """
    Genera un enlace wa.me con el mensaje precargado.

    El usuario deberá pulsar Enviar dentro de WhatsApp.
    """

    numero = re.sub(r"\D", "", NUMERO_WHATSAPP)

    if not numero:
        return ""

    # Evita generar enlaces con números mal configurados.
    if not 7 <= len(numero) <= 15:
        return ""

    return (
        f"https://wa.me/{numero}"
        f"?text={quote(mensaje)}"
    )


# --------------------------------------------------
# Almacenamiento CSV
# --------------------------------------------------

def _seguro_csv(valor):
    """
    Evita que valores ingresados por usuarios
    se interpreten como fórmulas al abrir el CSV.
    """

    valor = str(valor)

    if valor and valor[0] in "=+-@\t\r":
        return "'" + valor

    return valor


def guardar(datos, mensaje):
    """
    Guarda la solicitud en data/solicitudes.csv.
    """

    os.makedirs(DATA_DIR, exist_ok=True)

    nuevo = not os.path.exists(ARCHIVO)

    with _lock:
        with open(
            ARCHIVO,
            "a",
            newline="",
            encoding="utf-8"
        ) as archivo:

            escritor = csv.writer(archivo)

            if nuevo:
                escritor.writerow([
                    "fecha",
                    "nombre",
                    "apellido",
                    "correo",
                    "telefono",
                    "mensaje"
                ])

            escritor.writerow([
                _seguro_csv(
                    datetime.now().astimezone().isoformat(
                        timespec="seconds"
                    )
                ),
                _seguro_csv(datos["nombre"]),
                _seguro_csv(datos["apellido"]),
                _seguro_csv(datos["correo"]),
                _seguro_csv(datos["telefono"]),
                _seguro_csv(mensaje)
            ])


# --------------------------------------------------
# Control de solicitudes
# --------------------------------------------------

def _excede_limite(ip):
    """
    Permite un máximo de 5 solicitudes por IP
    durante una ventana de 60 minutos.
    """

    ahora = time.time()

    with _lock:
        recientes = [
            intento
            for intento in _intentos.get(ip, [])
            if ahora - intento < VENTANA_SEG
        ]

        recientes.append(ahora)
        _intentos[ip] = recientes

    return len(recientes) > MAX_SOLICITUDES


# --------------------------------------------------
# Procesamiento principal
# --------------------------------------------------

def procesar(datos, ip):
    """
    Punto de entrada utilizado por app.py.

    Devuelve:
        (código HTTP, respuesta JSON)
    """

    # Honeypot: campo oculto que no debe completar
    # un usuario real.
    if datos.get("web"):
        return 200, {
            "mensaje": "",
            "whatsapp_url": ""
        }

    # Control de frecuencia
    if _excede_limite(ip):
        return 429, {
            "errores": {
                "general": (
                    "Demasiadas solicitudes. "
                    "Intenta de nuevo más tarde."
                )
            }
        }

    # Validación
    limpio, errores = validar(datos)

    if errores:
        return 422, {
            "errores": errores
        }

    # Construcción del mensaje
    mensaje = construir_mensaje(limpio)

    # Guardado
    guardar(limpio, mensaje)

    # Respuesta
    return 200, {
        "mensaje": mensaje,
        "whatsapp_url": enlace_whatsapp(mensaje)
    }