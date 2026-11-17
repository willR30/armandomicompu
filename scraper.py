"""
scraper.py
Recolecta equipos de las URLs que tú definas en URLS y los normaliza a un
formato común: cpu/gpu en escala 1-10, ram y ssd en GB, precio en USD.
"""
import json
import logging
import re
import threading
import time
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

log = logging.getLogger("scraper")

# ──────────────────────────────────────────────────────────────
#  CONFIGURACIÓN: aquí agregas tus páginas
# ──────────────────────────────────────────────────────────────
# Función para leer las URLs desde el archivo de texto
def cargar_urls(nombre_archivo: str) -> list[str]:
    try:
        with open(nombre_archivo, "r", encoding="utf-8") as archivo:
            # Lee cada línea, elimina espacios/saltos de línea y descarta líneas vacías o comentarios (#)
            return [
                linea.strip()
                for linea in archivo
                if linea.strip() and not linea.strip().startswith("#")
            ]
    except FileNotFoundError:
        print(f"Advertencia: No se encontró el archivo '{nombre_archivo}'. Usando lista vacía.")
        return []

# La variable URLS toma los valores del archivo
URLS: list[str] = cargar_urls("urls-sites.txt")

# Solo si una página NO trae datos estructurados (JSON-LD), define aquí los
# selectores CSS de ese dominio (sin "www."). Si trae JSON-LD, no hace falta.
SELECTORES: dict[str, dict[str, str]] = {
    # "tienda-ejemplo.com": {
    #     "item": ".product-card",     # contenedor de cada producto
    #     "nombre": ".product-title",
    #     "precio": ".price",
    #     "enlace": "a",               # opcional, por defecto "a"
    # },
}

# Conversión a USD para precios en JSON-LD (moneda -> factor). Agrega las que uses.
TASAS_A_USD: dict[str, float] = {"USD": 1.0}

USER_AGENT = "ArmatuPCBot/0.1 (+contacto: tu-correo@ejemplo.com)"  # ← pon tu contacto real
PAUSA_SEGUNDOS = 2.0      # espera entre peticiones para no sobrecargar al sitio
TIMEOUT = 15
CACHE_SEGUNDOS = 3600     # no vuelve a descargar las páginas antes de 1 hora

MARCAS = ["Apple", "Dell", "HP", "Lenovo", "ASUS", "Acer", "MSI", "Samsung",
          "Microsoft", "Razer", "Gigabyte", "LG"]

# Reglas para convertir texto en un puntaje 1-10 (gana el mayor que coincida).
CPU_REGLAS = [
    (r"\bm[1-4]\s*(?:max|ultra)", 9), (r"\bm[1-4]\s*pro", 8), (r"\bm[1-4]\b", 7),
    (r"\bi9\b|ryzen\s*9|ultra\s*9", 9), (r"\bi7\b|ryzen\s*7|ultra\s*7", 7),
    (r"\bi5\b|ryzen\s*5|ultra\s*5", 5), (r"\bi3\b|ryzen\s*3|ultra\s*3", 3),
    (r"celeron|pentium|athlon", 2),
]
GPU_REGLAS = [
    (r"rtx\s*(?:4090|5090|4080|5080)", 9), (r"\bm[1-4]\s*(?:max|ultra)", 9),
    (r"rtx\s*(?:4070|5070|3080|3070)", 7), (r"\bm[1-4]\s*pro", 7),
    (r"rtx\s*(?:4060|5060|3060)", 6), (r"rx\s*7[6-9]\d\d", 6),
    (r"rtx\s*4050", 5), (r"radeon\s*rx", 5),
    (r"rtx\s*(?:3050|2050)", 4), (r"\bm[1-4]\b", 4), (r"gtx\s*16\d\d", 3),
]

_lock = threading.Lock()
_cache: dict = {"t": 0.0, "data": []}
_robots: dict[str, RobotFileParser] = {}


