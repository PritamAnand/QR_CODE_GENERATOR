import qrcode
from PIL import Image, ImageDraw
import math

# === 1. Create QR Code ===
qr = qrcode.QRCode(
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=10,
    border=4,
    version=1
)
qr.add_data("https://www.linkedin.com/in/pritam-anand-316188245/")
qr.make(fit=True)
qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGBA")

width, height = qr_img.size

# === 2. Radial Gradient Colors ===
colors = [(255, 94, 247), (255, 0, 119), (255, 140, 0)]  # Pink → Magenta → Orange
center_x, center_y = width // 2, height // 2
max_radius = math.sqrt(center_x**2 + center_y**2)

gradient = Image.new("RGBA", (width, height))
draw = ImageDraw.Draw(gradient)

for y in range(height):
    for x in range(width):
        dx, dy = x - center_x, y - center_y
        dist = math.sqrt(dx**2 + dy**2) / max_radius

        if dist < 0.5:
            r, g, b = [
                int(colors[0][i] + (colors[1][i] - colors[0][i]) * (dist * 2))
                for i in range(3)
            ]
        else:
            r, g, b = [
                int(colors[1][i] + (colors[2][i] - colors[1][i]) * ((dist - 0.5) * 2))
                for i in range(3)
            ]
        draw.point((x, y), fill=(r, g, b, 255))

# === 3. Apply Gradient to QR ===
colored_qr = Image.new("RGBA", qr_img.size)
pixels_qr = qr_img.load()
pixels_grad = gradient.load()
pixels_out = colored_qr.load()

for y in range(height):
    for x in range(width):
        if pixels_qr[x, y][0] < 128:  # black pixel
            pixels_out[x, y] = pixels_grad[x, y]
        else:
            pixels_out[x, y] = (255, 255, 255, 255)

img = colored_qr.copy()

# === 4. Load Logo ===
logo = Image.open("Pritam-logo.png").convert("RGBA")
max_logo_size = width // 4
logo.thumbnail((max_logo_size, max_logo_size), Image.LANCZOS)

# === 5. White Background Circle ===
circle_diameter = logo.width + 40  # extra space for ring
white_bg = Image.new("RGBA", (circle_diameter, circle_diameter), (0, 0, 0, 0))
circle_draw = ImageDraw.Draw(white_bg)
circle_draw.ellipse((0, 0, circle_diameter, circle_diameter), fill=(255, 255, 255, 255))

# === 6. Gradient Ring Around White Circle ===
ring_thickness = 12
ring_img = Image.new("RGBA", (circle_diameter, circle_diameter), (0, 0, 0, 0))
ring_draw = ImageDraw.Draw(ring_img)

for r in range(ring_thickness):
    ratio = r / ring_thickness
    if ratio < 0.5:
        color = [
            int(colors[0][i] + (colors[1][i] - colors[0][i]) * (ratio * 2))
            for i in range(3)
        ]
    else:
        color = [
            int(colors[1][i] + (colors[2][i] - colors[1][i]) * ((ratio - 0.5) * 2))
            for i in range(3)
        ]
    ring_draw.ellipse(
        (r, r, circle_diameter - r, circle_diameter - r),
        outline=tuple(color) + (255,),
        width=3
    )

# Merge white background + ring
white_bg.paste(ring_img, (0, 0), ring_img)

# === 7. Paste White Background + Logo on QR ===
center_pos = ((width - circle_diameter) // 2, (height - circle_diameter) // 2)
img.paste(white_bg, center_pos, white_bg)

logo_pos = (
    center_pos[0] + (circle_diameter - logo.width) // 2,
    center_pos[1] + (circle_diameter - logo.height) // 2
)
img.paste(logo, logo_pos, logo)

# === 8. Save ===
img.save("Pritam_Anand.png")