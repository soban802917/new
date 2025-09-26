function doPost(e) {
  try {
    // Get the active spreadsheet and the sheet named "Sheet1"
    // IMPORTANT: Make sure your sheet is named "Sheet1" or change the name here.
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName("Sheet1");

    // Parse the incoming data from the Chrome extension
    const data = JSON.parse(e.postData.contents);
    const { profileName, items } = data;
    const timestamp = new Date();

    // The data is an object where keys are item IDs and values are counts.
    // We will add a new row for each item.
    for (const itemId in items) {
      const count = items[itemId];
      // Append a new row with timestamp, profile name, item ID, and count
      sheet.appendRow([timestamp, profileName, itemId, count]);
    }

    // Return a success response
    return ContentService.createTextOutput(JSON.stringify({ "status": "success" })).setMimeType(ContentService.MimeType.JSON);
  } catch (error) {
    // Return an error response if something goes wrong
    return ContentService.createTextOutput(JSON.stringify({ "status": "error", "message": error.toString() })).setMimeType(ContentService.MimeType.JSON);
  }
}

// Optional: A simple function to set up the sheet with headers
function setup() {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName("Sheet1");
  // Check if headers are already present
  if (sheet.getRange("A1").getValue() === "") {
    sheet.getRange("A1:D1").setValues([["Timestamp", "Profile Name", "Item ID", "Count"]]);
  }
}