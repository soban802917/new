import os
import logging
import tempfile
from pathlib import Path
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file

from config_checks import ConfigValidator, get_default_config, validate_file_extension, get_mime_type_from_extension
from ocr_processor import OCRProcessor

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Load configuration
config = get_default_config()
app.config.update(config)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')

# Create necessary directories
for folder in ['UPLOAD_FOLDER', 'TEMP_FOLDER']:
    folder_path = Path(app.config[folder])
    folder_path.mkdir(exist_ok=True)

# Initialize OCR processor and config validator
ocr_processor = OCRProcessor(temp_dir=app.config['TEMP_FOLDER'])
config_validator = ConfigValidator()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/system-check')
def system_check():
    checks = config_validator.run_all_checks(app.config['OCR_LANGUAGE'])
    summary = config_validator.get_check_summary(checks)
    return render_template('system_check.html', checks=checks, summary=summary)

@app.route('/api/system-check')
def api_system_check():
    checks = config_validator.run_all_checks(app.config['OCR_LANGUAGE'])
    summary = config_validator.get_check_summary(checks)
    return jsonify({'summary': summary, 'checks': [{'level': c.level, 'message': c.message, 'code': c.code} for c in checks]})

@app.route('/languages')
def get_languages():
    languages = config_validator.get_tesseract_languages()
    return jsonify({'languages': languages, 'current': app.config['OCR_LANGUAGE']})

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(url_for('index'))

        file = request.files['file']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(url_for('index'))

        if not validate_file_extension(file.filename, app.config['ALLOWED_EXTENSIONS']):
            flash(f'Invalid file type. Allowed: {", ".join(app.config["ALLOWED_EXTENSIONS"])}', 'error')
            return redirect(url_for('index'))

        filename = secure_filename(file.filename)
        upload_path = Path(app.config['UPLOAD_FOLDER']) / filename
        file.save(upload_path)

        ocr_mode = request.form.get('ocr_mode', 'skip')
        ocr_language = request.form.get('ocr_language', app.config['OCR_LANGUAGE'])
        clean_mode = request.form.get('clean_mode', 'none')
        create_archive = request.form.get('create_archive') == 'on'

        ocr_processor.update_settings(
            mode=ocr_mode,
            language=ocr_language,
            clean=clean_mode,
            deskew=request.form.get('deskew') == 'on',
            rotate=request.form.get('rotate') == 'on'
        )

        mime_type = get_mime_type_from_extension(filename)
        if not mime_type:
            flash('Could not determine file type', 'error')
            return redirect(url_for('index'))

        output_path = None
        if create_archive:
            archive_filename = f"processed_{Path(filename).stem}.pdf"
            output_path = str(Path(app.config['UPLOAD_FOLDER']) / archive_filename)

        logger.info(f"Processing {filename} with OCR mode: {ocr_mode}")
        result = ocr_processor.process_document(str(upload_path), mime_type, output_path)

        if result['error']:
            flash(f'OCR processing failed: {result["error"]}', 'error')
            return redirect(url_for('index'))

        result_data = {
            'filename': filename,
            'text': result['text'] or 'No text found',
            'page_count': result['page_count'],
            'metadata': result['metadata'],
            'archive_created': bool(output_path and result['archive_path']),
            'archive_filename': Path(result['archive_path']).name if result['archive_path'] else None,
            'ocr_settings': {'mode': ocr_mode, 'language': ocr_language, 'clean': clean_mode}
        }

        return render_template('result.html', **result_data)

    except Exception as e:
        logger.error(f"Error processing upload: {e}")
        flash(f'Processing error: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/download/<filename>')
def download_file(filename):
    try:
        file_path = Path(app.config['UPLOAD_FOLDER']) / secure_filename(filename)
        if not file_path.exists():
            flash('File not found', 'error')
            return redirect(url_for('index'))
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        logger.error(f"Download error: {e}")
        flash(f'Download failed: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'POST':
        new_settings = {
            'OCR_LANGUAGE': request.form.get('ocr_language', app.config['OCR_LANGUAGE']),
            'OCR_MODE': request.form.get('ocr_mode', app.config['OCR_MODE']),
            'OCR_CLEAN': request.form.get('clean_mode', app.config['OCR_CLEAN']),
            'OCR_DESKEW': request.form.get('deskew') == 'on',
            'OCR_ROTATE': request.form.get('rotate') == 'on',
            'OCR_IMAGE_DPI': int(request.form.get('image_dpi', 0)) or None,
        }
        app.config.update(new_settings)
        ocr_processor.update_settings(**new_settings)
        flash('Settings updated successfully', 'success')
        return redirect(url_for('settings'))

    available_languages = config_validator.get_tesseract_languages()
    return render_template('settings.html', current_settings=app.config, available_languages=available_languages)

@app.errorhandler(413)
def too_large(e):
    flash('File too large. Maximum size is 16MB.', 'error')
    return redirect(url_for('index'))

@app.errorhandler(Exception)
def handle_error(e):
    logger.error(f"Unhandled error: {e}")
    flash('An unexpected error occurred', 'error')
    return redirect(url_for('index'))

if __name__ == '__main__':
    checks = config_validator.run_all_checks(app.config['OCR_LANGUAGE'])
    summary = config_validator.get_check_summary(checks)
    logger.info(f"System check: {summary['errors']} errors, {summary['warnings']} warnings")
    app.run(host='0.0.0.0', port=5000, debug=True)
