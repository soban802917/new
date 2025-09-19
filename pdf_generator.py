import logging
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import letter, A4
from PIL import Image

def create_selectable_pdf(image_paths, all_ocr_data, output_pdf_path):
    """
    Creates a multi-page selectable PDF from a list of images and their OCR data.
    """
    logging.info(f"Attempting to create selectable PDF at {output_pdf_path}")
    try:
        if not image_paths:
            logging.warning("No images provided to create_selectable_pdf. Aborting.")
            return False

        first_img = Image.open(image_paths[0])
        img_width, img_height = first_img.size
        c = canvas.Canvas(output_pdf_path, pagesize=(img_width, img_height))

        for i, image_path in enumerate(image_paths):
            ocr_data = all_ocr_data[i]
            img = Image.open(image_path)
            current_width, current_height = img.size

            c.setPageSize((current_width, current_height))
            c.drawImage(image_path, 0, 0, width=current_width, height=current_height)

            for item in ocr_data:
                x, y, width, height, text = item['left'], current_height - item['top'] - item['height'], item['width'], item['height'], item['text']

                text_obj = c.beginText()
                text_obj.setTextRenderMode(3)
                text_obj.setFont('Helvetica', height)
                text_obj.setTextOrigin(x, y)

                if width > 0 and len(text) > 0:
                    text_width_in_points = c.stringWidth(text, 'Helvetica', height)
                    if text_width_in_points > 0:
                        text_obj.setHorizScale(100 * width / text_width_in_points)

                text_obj.textLine(text)
                c.drawText(text_obj)

            if i < len(image_paths) - 1:
                c.showPage()

        c.save()
        logging.info(f"Successfully created selectable PDF at {output_pdf_path}")
        return True

    except Exception as e:
        logging.error(f"Failed to create selectable PDF at {output_pdf_path}", exc_info=True)
        return False
