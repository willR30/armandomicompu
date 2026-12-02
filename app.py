import logging
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

# Carga las variables definidas en .env
load_dotenv()

from solicitud import procesar


# --------------------------------------------------
# Configuración
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s"
)

log = logging.getLogger("armatu_pc")

app = Flask(__name__)

# Límite máximo del cuerpo de una solicitud
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024

# Configuración de entorno
app.config["ENVIRONMENT"] = os.getenv("FLASK_ENV", "development")


# --------------------------------------------------
# Rutas
# --------------------------------------------------

@app.route("/")
def inicio():
    """Muestra la página principal."""
    return render_template("index.html")


@app.post("/api/solicitud")
def solicitud():
    """
    Recibe y procesa una solicitud de cotización.

    Flask se encarga de:
    - Verificar el formato de los datos.
    - Ejecutar las validaciones.
    - Registrar la solicitud.
    - Generar el mensaje y enlace de WhatsApp.
    """

    # Verifica que el cliente esté enviando JSON
    if not request.is_json:
        return jsonify({
            "errores": {
                "general": "La solicitud debe enviarse en formato JSON."
            }
        }), 415

    datos = request.get_json(silent=True)

    # El cuerpo debe ser un objeto JSON
    if not isinstance(datos, dict):
        return jsonify({
            "errores": {
                "general": "Los datos enviados no son válidos."
            }
        }), 400

    ip = request.remote_addr or "desconocida"

    try:
        codigo, respuesta = procesar(datos, ip)
        return jsonify(respuesta), codigo

    except Exception:
        log.exception("Error inesperado al procesar una solicitud.")

        return jsonify({
            "errores": {
                "general": "Ocurrió un error al procesar tu solicitud. Intenta nuevamente."
            }
        }), 500


# --------------------------------------------------
# Manejo de errores
# --------------------------------------------------

@app.errorhandler(413)
def archivo_demasiado_grande(_error):
    return jsonify({
        "errores": {
            "general": "La información enviada supera el tamaño permitido."
        }
    }), 413


@app.errorhandler(404)
def no_encontrado(_error):
    return jsonify({
        "error": "Recurso no encontrado."
    }), 404


# --------------------------------------------------
# Ejecución
# --------------------------------------------------

if __name__ == "__main__":
    entorno = os.getenv("FLASK_ENV", "development")
    debug = entorno == "development"

    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", 5000)),
        debug=debug
    )