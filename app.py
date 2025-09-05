# app.py
import io
import os
from math import radians, cos, sin
from flask import Flask, request, jsonify, send_file

# Usar backend "Agg" para entornos sin display (como Render)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

app = Flask(__name__)


def koch_curve(order, length=1.0, start=(0.0, 0.0), angle=0.0):
    """
    Genera los puntos de una curva de Koch (mitad del copo / un segmento).
    - order: nivel de recursión (int)
    - length: longitud total de la curva (float)
    - start: punto inicial (x, y)
    - angle: ángulo inicial en grados (float)
    """
    if order == 0:
        rad = radians(angle)
        x_end = start[0] + length * cos(rad)
        y_end = start[1] + length * sin(rad)
        return [start, (x_end, y_end)]

    length /= 3.0

    p1 = start
    rad = radians(angle)
    p2 = (p1[0] + length * cos(rad), p1[1] + length * sin(rad))

    rad60 = radians(angle + 60)
    p3 = (p2[0] + length * cos(rad60), p2[1] + length * sin(rad60))

    rad_60 = radians(angle - 60)
    p4 = (p3[0] + length * cos(rad_60), p3[1] + length * sin(rad_60))

    # Último punto del segmento recto
    rad = radians(angle)
    p5 = (p4[0] + length * cos(rad), p4[1] + length * sin(rad))

    points = []
    points += koch_curve(order - 1, length, p1, angle)[:-1]
    points += koch_curve(order - 1, length, p2, angle + 60)[:-1]
    points += koch_curve(order - 1, length, p3, angle - 60)[:-1]
    points += koch_curve(order - 1, length, p4, angle)

    return points


def draw_half_koch(order=4, length=1.0, angle=0.0, figsize=(10, 4)):
    points = koch_curve(order, length=length, angle=angle)
    x, y = zip(*points)

    fig = plt.figure(figsize=figsize)
    ax = fig.add_subplot(111)
    ax.plot(x, y)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    ax.set_title(f"Curva de Koch (orden {order}) - Mitad del copo")
    fig.tight_layout()
    return fig


@app.get("/")
def root():
    return jsonify(status="ok", message="API de Curva de Koch con Flask en Render")


@app.get("/healthz")
def healthz():
    return jsonify(ok=True)


@app.get("/koch")
def koch_image():
    """
    Genera una imagen de la curva de Koch.
    Query params:
    - order (int, default=4)
    - length (float, default=1.0)
    - angle (float, default=0.0)
    - format ("png"|"svg", default="png")
    - width, height (en pulgadas, opcional para figsize)
    """
    try:
        order = int(request.args.get("order", 4))
        length = float(request.args.get("length", 1.0))
        angle = float(request.args.get("angle", 0.0))
        fmt = request.args.get("format", "png").lower()
        width = request.args.get("width")
        height = request.args.get("height")

        if width and height:
            figsize = (float(width), float(height))
        else:
            figsize = (10, 4)

        fig = draw_half_koch(order=order, length=length, angle=angle, figsize=figsize)
        buf = io.BytesIO()

        if fmt == "svg":
            fig.savefig(buf, format="svg", bbox_inches="tight")
            plt.close(fig)
            buf.seek(0)
            return send_file(buf, mimetype="image/svg+xml", download_name=f"koch_o{order}.svg")
        else:
            fig.savefig(buf, format="png", bbox_inches="tight")
            plt.close(fig)
            buf.seek(0)
            return send_file(buf, mimetype="image/png", download_name=f"koch_o{order}.png")

    except Exception as e:
        return jsonify(error=str(e)), 400


if __name__ == "__main__":
    # Para desarrollo local
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=True)



