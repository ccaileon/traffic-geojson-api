from flask import Flask, request, jsonify
from datetime import datetime
import json


app = Flask(__name__)


def leer_json():
    with open("carreteras.json", "r", encoding="utf-8") as f:
        return json.load(f)


@app.route("/traffic", methods=["GET"])
def get_mensaje():
    return jsonify({"mensaje": "API cargada correctamente, bienvenido."})


@app.route("/incidentes", methods=["GET"])
def listar_incidentes():
    data = leer_json()
    total = len(data["features"])

    respuesta = {
        "type": "FeatureCollection",
        "metadata": {"total": total},
        "features": data["features"],
    }
    return jsonify(respuesta), 200


@app.route("/incidentes/tipo/<tipo_incidente>", methods=["GET"])
def get_tipo_incidente(tipo_incidente):
    data = leer_json()
    filtrados = [
        feature
        for feature in data["features"]
        if feature["properties"]["tipo_incidente"] == tipo_incidente
    ]

    return jsonify({"type": "FeatureCollection", "features": filtrados}), 200


@app.route("/incidentes/severidad/<nivel>", methods=["GET"])
def get_severidad(nivel):
    if nivel in ("baja", "media", "alta"):
        data = leer_json()
        filtrados = [
            feature
            for feature in data["features"]
            if feature["properties"]["severidad"] == nivel
        ]

        return jsonify({"type": "FeatureCollection", "features": filtrados}), 200
    else:
        return jsonify({"error": "El nivel debe ser 'baja', 'media' o 'alta'"}), 400


@app.route("/incidentes", methods=["POST"])
def nuevo_incidente():
    data = request.get_json()
    if data is None:
        return jsonify({"error": "El body está vacio"}), 400
    carretera = data.get("carretera")
    if not isinstance(carretera, str):
        return jsonify({"error": "Carretera no válida"}), 400
    tipo_incidente = data.get("tipo_incidente")
    if not isinstance(tipo_incidente, str):
        return jsonify({"error": "Tipo_incidente no valido"}), 400
    severidad = data.get("severidad")
    if severidad not in ("baja", "media", "alta"):
        return jsonify({"error": "Severidad debe ser 'baja', 'media', 'alta'"}), 400
    descripcion = data.get("descripcion")
    if not isinstance(descripcion, str):
        return jsonify({"error": "La descripción no es válida"}), 400
    try:
      latitud = float(data.get("latitud"))
    except (TypeError, ValueError):
      return jsonify({"error": "La latitud no es válida"}), 400
    if latitud < -90 or latitud > 90:
      return jsonify({"error": "La latitud no tiene un rango válido"}), 400
    try:
      longitud = float(data.get("longitud"))
    except (TypeError, ValueError):
      return jsonify ({"error": "La longitud no es válida"}), 400
    if longitud < -180 or longitud > 180:
      return jsonify({"error": "La longitud no tiene un rango válido"}), 400
    
    fecha = datetime.now().strftime("%Y-%m-%d")

    geojson = leer_json()
    features = geojson["features"]

    if features:
        max_id = max(feature["properties"]["id"] for feature in features)
        nuevo_id = max_id + 1
    else:
        nuevo_id = 1

    nuevo_feature = {
        "type": "Feature",
        "properties": {
            "id": nuevo_id,
            "carretera": carretera,
            "tipo_incidente": tipo_incidente,
            "severidad": severidad,
            "descripcion": descripcion,
            "fecha": fecha,
        },
        "geometry": {"type": "Point", "coordinates": [longitud, latitud]},
    }

    geojson["features"].append(nuevo_feature)
    with open("carreteras.json", "w", encoding="utf-8") as f:
        json.dump(geojson, f, indent=2, ensure_ascii=False)

    return jsonify(nuevo_feature), 201


if __name__ == "__main__":
    app.run(debug=True)
