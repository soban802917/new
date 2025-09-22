import shutil
import subprocess
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class SystemCheck:
    level: str
    message: str
    code: Optional[str] = None

class ConfigValidator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def get_tesseract_languages(self) -> List[str]:
        try:
            tesseract_path = shutil.which("tesseract")
            if not tesseract_path:
                return []
            result = subprocess.run([tesseract_path, "--list-langs"], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')[1:]
                return [lang.strip() for lang in lines if lang.strip()]
            return []
        except Exception as e:
            self.logger.error(f"Error getting Tesseract languages: {e}")
            return []

    def check_tesseract_installation(self) -> SystemCheck:
        tesseract_path = shutil.which("tesseract")
        if not tesseract_path:
            return SystemCheck('error', 'Tesseract OCR is not installed or not in PATH.', 'TESSERACT_NOT_FOUND')
        try:
            result = subprocess.run([tesseract_path, "--version"], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                version_info = result.stdout.split('\n')[0]
                return SystemCheck('info', f'Tesseract found: {version_info}', 'TESSERACT_OK')
            return SystemCheck('error', f'Tesseract installation appears broken: {result.stderr}', 'TESSERACT_BROKEN')
        except Exception as e:
            return SystemCheck('error', f'Error testing Tesseract: {e}', 'TESSERACT_ERROR')

    def check_pdftotext_installation(self) -> SystemCheck:
        pdftotext_path = shutil.which("pdftotext")
        if not pdftotext_path:
            return SystemCheck('warning', 'pdftotext is not installed. PDF text extraction fallback will not be available.', 'PDFTOTEXT_NOT_FOUND')
        try:
            result = subprocess.run([pdftotext_path, "-v"], capture_output=True, text=True, timeout=5)
            if "pdftotext version" in result.stderr.lower():
                return SystemCheck('info', f'pdftotext found: {result.stderr.split(chr(10))[0]}', 'PDFTOTEXT_OK')
            return SystemCheck('warning', 'pdftotext found but version check failed', 'PDFTOTEXT_UNKNOWN')
        except Exception as e:
            return SystemCheck('warning', f'Error testing pdftotext: {e}', 'PDFTOTEXT_ERROR')

    def check_imagemagick_installation(self) -> SystemCheck:
        convert_path = shutil.which("convert")
        if not convert_path:
            return SystemCheck('warning', 'ImageMagick convert is not installed.', 'CONVERT_NOT_FOUND')
        try:
            result = subprocess.run([convert_path, "-version"], capture_output=True, text=True, timeout=5)
            if result.returncode == 0 and "imagemagick" in result.stdout.lower():
                return SystemCheck('info', f'ImageMagick found: {result.stdout.split(chr(10))[0]}', 'CONVERT_OK')
            return SystemCheck('warning', 'convert command found but may not be ImageMagick', 'CONVERT_UNKNOWN')
        except Exception as e:
            return SystemCheck('warning', f'Error testing ImageMagick: {e}', 'CONVERT_ERROR')

    def check_ocr_language(self, language: str) -> SystemCheck:
        if not language:
            return SystemCheck('warning', 'No OCR language specified. Will default to English.', 'NO_LANGUAGE_SPECIFIED')
        installed_langs = self.get_tesseract_languages()
        if not installed_langs:
            return SystemCheck('error', 'Cannot check OCR language availability.', 'LANGUAGE_CHECK_FAILED')
        specified_langs = [lang.strip() for lang in language.split('+')]
        missing_langs = [lang for lang in specified_langs if lang not in installed_langs]
        if missing_langs:
            return SystemCheck('error', f'OCR language(s) not installed: {", ".join(missing_langs)}', 'LANGUAGE_NOT_AVAILABLE')
        return SystemCheck('info', f'OCR language(s) available: {", ".join(specified_langs)}', 'LANGUAGE_OK')

    def check_python_dependencies(self) -> List[SystemCheck]:
        checks = []
        required_packages = [('ocrmypdf', 'OCRmyPDF'), ('PIL', 'Pillow'), ('pikepdf', 'pikepdf'), ('flask', 'Flask')]
        for package, display_name in required_packages:
            try:
                __import__(package)
                checks.append(SystemCheck('info', f'{display_name} is available', f'{package.upper()}_OK'))
            except ImportError:
                checks.append(SystemCheck('error', f'{display_name} is not installed', f'{package.upper()}_MISSING'))
        return checks

    def run_all_checks(self, ocr_language: str = "eng") -> List[SystemCheck]:
        checks = []
        checks.append(self.check_tesseract_installation())
        checks.append(self.check_pdftotext_installation())
        checks.append(self.check_imagemagick_installation())
        checks.append(self.check_ocr_language(ocr_language))
        checks.extend(self.check_python_dependencies())
        return checks

    def get_check_summary(self, checks: List[SystemCheck]) -> Dict[str, Any]:
        summary = {
            'total': len(checks),
            'errors': len([c for c in checks if c.level == 'error']),
            'warnings': len([c for c in checks if c.level == 'warning']),
            'info': len([c for c in checks if c.level == 'info']),
            'status': 'ok'
        }
        if summary['errors'] > 0: summary['status'] = 'error'
        elif summary['warnings'] > 0: summary['status'] = 'warning'
        return summary

def get_default_config() -> Dict[str, Any]:
    return {
        'OCR_LANGUAGE': 'eng',
        'OCR_MODE': 'skip',
        'OCR_CLEAN': 'none',
        'OCR_DESKEW': True,
        'OCR_ROTATE': True,
        'OCR_ROTATE_THRESHOLD': 14.0,
        'OCR_IMAGE_DPI': None,
        'OCR_MAX_IMAGE_PIXEL': None,
        'OCR_PAGES': None,
        'OCR_OUTPUT_TYPE': 'pdf',
        'OCR_COLOR_CONVERSION': 'RGB',
        'UPLOAD_FOLDER': 'uploads',
        'TEMP_FOLDER': 'temp',
        'MAX_CONTENT_LENGTH': 16 * 1024 * 1024,
        'ALLOWED_EXTENSIONS': {'pdf', 'jpg', 'jpeg', 'png', 'tiff', 'tif', 'bmp', 'gif', 'webp', 'heic'}
    }

def validate_file_extension(filename: str, allowed_extensions: set) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

def get_mime_type_from_extension(filename: str) -> Optional[str]:
    if not filename or '.' not in filename: return None
    ext = filename.rsplit('.', 1)[1].lower()
    mime_types = {
        'pdf': 'application/pdf', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png',
        'tiff': 'image/tiff', 'tif': 'image/tiff', 'bmp': 'image/bmp', 'gif': 'image/gif',
        'webp': 'image/webp', 'heic': 'image/heic'
    }
    return mime_types.get(ext)
