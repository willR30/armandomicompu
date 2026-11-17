"""
app.py
Aplicación Flask con dos caminos al final del flujo:
  1) Comparar opciones en la web  -> POST /api/buscar    (scraper.py + recomendador.py)
  2) Recibir una cotización formal -> POST /api/solicitud (solicitud.py, mensaje de WhatsApp)

Ejecutar:
    pip install -r requirements.txt
    python app.py   →   http://127.0.0.1:5000
"""
import logging

from flask import Flask, jsonify, render_template, request

from recomendador import recomendar
from scraper import URLS, buscar_productos
from solicitud import procesar

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
log = logging.getLogger("app")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024  # rechaza cuerpos de más de 32 KB


@app.route("/")
def inicio():
    return render_template("index.html")


@app.post("/api/buscar")
def buscar():
    """Camino 1: compara equipos en las tiendas configuradas y devuelve hasta 3 propuestas."""
    datos = request.get_json(silent=True) or {}

    if not URLS:
        log.warning("No hay URLs configuradas en scraper.py")
        return jsonify(propuestas=[], aviso="Por ahora no podemos comparar tiendas. Puedes pedir una cotización formal.")

    productos = buscar_productos()
    if not productos:
        return jsonify(propuestas=[], aviso="No pudimos leer productos de las tiendas en este momento. Puedes pedir una cotización formal.")

    propuestas = recomendar(productos, datos)
    for p in propuestas:  # solo enlaces http(s) llegan al navegador
        if not p["url"].startswith(("http://", "https://")):
            p["url"] = ""
    return jsonify(propuestas=propuestas)


@app.post("/api/solicitud")
def solicitud():
    """Camino 2: valida el formulario, guarda la solicitud y devuelve el mensaje de WhatsApp."""
    datos = request.get_json(silent=True) or {}
    codigo, respuesta = procesar(datos, request.remote_addr or "desconocida")
    return jsonify(respuesta), codigo


if __name__ == "__main__":
    app.run(debug=True)  # debug=True solo en desarrollo