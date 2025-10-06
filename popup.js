// eBay Sales Tracker v4.0 - popup.js
// Manages the user interface and interactions for the extension's popup.

document.addEventListener('DOMContentLoaded', () => {
    const syncButton = document.getElementById('syncButton');
    const statusDiv = document.getElementById('status');

    syncButton.addEventListener('click', () => {
        statusDiv.textContent = 'Syncing...';
        syncButton.disabled = true;

        // Message background script to start the process
        chrome.runtime.sendMessage({ action: "syncData" }, response => {
            // This callback may not be invoked if the background script sends a message back asynchronously.
            // We will rely on the listener below for status updates.
            if (chrome.runtime.lastError) {
                statusDiv.textContent = 'Error initiating sync.';
                console.error(chrome.runtime.lastError.message);
                syncButton.disabled = false;
            }
        });
    });

    // Listen for status updates from the background script
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
        if (request.action === "updateStatus") {
            statusDiv.textContent = request.status;
            syncButton.disabled = false; // Re-enable button on completion or error
        }
    });
});