# Advanced OCR Application

This Python-based Flask application provides a user-friendly web interface for performing high-accuracy Optical Character Recognition (OCR) on PDF and image files. It integrates multiple OCR engines, allowing users to choose the best tool for their specific needs, and outputs a selectable PDF that preserves the original document's layout.

## Features

- **Multi-Format Support:** Process both PDF and common image formats (PNG, JPG, etc.).
- **Multiple OCR Engines:** Choose from a range of powerful OCR options:
    - **Tesseract OCR:** A robust, open-source engine.
    - **EasyOCR:** A user-friendly and highly accurate open-source library.
    - **Google Vision API:** A powerful cloud-based service for maximum accuracy.
    - **Adobe PDF Services API:** A high-fidelity service for converting scanned PDFs into searchable documents.
- **Selectable PDF Output:** The application generates a "sandwich" PDF, with the original image as a background and an invisible, selectable text layer on top, preserving the layout.
- **Simple Web Interface:** Easily upload files and select your desired OCR method.
- **Comprehensive Logging:** The application includes detailed logging to a file (`app.log`) for easy debugging and monitoring.

## Setup and Installation

### 1. Clone the Repository
```bash
git clone <repository_url>
cd advanced-ocr-application
```

### 2. Install System Dependencies

This application requires the Tesseract OCR engine to be installed on the system.

**For Debian/Ubuntu:**
```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr
```

**For other operating systems,** please refer to the official Tesseract installation guide.

### 3. Install Python Dependencies

It is recommended to use a Python virtual environment.

```bash
# Create and activate a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`

# Install the required Python packages
pip install -r requirements.txt
```

## Configuration for Cloud APIs

To use the **Google Vision API** and **Adobe PDF Services API**, you must configure your credentials.

### Google Vision API

1.  Create a Google Cloud Platform project and enable the Vision API.
2.  Create a service account and download the JSON key file.
3.  Set the `GOOGLE_APPLICATION_CREDENTIALS` environment variable to the absolute path of your JSON key file.

    **On Linux/macOS:**
    ```bash
    export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/keyfile.json"
    ```

    **On Windows:**
    ```bash
    set GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\your\keyfile.json"
    ```

### Adobe PDF Services API

1.  Create a free Adobe Developer account and create new credentials for the PDF Services API.
2.  You will receive a Client ID and a Client Secret.
3.  Set these values as environment variables.

    **On Linux/macOS:**
    ```bash
    export PDF_SERVICES_CLIENT_ID="your_client_id"
    export PDF_SERVICES_CLIENT_SECRET="your_client_secret"
    ```

    **On Windows:**
    ```bash
    set PDF_SERVICES_CLIENT_ID="your_client_id"
    set PDF_SERVICES_CLIENT_SECRET="your_client_secret"
    ```

If you do not set these credentials, the application will still run, but the cloud-based OCR options will return an error.

## How to Run and Use

### Running the Application

1.  Ensure all dependencies are installed and cloud credentials (if needed) are configured.
2.  Run the Flask application:
    ```bash
    python app.py
    ```
3.  Open your web browser and navigate to `http://127.0.0.1:5000`.

### Using the Interface

1.  Click "Choose a file to upload" and select a PDF or image file.
2.  Select your desired OCR method from the dropdown menu.
3.  Click "Extract Text".
4.  A loader will appear while the file is being processed.
5.  Once complete, the extracted text will be displayed on the page, and a button to download the selectable PDF will appear.

## OCR Method Comparison

| Method                  | Pros                                                              | Cons                                                 | Best For                                           |
| ----------------------- | ----------------------------------------------------------------- | ---------------------------------------------------- | -------------------------------------------------- |
| **Tesseract OCR**       | Free, open-source, good for clear printed text.                   | Less accurate on complex layouts or noisy images.    | Quick, free OCR on standard documents.             |
| **EasyOCR**             | Free, open-source, often more accurate than Tesseract.            | Can be slower; requires a large one-time model download. | A variety of fonts and languages.                  |
| **Google Vision API**   | Extremely high accuracy, great for handwriting and complex layouts. | Paid service, requires an internet connection.       | Maximum accuracy on challenging documents.         |
| **Adobe PDF Services**  | Highest fidelity for PDF-to-PDF conversion, preserves formatting. | Paid service, only works on PDF files.               | Creating a perfect, searchable copy of a scanned PDF. |

## Project Structure

- `app.py`: The main Flask application file that handles routing and orchestrates the OCR process.
- `ocr_processing.py`: Contains the functions for performing OCR with Tesseract, EasyOCR, and Google Vision.
- `pdf_generator.py`: Contains the function for creating the final selectable PDF.
- `adobe_ocr.py`: Contains the dedicated logic for the Adobe PDF Services API workflow.
- `logging_config.py`: Configures the application-wide logger.
- `requirements.txt`: A list of all Python dependencies.
- `templates/`: Contains the `index.html` template for the web interface.
- `static/`: Contains CSS, JavaScript, and image assets for the frontend.
- `uploads/`: Default directory where files are temporarily uploaded.
- `results/`: Default directory where the generated PDFs are saved.
- `app.log`: The log file where application events and errors are recorded.
