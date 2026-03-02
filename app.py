from flask import Flask, render_template, request
import qrcode
import cv2
import numpy as np
import base64
from io import BytesIO

app = Flask(__name__)

# ==============================
# HOME / GENERATOR PAGE
# ==============================
@app.route("/", methods=["GET", "POST"])
def home():
    qr_image = None

    if request.method == "POST":
        data = request.form.get("data")

        if data:
            qr = qrcode.make(data).convert("RGB")
            buffer = BytesIO()
            qr.save(buffer, format="PNG")
            qr_image = base64.b64encode(buffer.getvalue()).decode()

    return render_template("index.html", qr_image=qr_image)


# ==============================
# WIFI QR
# ==============================
@app.route("/wifi", methods=["GET", "POST"])
def wifi():
    qr_image = None

    if request.method == "POST":
        ssid = request.form.get("ssid")
        password = request.form.get("password")
        security = request.form.get("security")

        if ssid:
            wifi_data = f"WIFI:T:{security};S:{ssid};P:{password};;"

            qr = qrcode.make(wifi_data).convert("RGB")

            buffer = BytesIO()
            qr.save(buffer, format="PNG")
            qr_image = base64.b64encode(buffer.getvalue()).decode()

    return render_template("wifi.html", qr_image=qr_image)

# ==============================
# CONTACT QR
# ==============================
@app.route("/contact", methods=["GET", "POST"])
def contact():
    qr_image = None

    if request.method == "POST":
        name = request.form.get("name")
        phone = request.form.get("phone")

        if name and phone:
            contact_data = f"MECARD:N:{name};TEL:{phone};;"
            qr = qrcode.make(contact_data).convert("RGB")

            buffer = BytesIO()
            qr.save(buffer, format="PNG")
            qr_image = base64.b64encode(buffer.getvalue()).decode()

    return render_template("contact.html", qr_image=qr_image)


# ==============================
# CUSTOM QR
# ==============================
@app.route("/custom", methods=["GET", "POST"])
def custom():
    qr_image = None
    error = None

    if request.method == "POST":

        # Get form data (MATCHES YOUR HTML)
        data = request.form.get("qrdata")
        fill_color = request.form.get("fill")
        back_color = request.form.get("back")

        # Default colors if user leaves blank
        if not fill_color:
            fill_color = "black"
        if not back_color:
            back_color = "white"

        # Validation
        if not data:
            error = "Please enter text or URL to generate QR."
        else:
            try:
                # Create QR object
                qr = qrcode.QRCode(
                    version=None,
                    error_correction=qrcode.constants.ERROR_CORRECT_H,
                    box_size=10,
                    border=4,
                )

                qr.add_data(data)
                qr.make(fit=True)

                # Generate colored QR
                img = qr.make_image(
                    fill_color=fill_color,
                    back_color=back_color
                ).convert("RGB")

                # Convert image to base64
                buffer = BytesIO()
                img.save(buffer, format="PNG")
                qr_image = base64.b64encode(buffer.getvalue()).decode()

            except Exception as e:
                error = "Invalid color name. Please use valid CSS color (e.g. red, blue, #000000)."

    return render_template("custom.html", qr_image=qr_image, error=error)
# ==============================
# SCAN PAGE
# ==============================
@app.route("/scan", methods=["GET", "POST"])
def scan():
    result = None
    error = None

    if request.method == "POST":

        # IMPORTANT: must match input name in HTML
        file = request.files.get("qrfile")

        if not file or file.filename == "":
            error = "Please upload a QR image."
        else:
            try:
                # Convert file to OpenCV image
                file_bytes = np.frombuffer(file.read(), np.uint8)
                img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

                detector = cv2.QRCodeDetector()
                data, bbox, _ = detector.detectAndDecode(img)

                if data:
                    result = data
                else:
                    error = "No QR code detected in image."

            except Exception:
                error = "Error reading the image."

    return render_template("decode.html", result=result, error=error)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
