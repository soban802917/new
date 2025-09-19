document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('upload-form');
    const submitBtn = document.getElementById('submit-btn');
    const loader = document.querySelector('.loader-container');
    const copyBtn = document.getElementById('copy-btn');
    const resultText = document.getElementById('result-text');
    const ocrMethodSelect = document.getElementById('ocr_method');
    const tesseractOptions = document.getElementById('tesseract-options');

    function toggleTesseractOptions() {
        if (ocrMethodSelect.value === 'tesseract') {
            tesseractOptions.style.display = 'block';
        } else {
            tesseractOptions.style.display = 'none';
        }
    }

    // Initial check on page load
    if (ocrMethodSelect) {
        toggleTesseractOptions();
        ocrMethodSelect.addEventListener('change', toggleTesseractOptions);
    }

    if (uploadForm) {
        uploadForm.addEventListener('submit', function(event) {
            const fileInput = document.getElementById('file');
            if (fileInput.files.length === 0) {
                return;
            }
            if (submitBtn && loader) {
                submitBtn.disabled = true;
                submitBtn.textContent = 'Processing...';
                loader.style.display = 'block';
            }
        });
    }

    if (copyBtn && resultText) {
        copyBtn.addEventListener('click', function() {
            navigator.clipboard.writeText(resultText.innerText).then(function() {
                const originalIcon = copyBtn.innerHTML;
                copyBtn.innerHTML = '&#10003;'; // Checkmark
                setTimeout(() => {
                    copyBtn.innerHTML = originalIcon;
                }, 2000);
            }, function(err) {
                console.error('Could not copy text: ', err);
                alert('Failed to copy text.');
            });
        });
    }

    const resultDiv = document.querySelector('.result');
    if (resultDiv) {
        resultDiv.scrollIntoView({ behavior: 'smooth' });
    }
});
