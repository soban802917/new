import pytesseract
from PIL import Image
import cv2
import numpy as np
import easyocr
import pandas as pd
from google.cloud import vision
import io
import logging
import math

# Initialize the EasyOCR reader
logging.info("Initializing EasyOCR reader...")
reader = easyocr.Reader(['en'])
logging.info("EasyOCR reader initialized.")

def _deskew(image):
    """Corrects the skew of an image."""
    try:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.bitwise_not(gray)
        thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]

        coords = np.column_stack(np.where(thresh > 0))
        angle = cv2.minAreaRect(coords)[-1]

        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle

        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

        logging.info(f"Deskewing image by {angle:.2f} degrees")
        return rotated
    except Exception as e:
        logging.error(f"Failed to deskew image: {e}", exc_info=True)
        return image # Return original image if deskew fails

def tesseract_ocr(filepath, denoise=False, deskew=False):
    """
    Performs OCR on an image file using Tesseract with optional preprocessing.
    """
    logging.info(f"Starting Tesseract OCR for {filepath} with options: denoise={denoise}, deskew={deskew}")
    try:
        img = cv2.imread(filepath)
        if img is None:
            raise ValueError("Image not found or unable to be opened by OpenCV.")

        if deskew:
            img = _deskew(img)
        if denoise:
            img = cv2.medianBlur(img, 3)

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        data = pytesseract.image_to_data(thresh, output_type=pytesseract.Output.DATAFRAME)
        data = data[data.conf > 50]

        ocr_data = []
        for i, row in data.iterrows():
            if row['text'].strip():
                ocr_data.append({
                    'text': row['text'],
                    'left': row['left'],
                    'top': row['top'],
                    'width': row['width'],
                    'height': row['height']
                })

        plain_text = " ".join([item['text'] for item in ocr_data])
        logging.info(f"Tesseract OCR successful for {filepath}")
        return plain_text, ocr_data

    except Exception as e:
        logging.error(f"Error during Tesseract OCR for {filepath}", exc_info=True)
        return f"Error processing file with Tesseract: {e}", []

def easyocr_ocr(filepath):
    """
    Performs OCR on an image file using EasyOCR and returns detailed data.
    """
    logging.info(f"Starting EasyOCR for {filepath}")
    try:
        results = reader.readtext(filepath, detail=1)

        ocr_data = []
        plain_text_parts = []
        for (bbox, text, conf) in results:
            if conf > 0.5:
                top_left = bbox[0]
                bottom_right = bbox[2]

                ocr_data.append({
                    'text': text,
                    'left': int(top_left[0]),
                    'top': int(top_left[1]),
                    'width': int(bottom_right[0] - top_left[0]),
                    'height': int(bottom_right[1] - top_left[1])
                })
                plain_text_parts.append(text)

        plain_text = " ".join(plain_text_parts)
        logging.info(f"EasyOCR successful for {filepath}")
        return plain_text, ocr_data

    except Exception as e:
        logging.error(f"Error during EasyOCR for {filepath}", exc_info=True)
        return f"Error processing file with EasyOCR: {e}", []

def google_vision_ocr(filepath):
    """
    Performs OCR on an image file using Google Cloud Vision API.
    """
    logging.info(f"Starting Google Vision OCR for {filepath}")
    try:
        client = vision.ImageAnnotatorClient()
        with io.open(filepath, 'rb') as image_file:
            content = image_file.read()
        image = vision.Image(content=content)
        response = client.document_text_detection(image=image)

        if response.error.message:
            raise Exception(f"Google Vision API error: {response.error.message}")

        full_text = response.full_text_annotation
        ocr_data = []
        all_text = []
        for page in full_text.pages:
            for block in page.blocks:
                for paragraph in block.paragraphs:
                    for word in paragraph.words:
                        word_text = ''.join([symbol.text for symbol in word.symbols])
                        vertices = word.bounding_box.vertices

                        ocr_data.append({
                            'text': word_text,
                            'left': vertices[0].x,
                            'top': vertices[0].y,
                            'width': vertices[1].x - vertices[0].x,
                            'height': vertices[2].y - vertices[0].y
                        })
                        all_text.append(word_text)

        plain_text = " ".join(all_text)
        logging.info(f"Google Vision OCR successful for {filepath}")
        return plain_text, ocr_data

    except Exception as e:
        error_message = f"Error with Google Vision API. Have you set up GOOGLE_APPLICATION_CREDENTIALS?"
        logging.error(f"{error_message} - Details: {e}", exc_info=True)
        return f"{error_message}", []
