from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent
pdf = pymupdf.open(root.parent / "report_final_v3.pdf")
width, height = 450, 690
for start in range(0, len(pdf), 16):
    sheet = Image.new("RGB", (width * 4, height * 4), "white")
    draw = ImageDraw.Draw(sheet)
    for page_number in range(start, min(start + 16, len(pdf))):
        pix = pdf[page_number].get_pixmap(matrix=pymupdf.Matrix(0.7, 0.7), alpha=False)
        page = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        page.thumbnail((width - 14, height - 34))
        slot = page_number - start
        x, y = slot % 4 * width + 7, slot // 4 * height + 22
        sheet.paste(page, (x, y))
        draw.text((x, y - 18), str(page_number + 1), fill="black")
    sheet.save(root / f"v3_recheck_contact_{start // 16 + 1}.png")
print(f"Rendered {len(pdf)} pages")
