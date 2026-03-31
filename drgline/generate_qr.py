import qrcode

data = "ID:STATION_A,X:5,Y:8"

qr = qrcode.QRCode(
    version=None,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=10,
    border=4,
)

qr.add_data(data)
qr.make(fit=True)

img = qr.make_image(fill_color="black", back_color="white")
img.save("station_qr.png")

print("QR generated successfully as station_qr.png")