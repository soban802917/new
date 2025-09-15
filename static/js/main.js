document.addEventListener('DOMContentLoaded', () => {
    // --- Establish Socket.IO connection ---
    const socket = io();

    // --- DOM Element References ---
    const uploadForm = document.getElementById('upload-form');
    const fileInput = document.getElementById('file-input');
    const languageSelect = document.getElementById('language');
    const dropZone = document.getElementById('drop-zone');
    const uploadButton = document.getElementById('upload-btn');
    const fileNameDisplay = document.getElementById('file-name');

    const processingSection = document.getElementById('processing-section');
    const progressBar = document.getElementById('progress-bar');
    const statusText = document.getElementById('status-text');

    const resultSection = document.getElementById('result-section');
    const downloadLink = document.getElementById('download-link');

    let selectedFile = null;

    // --- UI State Management ---
    const setUIState = (state) => {
        switch (state) {
            case 'idle':
                uploadForm.reset();
                uploadButton.disabled = true;
                uploadButton.textContent = 'Upload and OCR';
                processingSection.classList.add('hidden');
                resultSection.classList.add('hidden');
                dropZone.classList.remove('dragover');
                fileNameDisplay.textContent = 'Drag & drop a PDF here, or click to select';
                selectedFile = null;
                break;
            case 'file-selected':
                uploadButton.disabled = false;
                fileNameDisplay.textContent = `Selected: ${selectedFile.name}`;
                break;
            case 'processing':
                uploadButton.disabled = true;
                uploadButton.textContent = 'Processing...';
                processingSection.classList.remove('hidden');
                resultSection.classList.add('hidden');
                progressBar.style.width = '0%';
                progressBar.classList.remove('bg-danger');
                progressBar.classList.add('bg-primary');
                statusText.textContent = 'Preparing to upload...';
                break;
            case 'success':
                uploadButton.textContent = 'Done!';
                processingSection.classList.add('hidden');
                resultSection.classList.remove('hidden');
                break;
            case 'error':
                uploadButton.disabled = false;
                uploadButton.textContent = 'Try Again';
                progressBar.style.width = '100%';
                progressBar.classList.remove('bg-primary');
                progressBar.classList.add('bg-danger');
                // Status text is set by the socket event
                break;
        }
    };

    // --- Event Listeners ---

    // 1. Drop Zone Click
    dropZone.addEventListener('click', () => fileInput.click());

    // 2. Drag and Drop Events
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0 && files[0].type === 'application/pdf') {
            selectedFile = files[0];
            setUIState('file-selected');
        }
    });

    // 3. File Input Change
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            selectedFile = fileInput.files[0];
            setUIState('file-selected');
        }
    });

    // 4. Form Submission
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!selectedFile || !socket.connected) {
            statusText.textContent = 'Error: No file selected or not connected to server.';
            return;
        }

        setUIState('processing');

        const formData = new FormData();
        formData.append('pdf', selectedFile);
        formData.append('language', languageSelect.value);
        formData.append('sid', socket.id); // Send client's SID to the server

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData,
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || 'Upload failed');
            }

            statusText.textContent = 'File uploaded. Starting OCR process...';

        } catch (error) {
            statusText.textContent = `Error: ${error.message}`;
            setUIState('error');
        }
    });

    // --- Socket.IO Event Handlers ---

    socket.on('connect', () => {
        console.log('Connected to server with SID:', socket.id);
        setUIState('idle'); // Reset UI on new connection
    });

    socket.on('progress', (data) => {
        if (processingSection.classList.contains('hidden')) {
            setUIState('processing');
        }
        statusText.textContent = data.status;
        progressBar.style.width = `${data.percent}%`;
    });

    socket.on('ocr_success', (data) => {
        downloadLink.href = data.download_link;
        statusText.textContent = data.status;
        setUIState('success');
    });

    socket.on('ocr_error', (data) => {
        statusText.textContent = `Error: ${data.status}`;
        setUIState('error');
    });

    socket.on('disconnect', () => {
        console.log('Disconnected from server.');
        statusText.textContent = 'Connection lost. Please refresh the page.';
        setUIState('error');
    });

    // --- Initial State ---
    setUIState('idle');
});
