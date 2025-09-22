// Enhanced JavaScript functionality
document.addEventListener('DOMContentLoaded', function() {
    initializeDragAndDrop();
    loadLanguages();
    setupFormValidation();
    initializeAnimations();
});

function initializeDragAndDrop() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');

    if (uploadArea && fileInput) {
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        ['dragenter', 'dragover'].forEach(eventName => {
            uploadArea.addEventListener(eventName, () => uploadArea.classList.add('dragover'), false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, () => uploadArea.classList.remove('dragover'), false);
        });

        uploadArea.addEventListener('drop', function(e) {
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files.length > 0) {
                fileInput.files = files;
                updateFileDisplay(files[0]);
            }
        }, false);

        fileInput.addEventListener('change', function() {
            if (this.files.length > 0) updateFileDisplay(this.files[0]);
        });
    }
}

function updateFileDisplay(file) {
    const displayElement = document.getElementById('file-display');
    if (displayElement && file) {
        displayElement.innerHTML = `
            <i class="bi bi-file-earmark-text text-primary"></i>
            <strong>${file.name}</strong><br>
            <small class="text-muted">${(file.size / 1024 / 1024).toFixed(2)} MB</small>
        `;
    }
}

function loadLanguages() {
    fetch('/languages')
        .then(response => response.json())
        .then(data => {
            const select = document.getElementById('ocr_language');
            if (select && data.languages) {
                select.innerHTML = '';
                data.languages.forEach(lang => {
                    const option = document.createElement('option');
                    option.value = lang;
                    option.textContent = getLanguageName(lang);
                    if (lang === data.current) option.selected = true;
                    select.appendChild(option);
                });
            }
        })
        .catch(error => console.warn('Could not load language list:', error));
}

function getLanguageName(code) {
    const languageNames = {
        'eng': 'English', 'fra': 'French', 'deu': 'German', 'spa': 'Spanish',
        'ita': 'Italian', 'por': 'Portuguese', 'rus': 'Russian',
        'chi_sim': 'Chinese (Simplified)', 'chi_tra': 'Chinese (Traditional)',
        'jpn': 'Japanese', 'kor': 'Korean', 'ara': 'Arabic', 'hin': 'Hindi'
    };
    return languageNames[code] || code.toUpperCase();
}

function setupFormValidation() {
    const form = document.getElementById('upload-form');
    if (form) {
        form.addEventListener('submit', function(e) {
            const fileInput = document.getElementById('file-input');
            if (!fileInput.files.length) {
                e.preventDefault();
                alert('Please select a file to upload.');
                return false;
            }

            const file = fileInput.files[0];
            const maxSize = 16 * 1024 * 1024;
            if (file.size > maxSize) {
                e.preventDefault();
                alert('File size too large. Maximum size is 16MB.');
                return false;
            }

            const submitBtn = this.querySelector('button[type="submit"]');
            submitBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Processing...';
            submitBtn.disabled = true;
        });
    }
}

function initializeAnimations() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) entry.target.classList.add('fade-in');
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('.card, .btn').forEach(el => {
        el.classList.add('fade-up');
        observer.observe(el);
    });
}

// Progress tracking for results page
function trackProgress(taskId) {
    if (!taskId) return;

    const progressInterval = setInterval(() => {
        fetch(`/api/progress/${taskId}`)
            .then(response => response.json())
            .then(progress => {
                updateProgressUI(progress);
                if (progress >= 100) clearInterval(progressInterval);
            })
            .catch(error => console.error('Progress tracking error:', error));
    }, 1000);
}

function updateProgressUI(progress) {
    const progressBar = document.getElementById('progress-bar');
    const progressText = document.getElementById('progress-text');
    if (progressBar) progressBar.style.width = `${progress}%`;
    if (progressText) progressText.textContent = `${progress}% Complete`;
}