# ──────────────────────────────────────────────────────────────
#  Descarga respetuosa
# ──────────────────────────────────────────────────────────────
def permitido(url: str) -> bool:
    """Revisa robots.txt. Si no se puede leer, se asume NO permitido (conservador)."""
    p = urlparse(url)
    origen = f"{p.scheme}://{p.netloc}"
    rp = _robots.get(origen)
    if rp is None:
        rp = RobotFileParser()
        try:
            r = requests.get(origen + "/robots.txt", headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
            if r.status_code == 200:
                rp.parse(r.text.splitlines())
            elif r.status_code in (401, 403):
                rp.disallow_all = True
            else:                      # 404 u otros: el sitio no declara restricciones
                rp.parse([])
        except requests.RequestException:
            rp.disallow_all = True
        _robots[origen] = rp
    return rp.can_fetch(USER_AGENT, url)


def descargar(url: str) -> str | None:
    if not permitido(url):
        log.warning("robots.txt no permite %s", url)
        return None
    try:
        r = requests.get(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "es,en;q=0.8"}, timeout=TIMEOUT)
        r.raise_for_status()
        return r.text
    except requests.RequestException as e:
        log.warning("Error descargando %s: %s", url, e)
        return None
    finally:
        time.sleep(PAUSA_SEGUNDOS)


# ──────────────────────────────────────────────────────────────
#  Extracción
# ──────────────────────────────────────────────────────────────
def limpiar_precio(v) -> float | None:
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = re.sub(r"[^\d.,]", "", str(v))
    if not s:
        return None
    if "," in s and "." in s:
        dec = "," if s.rfind(",") > s.rfind(".") else "."
        s = s.replace("." if dec == "," else ",", "").replace(dec, ".")
    elif "," in s:
        s = s.replace(",", ".") if re.search(r",\d{1,2}$", s) else s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def _productos_json(nodo, salida: list) -> None:
    if isinstance(nodo, list):
        for n in nodo:
            _productos_json(n, salida)
    elif isinstance(nodo, dict):
        tipo = nodo.get("@type")
        if "Product" in (tipo if isinstance(tipo, list) else [tipo]):
            salida.append(nodo)
        for v in nodo.values():
            if isinstance(v, (list, dict)):
                _productos_json(v, salida)


def extraer_jsonld(soup: BeautifulSoup, base: str) -> list[dict]:
    """Muchas tiendas publican datos schema.org/Product: es lo más estable."""
    out = []
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(s.string or "")
        except ValueError:
            continue
        nodos: list = []
        _productos_json(data, nodos)
        for n in nodos:
            oferta = n.get("offers") or {}
            if isinstance(oferta, list):
                oferta = oferta[0] if oferta else {}
            tasa = TASAS_A_USD.get(oferta.get("priceCurrency", "USD"))
            precio = limpiar_precio(oferta.get("price") or oferta.get("lowPrice"))
            if tasa is None or precio is None:
                continue
            marca = n.get("brand")
            marca = marca.get("name") if isinstance(marca, dict) else marca
            out.append({"nombre": n.get("name") or "", "descripcion": n.get("description") or "",
                        "precio": round(precio * tasa, 2), "marca": marca,
                        "url": urljoin(base, n.get("url") or base)})
    return out


def extraer_css(soup: BeautifulSoup, dominio: str, base: str) -> list[dict]:
    sel = SELECTORES.get(dominio)
    if not sel:
        return []
    out = []
    for el in soup.select(sel["item"]):
        nombre, precio = el.select_one(sel["nombre"]), el.select_one(sel["precio"])
        enlace = el.select_one(sel.get("enlace", "a"))
        if not nombre or not precio:
            continue
        out.append({"nombre": nombre.get_text(" ", strip=True), "descripcion": el.get_text(" ", strip=True),
                    "precio": limpiar_precio(precio.get_text()), "marca": None,
                    "url": urljoin(base, enlace["href"]) if enlace and enlace.has_attr("href") else base})
    return out


