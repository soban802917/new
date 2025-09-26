chrome.runtime.onInstalled.addListener(() => {
  console.log("Ebay Order Counter extension installed.");
  // Initialize storage
  chrome.storage.local.set({ ebayOrderData: {} });
});

// Listener for messages from content script
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === "sendData") {
    console.log("Data received from content script:", request.data);
    const { profileName, items, url } = request.data;

    // Extract the filter status from the URL to keep data from different pages separate
    const urlParams = new URLSearchParams(new URL(url).search);
    const filterStatus = urlParams.get('filter') || 'status:ALL_ORDERS';

    chrome.storage.local.get('ebayOrderData', (result) => {
      let allData = result.ebayOrderData || {};

      // Ensure the profile entry exists
      if (!allData[profileName]) {
        allData[profileName] = {};
      }

      // Update the data for the specific filter
      allData[profileName][filterStatus] = items;

      // Save the updated data back to storage
      chrome.storage.local.set({ ebayOrderData: allData }, () => {
        console.log('Data saved:', allData);
        // After saving, send the new data to Google Sheets
        sendToGoogleSheet({ profileName, items });
      });
    });
    // Respond to the content script if needed
    sendResponse({ status: "success" });
  }
  // Keep the message channel open for asynchronous response
  return true;
});

function sendToGoogleSheet(data) {
  const webAppUrl = 'https://script.google.com/macros/s/AKfycbx9C5JPCnL3paXtrqdYqQc1_WBkSh2bFzcA4iGAE2-LtB4qlNz_K8COvg1q42_61gZ_jA/exec';

  fetch(webAppUrl, {
    method: 'POST',
    mode: 'no-cors', // Important: 'no-cors' is needed for sending data to Google Scripts from a Chrome extension
    cache: 'no-cache',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  })
  .then(response => console.log('Successfully sent data to Google Sheet.'))
  .catch(error => console.error('Error sending data to Google Sheet:', error));
}