import os
import uuid
import logging
from threading import Lock
from flask import Flask, render_template, request, send_from_directory, jsonify
from flask_socketio import SocketIO
import ocrmypdf
import pikepdf

# --- Pre-emptive Setup ---
# It's good practice to suppress noisy library logs for a cleaner console output.
# We'll only show warnings and errors from ocrmypdf.
logging.getLogger('ocrmypdf').setLevel(logging.WARNING)
logging.getLogger('pikepdf').setLevel(logging.WARNING)

# --- App Initialization and Configuration ---
app = Flask(__name__)
# Using gevent is a performance best practice for Flask-SocketIO
socketio = SocketIO(app, async_mode='gevent')

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SECRET_KEY'] = 'ocrmypdf-web-app-secret-key' # A more descriptive, albeit still example, key

# Ensure the upload folder exists on startup.
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# --- Helper Functions and Classes ---

def allowed_file(filename):
    """Checks if the uploaded file has a .pdf extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

class SocketIOProgress:
    """
    A tqdm-compatible progress bar that wraps progress reporting
    and emits it via Socket.IO events to a specific client room (sid).
    """
    def __init__(self, sid, total):
        self.sid = sid
        self.total = total
        self.n = 0
        self.lock = Lock()

    def update(self, n=1):
        """Called by ocrmypdf for each page processed."""
        with self.lock:
            self.n += n
            # Calculate percentage and emit to the client
            percent = int((self.n / self.total) * 100) if self.total > 0 else 0
            socketio.emit('progress', {
                'status': f'Processing page {self.n} of {self.total}...',
                'percent': percent
            }, room=self.sid)

    def __enter__(self):
        """Allows the class to be used in a 'with' statement."""
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """Called when exiting the 'with' block."""
        pass


# --- Background OCR Task ---

def run_ocr_task(sid, input_path, output_path, language):
    """
    The main OCR function that runs in a background thread.
    It handles the OCR process, progress reporting, and error handling.
    """
    socketio.emit('progress', {'status': 'Preparing to OCR...', 'percent': 0}, room=sid)

    try:
        # Step 1: Get total page count for accurate progress reporting using pikepdf
        try:
            with pikepdf.open(input_path) as pdf:
                total_pages = len(pdf.pages)
        except Exception:
            total_pages = 1  # Fallback for any issue reading the PDF

        # Step 2: Run the OCR process with the custom progress bar
        with SocketIOProgress(sid, total=total_pages) as progress_bar:
            ocrmypdf.ocr(
                input_path,
                output_path,
                language=language,
                progress_bar=progress_bar,
                deskew=True,  # Deskewing can improve OCR quality
            )

        # Step 3: Emit success event with download link
        output_filename = os.path.basename(output_path)
        socketio.emit('ocr_success', {
            'status': 'OCR Completed Successfully!',
            'download_link': f'/uploads/{output_filename}'
        }, room=sid)

    # Step 4: Handle specific and general exceptions
    except ocrmypdf.exceptions.EncryptedPdfError:
        socketio.emit('ocr_error', {'status': 'The selected PDF is encrypted. Please provide a decrypted file.'}, room=sid)
    except ocrmypdf.exceptions.PriorOcrFoundError:
        socketio.emit('ocr_error', {'status': "This PDF already has a text layer. Use the 'Force OCR' option to re-process."}, room=sid)
    except Exception as e:
        app.logger.error(f"An unexpected error occurred for SID {sid}: {e}", exc_info=True)
        socketio.emit('ocr_error', {'status': f'An unexpected server error occurred. Please check the logs.'}, room=sid)
    finally:
        # Step 5: Clean up the original uploaded file to save space
        try:
            os.remove(input_path)
        except OSError as e:
            app.logger.error(f"Error removing input file {input_path}: {e}")


# --- Flask Routes ---

@app.route('/')
def index():
    """Serves the main index.html page."""
    # Provide a curated list of common Tesseract languages to the frontend.
    # The key is the Tesseract code, and the value is the human-readable name.
    supported_languages = {
        'eng': 'English', 'spa': 'Spanish', 'fra': 'French', 'deu': 'German',
        'chi_sim': 'Chinese (Simplified)', 'jpn': 'Japanese', 'kor': 'Korean',
        'rus': 'Russian', 'ara': 'Arabic', 'por': 'Portuguese', 'ita': 'Italian'
    }
    return render_template('index.html', languages=supported_languages)

@app.route('/upload', methods=['POST'])
def upload_and_process_pdf():
    """
    Handles the AJAX file upload. It saves the file with a unique name
    and spawns the background OCR task.
    """
    # The client's unique Socket.IO session ID is sent with the upload request
    sid = request.form.get('sid')
    if not sid:
        return jsonify({'error': 'Session ID is missing.'}), 400

    if 'pdf' not in request.files:
        return jsonify({'error': 'No file part in the request.'}), 400

    file = request.files['pdf']
    language = request.form.get('language', 'eng') # Default to English

    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400

    if file and allowed_file(file.filename):
        # Generate unique filenames to prevent conflicts and race conditions
        unique_id = str(uuid.uuid4())
        input_filename = f"{unique_id}.pdf"
        output_filename = f"{unique_id}_output.pdf"

        input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_filename)
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)

        file.save(input_path)

        # Start the long-running OCR task in the background
        socketio.start_background_task(
            target=run_ocr_task,
            sid=sid,
            input_path=input_path,
            output_path=output_path,
            language=language
        )

        # Immediately respond to the client so the UI can update
        return jsonify({'message': 'File uploaded successfully. OCR process started.'}), 202

    return jsonify({'error': 'Invalid file type. Please upload a PDF.'}), 400

@app.route('/uploads/<filename>')
def download_file(filename):
    """Serves the processed, downloadable PDF files."""
    return send_from_directory(directory=app.config['UPLOAD_FOLDER'], path=filename, as_attachment=True)


# --- Socket.IO Event Handlers ---

@socketio.on('connect')
def handle_connect():
    """Logs when a new client connects."""
    print(f'Client connected with SID: {request.sid}')

@socketio.on('disconnect')
def handle_disconnect():
    """Logs when a client disconnects."""
    print(f'Client disconnected with SID: {request.sid}')

# --- Main Execution ---
if __name__ == '__main__':
    print("Starting Flask-SocketIO server...")
    # Use socketio.run for development to enable WebSocket support
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
