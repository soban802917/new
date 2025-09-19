import os
import uuid
import shutil
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash
from werkzeug.utils import secure_filename
import fitz  # PyMuPDF

import logging
from logging_config import setup_logging
from ocr_processing import tesseract_ocr, easyocr_ocr, google_vision_ocr
from pdf_generator import create_selectable_pdf
from adobe_ocr import adobe_ocr_pdf

setup_logging()
app = Flask(__name__)
app.secret_key = 'supersecretkey'

UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'results'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULTS_FOLDER'] = RESULTS_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html', result=None)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('No file part', 'error')
        return redirect(url_for('index'))

    file = request.files['file']
    if file.filename == '':
        flash('No selected file', 'error')
        return redirect(url_for('index'))

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        logging.info(f"File '{filename}' uploaded successfully to {filepath}")

        ocr_method = request.form['ocr_method']
        logging.info(f"OCR method selected: {ocr_method}")

        # Handle Adobe PDF Services API separately
        if ocr_method == 'adobe_pdf':
            if not filename.lower().endswith('.pdf'):
                flash('Adobe PDF Services API only supports PDF files.', 'error')
                logging.warning(f"User attempted to use Adobe OCR on a non-PDF file: {filename}")
                return redirect(url_for('index'))

            output_pdf_filename = f"{uuid.uuid4()}.pdf"
            output_pdf_path = os.path.join(app.config['RESULTS_FOLDER'], output_pdf_filename)

            logging.info(f"Starting Adobe OCR for {filename}")
            success = adobe_ocr_pdf(filepath, output_pdf_path)

            if success:
                result_text = "Your PDF was successfully processed with Adobe PDF Services..."
            else:
                result_text = "Failed to process PDF with Adobe PDF Services."
                output_pdf_filename = None

            return render_template('index.html', result={'text': result_text, 'filename': output_pdf_filename})

        # --- Workflow for other OCR methods ---
        image_paths, all_ocr_data, all_plain_text = [], [], []
        temp_dir = os.path.join(app.config['UPLOAD_FOLDER'], str(uuid.uuid4()))
        os.makedirs(temp_dir, exist_ok=True)
        logging.info(f"Created temporary directory for processing: {temp_dir}")

        try:
            if filename.lower().endswith('.pdf'):
                logging.info(f"Processing PDF file: {filename}")
                doc = fitz.open(filepath)
                for i, page in enumerate(doc):
                    pix = page.get_pixmap(dpi=300)
                    image_path = os.path.join(temp_dir, f"page_{i}.png")
                    pix.save(image_path)
                    image_paths.append(image_path)
                doc.close()
                logging.info(f"Converted PDF to {len(image_paths)} image(s).")
            else:
                image_paths.append(filepath)

            for image_path in image_paths:
                text, data = None, None
                if ocr_method == 'tesseract':
                    denoise = 'denoise' in request.form
                    deskew = 'deskew' in request.form
                    text, data = tesseract_ocr(image_path, denoise=denoise, deskew=deskew)
                elif ocr_method == 'easyocr':
                    text, data = easyocr_ocr(image_path)
                elif ocr_method == 'google_vision':
                    text, data = google_vision_ocr(image_path)

                if text is not None: all_plain_text.append(text)
                if data is not None: all_ocr_data.append(data)

            output_pdf_filename = f"{uuid.uuid4()}.pdf"
            output_pdf_path = os.path.join(app.config['RESULTS_FOLDER'], output_pdf_filename)

            pdf_created = create_selectable_pdf(image_paths, all_ocr_data, output_pdf_path)

            if not pdf_created:
                flash('Could not generate selectable PDF.', 'error')
                output_pdf_filename = None

            result = {'text': "\n\n".join(all_plain_text), 'filename': output_pdf_filename}
            return render_template('index.html', result=result)

        except Exception as e:
            logging.error("An unhandled exception occurred during file processing.", exc_info=True)
            flash("An unexpected error occurred. Please try again.", "error")
            return redirect(url_for('index'))
        finally:
            logging.info(f"Cleaning up temporary directory: {temp_dir}")
            shutil.rmtree(temp_dir)
    else:
        flash('File type not allowed', 'error')
        logging.warning(f"User uploaded a file with a disallowed extension: {filename}")
        return redirect(url_for('index'))

@app.route('/download/<filename>')
def download_file(filename):
    logging.info(f"User is downloading file: {filename}")
    return send_from_directory(app.config['RESULTS_FOLDER'], filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