# ──────────────────────────────────────────────────────────────
#  Normalización de especificaciones
# ──────────────────────────────────────────────────────────────
def _mejor(reglas, texto: str, defecto: tuple[int, str]) -> tuple[int, str]:
    mejor = defecto
    for patron, puntaje in reglas:
        m = re.search(patron, texto, re.I)
        if m and (mejor is defecto or puntaje > mejor[0]):
            mejor = (puntaje, m.group(0).strip().upper())
    return mejor


def _ram(t: str) -> int | None:
    m = (re.search(r"(\d{1,3})\s?GB\s?(?:de\s)?(?:RAM|DDR\d?|LPDDR\d?|memoria)", t, re.I)
         or re.search(r"RAM[:\s]*(\d{1,3})\s?GB", t, re.I))
    return int(m.group(1)) if m else None


def _ssd(t: str) -> int | None:
    m = (re.search(r"(\d+(?:[.,]\d+)?)\s?(TB|GB)\s?(?:SSD|NVMe|M\.2|PCIe)", t, re.I)
         or re.search(r"SSD[:\s]*(\d+(?:[.,]\d+)?)\s?(TB|GB)", t, re.I))
    if not m:
        return None
    n = float(m.group(1).replace(",", "."))
    return int(n * 1000) if m.group(2).upper() == "TB" else int(n)


def _tipo(t: str) -> str:
    if re.search(r"mini\s*pc|\bnuc\b", t, re.I):
        return "mini"
    if re.search(r"laptop|notebook|port[aá]til|macbook|ultrabook", t, re.I):
        return "laptop"
    if re.search(r"torre|tower|desktop|sobremesa|escritorio", t, re.I):
        return "torre"
    return "laptop"


def _marca(crudo: str | None, nombre: str) -> str:
    for m in MARCAS:
        if re.search(rf"\b{m}\b", f"{crudo or ''} {nombre}", re.I):
            return m
    return crudo or "Otra"


def normalizar(c: dict, dominio: str) -> dict | None:
    """Convierte un producto crudo al formato común. Devuelve None si faltan datos clave."""
    texto = f"{c['nombre']} {c['descripcion']}"
    ram, ssd = _ram(texto), _ssd(texto)
    if not c["nombre"] or not c["precio"] or not ram or not ssd:
        return None
    cpu, cpu_n = _mejor(CPU_REGLAS, texto, (4, "No identificado"))
    gpu, gpu_n = _mejor(GPU_REGLAS, texto, (0, "Integrada"))
    return {"name": c["nombre"][:90], "brand": _marca(c["marca"], c["nombre"]), "type": _tipo(texto),
            "cpu": cpu, "cpuN": cpu_n, "gpu": gpu, "gpuN": gpu_n, "ram": ram, "ssd": ssd,
            "price": c["precio"], "store": dominio, "url": c["url"]}


# ──────────────────────────────────────────────────────────────
#  Punto de entrada
# ──────────────────────────────────────────────────────────────
def buscar_productos(forzar: bool = False) -> list[dict]:
    """Descarga y normaliza todas las URLS (con caché de CACHE_SEGUNDOS)."""
    with _lock:
        if not forzar and _cache["data"] and time.time() - _cache["t"] < CACHE_SEGUNDOS:
            return _cache["data"]
        productos, vistos = [], set()
        for url in URLS:
            html = descargar(url)
            if not html:
                continue
            soup = BeautifulSoup(html, "html.parser")
            dominio = urlparse(url).netloc.removeprefix("www.")
            crudos = extraer_jsonld(soup, url) or extraer_css(soup, dominio, url)
            log.info("%s: %d productos crudos", dominio, len(crudos))
            for c in crudos:
                p = normalizar(c, dominio)
                if p and p["url"] not in vistos:
                    vistos.add(p["url"])
                    productos.append(p)
        _cache.update(t=time.time(), data=productos)
        return productos
