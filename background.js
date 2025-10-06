// eBay Sales Tracker v4.0 - background.js
// Manages data synchronization with the backend Google Apps Script.

const SERVER_URL = "https://script.google.com/macros/s/YOUR_APPS_SCRIPT_ID/exec"; // IMPORTANT: User must replace this URL.

// A single listener to handle all incoming messages.
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  // 1. Handle the request from the popup to initiate a sync.
  if (request.action === "syncData") {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs && tabs.length > 0) {
        chrome.scripting.executeScript({
          target: { tabId: tabs[0].id },
          files: ["content.js"],
        });
      } else {
        console.error("No active tab found to inject content script.");
        chrome.runtime.sendMessage({ action: "updateStatus", status: "Error: No active tab found." });
      }
    });
    return true; // Keep the message channel open for a potential async response.
  }

  // 2. Handle the data payload from the content script.
  if (request.action === "sendData") {
    console.log("Background script received data from content script:", request.payload);

    // Add the targetSheet property to the payload as per the directive.
    const payloadWithTarget = {
      ...request.payload,
      targetSheet: "today's-order",
    };

    // Send the consolidated data to the backend Google Apps Script.
    fetch(SERVER_URL, {
      method: 'POST',
      mode: 'cors',
      cache: 'no-cache',
      credentials: 'omit',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payloadWithTarget),
    })
    .then(response => {
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return response.json();
    })
    .then(data => {
      console.log("Backend response:", data);
      sendResponse({ status: "success", data: data });
      // Notify the user of success via the popup.
      chrome.runtime.sendMessage({ action: "updateStatus", status: "Sync successful!" });
    })
    .catch(error => {
      console.error("Error sending data to backend:", error);
      sendResponse({ status: "error", message: error.toString() });
      // Notify the user of the error via the popup.
      chrome.runtime.sendMessage({ action: "updateStatus", status: `Error: ${error.message}` });
    });

    return true; // Indicates that the response is sent asynchronously.
  }
});