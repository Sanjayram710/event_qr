from brother_ql.conversion import convert
from brother_ql.backends.helpers import send
from brother_ql.raster import BrotherQLRaster
from PIL import Image, ImageDraw, ImageFont

def print_attendee_label(name, role, company, zone, hub, table):
    # ✅ 1. Create label image
    label_width, label_height = 696, 200  # pixels for DK-22210 (continuous)
    label = Image.new("RGB", (label_width, label_height), "white")
    draw = ImageDraw.Draw(label)

    try:
        font = ImageFont.truetype("arial.ttf", 36)
    except:
        font = ImageFont.load_default()

    draw.text((10, 10), f"{name}", font=font, fill="black")
    draw.text((10, 60), f"{role} - {company}", font=font, fill="black")
    draw.text((10, 110), f"Zone {zone}, Hub {hub}, Table {table}", font=font, fill="black")

    # ✅ 2. Convert to printer instructions
    qlr = BrotherQLRaster("QL-800")
    qlr.exception_on_warning = True
    instructions = convert(
        qlr=qlr,
        images=[label],
        label="DK-22210",
        rotate="90"
    )

    # ✅ 3. Send to printer
    send(instructions=instructions, printer_identifier='usb://0x04f9:0x2042', backend_identifier='pyusb')
