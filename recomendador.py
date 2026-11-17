"""
recomendador.py
Arma las 3 propuestas en este orden. La actividad y el nivel de exigencia NO
intervienen aquí: solo sirvieron para sugerir valores iniciales en el formulario.

  1. Filtra por tipo de equipo (laptop / torre / mini) y por marca.
  2. Filtra por presupuesto (precio <= tope).
  3. Puntúa las especificaciones (procesador, gráficos, RAM, almacenamiento).
     Las que el usuario marcó como prioridad pesan PESO_PRIORITARIO veces más y,
     además, se premia que superen lo pedido (hasta BONO_MAX).
"""
SPECS = ("cpu", "gpu", "ram", "ssd")
OTRAS = ["bat", "scr", "por", "erg", "sil", "upg", "prt", "dur", "cam", "gar"]
PRIORIDADES = list(SPECS) + OTRAS
FORMATOS = {"laptop", "torre", "mini", "cualquiera"}

PESO_PRIORITARIO = 3   # una especificación prioritaria vale 3 veces más que una normal
BONO_MAX = 0.25        # premio máximo por superar lo pedido (solo en las prioritarias)
PESO_OTRAS = 0.2       # peso de las otras prioridades (batería, pantalla...) en el puntaje
TOPE = {"cpu": 10, "gpu": 10, "ram": 64, "ssd": 2000}  # para medir rendimiento relativo

# [conectividad, resistencia, cámara/audio, garantía] por marca (1-10). Ajústalo a tu criterio.
CALIDAD_MARCA = {
    "Apple": [8, 9, 8, 8], "Dell": [8, 8, 7, 8], "HP": [7, 6, 7, 7], "Lenovo": [8, 8, 7, 7],
    "ASUS": [7, 7, 7, 6], "Acer": [6, 6, 6, 6], "MSI": [6, 7, 5, 6], "Samsung": [7, 7, 8, 6],
    "Microsoft": [6, 8, 9, 7], "Razer": [6, 9, 7, 6], "Gigabyte": [6, 6, 5, 5], "LG": [7, 6, 7, 6],
}


def _puntajes(p: dict) -> dict[str, int]:
    """Las tiendas no publican batería, ergonomía, etc.: se estiman por tipo de equipo y marca.
    Cuando tengas datos reales (por ejemplo desde una ficha técnica), reemplaza esto."""
    t = p["type"]
    q = CALIDAD_MARCA.get(p["brand"], [5, 5, 5, 5])
    return {"bat": 5 if t == "laptop" else 0, "scr": 5, "por": 5 if t == "laptop" else 0,
            "erg": 5, "sil": 8 if t == "mini" else 5, "upg": {"torre": 9, "mini": 6}.get(t, 4),
            "prt": q[0], "dur": q[1], "cam": q[2], "gar": q[3]}


def _entero(v, defecto: int, minimo: int, maximo: int) -> int:
    try:
        return max(minimo, min(maximo, int(v)))
    except (TypeError, ValueError):
        return defecto


def filtros(d: dict) -> dict:
    """Valida lo que llega del navegador (nunca confíes en el cliente)."""
    formato = d.get("formato") if d.get("formato") in FORMATOS else "cualquiera"
    marcas = [m for m in d.get("marcas", []) if isinstance(m, str)][:12]
    prios = [k for k in d.get("prioridades", []) if k in PRIORIDADES][:3]
    return {"cpu": _entero(d.get("cpu"), 5, 1, 10), "gpu": _entero(d.get("gpu"), 0, 0, 10),
            "ram": _entero(d.get("ram"), 16, 4, 256), "ssd": _entero(d.get("ssd"), 512, 128, 8000),
            "presupuesto": _entero(d.get("presupuesto"), 1500, 100, 20000),
            "formato": formato, "marcas": marcas, "prios": prios}


def _puntuar(p: dict, f: dict) -> dict:
    """Paso 3: puntúa las especificaciones dando más peso a lo que el usuario priorizó."""
    prio_specs = [k for k in f["prios"] if k in SPECS]
    w = {k: (PESO_PRIORITARIO if k in prio_specs else 1) for k in SPECS}
    total = sum(w.values())
    razon = {k: (1.0 if f[k] <= 0 else p[k] / f[k]) for k in SPECS}   # 1.0 = cumple exacto

    cumple = sum(w[k] * min(razon[k], 1.0) for k in SPECS) / total      # 0-1: cuánto cumple lo pedido
    extra = sum(w[k] * min(max(razon[k] - 1, 0), BONO_MAX) for k in prio_specs) / total
    base = cumple + extra

    otras = [k for k in f["prios"] if k not in SPECS]
    pt = _puntajes(p)
    puntaje = base if not otras else (1 - PESO_OTRAS) * base + PESO_OTRAS * sum(pt[k] for k in otras) / len(otras) / 10
    rendimiento = sum(w[k] * min(p[k] / TOPE[k], 1.0) for k in SPECS) / total
    vista = {k: (round(min(razon[k], 1.0) * 10) if k in SPECS else pt[k]) for k in f["prios"]}
    return {**p, "fit": cumple, "puntaje": puntaje, "rend": rendimiento, "prio": vista}


def recomendar(productos: list[dict], datos: dict) -> tuple[list[dict], str]:
    """Devuelve (propuestas, aviso). El aviso explica cuando hubo que relajar algún filtro."""
    f = filtros(datos)
    por_tipo = [p for p in productos if f["formato"] == "cualquiera" or p["type"] == f["formato"]]

    # Pasos 1 y 2: tipo + marca, luego presupuesto. Si con las marcas elegidas no queda nada, se prueba sin marca.
    intentos = [True, False] if f["marcas"] else [False]
    dentro, aviso = [], ""
    for con_marca in intentos:
        pool = [p for p in por_tipo if p["brand"] in f["marcas"]] if con_marca else por_tipo
        dentro = [p for p in pool if p["price"] <= f["presupuesto"]]
        if dentro:
            if f["marcas"] and not con_marca:
                aviso = "No encontramos equipos de las marcas elegidas dentro de tu presupuesto; te mostramos otras marcas."
            break
    if not dentro:
        if por_tipo:
            return [], f"Ningún equipo entra en tu presupuesto. El más económico cuesta ${min(p['price'] for p in por_tipo):,.0f}."
        return [], "No encontramos equipos de ese tipo en las tiendas configuradas."

    # Paso 3: especificaciones
    pool = [_puntuar(p, f) for p in dentro]
    base = [p for p in pool if p["fit"] >= .8]
    if len(base) < 3:
        base = sorted(pool, key=lambda p: -p["fit"])[:max(3, len(base))]

    usados, salida = set(), []

    def tomar(etiqueta, clave):
        cand = sorted((p for p in base if p["url"] not in usados), key=clave)
        if cand:
            usados.add(cand[0]["url"])
            salida.append({**cand[0], "label": etiqueta})

    tomar("Mejor para ti", lambda p: (-round(p["puntaje"], 4), p["price"]))  # empate: el más barato
    tomar("Más económica", lambda p: p["price"])
    tomar("Máximo rendimiento", lambda p: (-round(p["rend"], 4), p["price"]))

    campos = ("name", "brand", "type", "cpuN", "gpuN", "ram", "ssd", "price", "store", "url", "fit", "label", "prio")
    return [{k: p[k] for k in campos} for p in salida], aviso