import os
import re
import tempfile
import subprocess
import shutil
from pathlib import Path
from typing import Optional, Dict, Any, List
from enum import Enum
import logging

import ocrmypdf
from PIL import Image
import pikepdf

class OCRMode(Enum):
    SKIP = "skip"
    FORCE = "force"
    REDO = "redo"

class CleanMode(Enum):
    NONE = "none"
    CLEAN = "clean"
    FINAL = "final"

class OCRProcessor:
    def __init__(self, temp_dir: Optional[str] = None):
        self.temp_dir = temp_dir or tempfile.gettempdir()
        self.logger = logging.getLogger(__name__)
        self.settings = {
            'language': 'eng', 'mode': OCRMode.SKIP, 'clean': CleanMode.NONE,
            'deskew': True, 'rotate': True, 'rotate_threshold': 14.0,
            'image_dpi': None, 'max_image_pixel': None, 'pages': None,
            'output_type': 'pdf', 'color_conversion_strategy': 'RGB', 'user_args': None
        }

    def update_settings(self, **kwargs):
        for key, value in kwargs.items():
            if key in self.settings:
                if key == 'mode' and isinstance(value, str): self.settings[key] = OCRMode(value)
                elif key == 'clean' and isinstance(value, str): self.settings[key] = CleanMode(value)
                else: self.settings[key] = value

    def is_image(self, mime_type: str) -> bool:
        return mime_type.startswith('image/')

    def has_alpha(self, image_path: str) -> bool:
        try:
            with Image.open(image_path) as im: return im.mode in ("RGBA", "LA")
        except: return False

    def remove_alpha(self, image_path: str) -> Path:
        no_alpha_image = Path(self.temp_dir) / "image-no-alpha.png"
        try:
            subprocess.run(["convert", "-alpha", "off", str(image_path), str(no_alpha_image)], check=True, capture_output=True)
            return no_alpha_image
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Failed to remove alpha: {e}")
            raise

    def get_dpi(self, image_path: str) -> Optional[int]:
        try:
            with Image.open(image_path) as im:
                dpi = im.info.get('dpi')
                if dpi: return round(dpi[0])
        except: pass
        return None

    def extract_text_from_pdf(self, pdf_path: str) -> Optional[str]:
        try:
            with tempfile.NamedTemporaryFile(mode='w+', dir=self.temp_dir, suffix='.txt') as tmp:
                result = subprocess.run(['pdftotext', '-q', '-layout', '-enc', 'UTF-8', pdf_path, tmp.name], capture_output=True, text=True)
                if result.returncode == 0:
                    with open(tmp.name, 'r', encoding='utf-8', errors='ignore') as f:
                        text = f.read().strip()
                    return self.post_process_text(text) if text else None
        except: pass
        return None

    def extract_metadata(self, document_path: str, mime_type: str) -> List[Dict[str, Any]]:
        metadata = []
        if mime_type == "application/pdf":
            try:
                with pikepdf.Pdf.open(document_path) as pdf:
                    meta = pdf.open_metadata()
                    for key, value in meta.items():
                        if isinstance(value, list): value = " ".join([str(e) for e in value])
                        value = str(value)
                        try:
                            match = re.match(r"\{(.*)\}(.*)", key)
                            if match:
                                metadata.append({
                                    "namespace": match.group(1),
                                    "key": match.group(2),
                                    "value": value,
                                })
                        except: pass
            except: pass
        return metadata

    def get_page_count(self, document_path: str, mime_type: str) -> Optional[int]:
        if mime_type == "application/pdf":
            try:
                with pikepdf.Pdf.open(document_path) as pdf: return len(pdf.pages)
            except: pass
        return None

    def post_process_text(self, text: str) -> str:
        if not text: return ""
        lines = text.split('\n')
        processed_lines = [' '.join(line.split()) for line in lines]
        return '\n'.join(processed_lines).strip()

    def construct_ocrmypdf_parameters(self, input_file: str, output_file: str, sidecar_file: Optional[str], mime_type: str) -> Dict[str, Any]:
        params = {
            'input_file': input_file, 'output_file': output_file, 'use_threads': True,
            'jobs': 1, 'language': self.settings['language'], 'output_type': self.settings['output_type'], 'progress_bar': False
        }

        if self.settings['mode'] == OCRMode.FORCE: params['force_ocr'] = True
        elif self.settings['mode'] == OCRMode.SKIP: params['skip_text'] = True
        elif self.settings['mode'] == OCRMode.REDO: params['redo_ocr'] = True

        if self.settings['clean'] == CleanMode.CLEAN: params['clean'] = True
        elif self.settings['clean'] == CleanMode.FINAL: params['clean_final'] = True

        if self.settings['deskew'] and self.settings['mode'] != OCRMode.REDO: params['deskew'] = True
        if self.settings['rotate']: params['rotate_pages'] = True

        if self.is_image(mime_type):
            if self.has_alpha(input_file): params['input_file'] = str(self.remove_alpha(input_file))
            dpi = self.get_dpi(input_file)
            if dpi: params['image_dpi'] = dpi

        return params

    def process_document(self, input_path: str, mime_type: str, output_path: Optional[str] = None) -> Dict[str, Any]:
        result = {'text': None, 'metadata': [], 'page_count': None, 'archive_path': None, 'error': None}
        try:
            if not Path(input_path).exists(): raise FileNotFoundError(f"Input file not found: {input_path}")

            result['metadata'] = self.extract_metadata(input_path, mime_type)
            result['page_count'] = self.get_page_count(input_path, mime_type)

            if mime_type == "application/pdf":
                existing_text = self.extract_text_from_pdf(input_path)
                has_text = existing_text and len(existing_text.strip()) > 50
                if self.settings['mode'] == OCRMode.SKIP and has_text and not output_path:
                    result['text'] = existing_text
                    return result

            with tempfile.NamedTemporaryFile(suffix='.pdf', dir=self.temp_dir, delete=False) as temp_output:
                temp_output_path = temp_output.name

            sidecar_path = None
            if not self.settings['pages']:
                sidecar_fd, sidecar_path = tempfile.mkstemp(suffix='.txt', dir=self.temp_dir)
                os.close(sidecar_fd)

            try:
                ocr_params = self.construct_ocrmypdf_parameters(input_path, temp_output_path, sidecar_path, mime_type)
                self.logger.info(f"Starting OCR processing for {input_path}")
                ocrmypdf.ocr(**ocr_params)

                if sidecar_path and Path(sidecar_path).exists():
                    with open(sidecar_path, 'r', encoding='utf-8', errors='ignore') as f:
                        extracted_text = f.read()
                    if extracted_text and "[OCR skipped on page" not in extracted_text:
                        result['text'] = self.post_process_text(extracted_text)
                    else: result['text'] = self.extract_text_from_pdf(temp_output_path)
                else: result['text'] = self.extract_text_from_pdf(temp_output_path)

                if output_path:
                    shutil.move(temp_output_path, output_path)
                    result['archive_path'] = output_path
                else: result['archive_path'] = temp_output_path

            finally:
                if sidecar_path and Path(sidecar_path).exists(): os.unlink(sidecar_path)

        except Exception as e:
            self.logger.error(f"Error processing document {input_path}: {e}")
            result['error'] = str(e)
            if mime_type == "application/pdf":
                fallback_text = self.extract_text_from_pdf(input_path)
                if fallback_text: result['text'] = fallback_text

        return result
