from flask import Flask, render_template, request, jsonify
import math

app = Flask(__name__)

# Titik-titik bangun dasar dalam koordinat Kartesius.
# Untuk lingkaran, digunakan 36 titik sehingga tampak mendekati lingkaran.
def get_shape_points(shape):
    shapes = {
        "segitiga": [(-2, -1), (2, -1), (0, 2)],
        "persegi": [(-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)],
        "persegi_panjang": [(-2.5, -1.2), (2.5, -1.2), (2.5, 1.2), (-2.5, 1.2)],
        "trapesium": [(-2, -1.5), (2, -1.5), (1.2, 1.5), (-1.2, 1.5)]
    }

    if shape == "lingkaran":
        return [
            (2 * math.cos(2 * math.pi * i / 36),
             2 * math.sin(2 * math.pi * i / 36))
            for i in range(36)
        ]

    return shapes.get(shape, shapes["segitiga"])


def transform_point(x, y, data):
    operation = data["operation"]

    if operation == "translasi":
        a = float(data.get("a", 0))
        b = float(data.get("b", 0))
        return x + a, y + b

    if operation == "rotasi":
        angle = math.radians(float(data.get("angle", 0)))
        h = float(data.get("h", 0))
        k = float(data.get("k", 0))
        dx, dy = x - h, y - k
        new_x = h + dx * math.cos(angle) - dy * math.sin(angle)
        new_y = k + dx * math.sin(angle) + dy * math.cos(angle)
        return new_x, new_y

    if operation == "refleksi":
        axis = data.get("axis", "x")
        if axis == "x":
            return x, -y
        if axis == "y":
            return -x, y
        return -x, -y  # refleksi terhadap titik asal

    if operation == "dilatasi":
        scale = float(data.get("scale", 1))
        h = float(data.get("h", 0))
        k = float(data.get("k", 0))
        return h + scale * (x - h), k + scale * (y - k)

    raise ValueError("Jenis transformasi tidak dikenal.")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/transform", methods=["POST"])
def transform():
    try:
        data = request.get_json(force=True)
        points = get_shape_points(data.get("shape", "segitiga"))
        result = [transform_point(x, y, data) for x, y in points]

        # Mengirim titik awal dan titik bayangan ke browser.
        return jsonify({
            "original": points,
            "transformed": result,
            "message": "Transformasi berhasil dihitung."
        })
    except (ValueError, TypeError, KeyError) as error:
        return jsonify({"error": str(error)}), 400


if __name__ == "__main__":
    app.run(debug=True, port=5000)
