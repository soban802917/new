# Setup Guide: eBay Sales Tracker v4.0

Follow these steps carefully to configure the backend for the eBay Sales Tracker extension. This process involves creating a Google Sheet and deploying a custom Google Apps Script that will handle your data with our unique upsert and sorting logic.

## Step 1: Create Your Google Sheet

1.  Go to [sheets.google.com](https://sheets.google.com).
2.  Create a new, blank spreadsheet.
3.  **Crucially, rename the spreadsheet to `today's-order`**. The script will not work if the name does not match exactly.
4.  Within this spreadsheet, you do **not** need to create any initial tabs or headers. The script will manage the necessary sheets (`Sales`, `Listings`, `All Orders`, `Today's Orders`).

## Step 2: Create and Deploy the Google Apps Script

1.  With your `today's-order` spreadsheet open, click on **Extensions -> Apps Script**. This will open a new tab with the script editor.
2.  **Delete** any boilerplate code in the `Code.gs` file (e.g., `function myFunction() {}`).
3.  **Copy and paste the entire script below** into the `Code.gs` editor.

---

### **Google Apps Script Code (Copy This)**

```javascript
const doc = SpreadsheetApp.getActiveSpreadsheet();

function doPost(e) {
  try {
    // Enhanced Validation: Ensure the script is running in the correct spreadsheet file.
    const requiredSheetName = "today's-order";
    if (doc.getName() !== requiredSheetName) {
      throw new Error(`CRITICAL: Script is in the wrong spreadsheet. Expected '${requiredSheetName}', but found '${doc.getName()}'.`);
    }

    const data = JSON.parse(e.postData.contents);

    if (data.salesData && data.salesData.length > 0) {
      const sheet = getOrCreateSheet("Sales");
      const headers = Object.keys(data.salesData[0]);
      appendData(sheet, headers, data.salesData);
    }

    if (data.listingsData && data.listingsData.length > 0) {
      const sheet = getOrCreateSheet("Listings");
      const headers = Object.keys(data.listingsData[0]);
      upsertData(sheet, headers, data.listingsData, "Listing ID", 4); // Sort by "Sold Quantity"
    }

    if (data.allOrdersData && data.allOrdersData.length > 0) {
      const sheet = getOrCreateSheet("All Orders");
      const headers = Object.keys(data.allOrdersData[0]);
      upsertData(sheet, headers, data.allOrdersData, "Order ID", 5); // Sort by "Sales Count"
    }

    if (data.todaysOrdersData && data.todaysOrdersData.length > 0) {
      const sheet = getOrCreateSheet("Today's Orders");
      const headers = Object.keys(data.todaysOrdersData[0]);
      upsertData(sheet, headers, data.todaysOrdersData, "Order ID", 5); // Sort by "Sales Count"
    }

    return ContentService.createTextOutput(JSON.stringify({ "status": "success", "message": "Data processed" })).setMimeType(ContentService.MimeType.JSON);
  } catch (error) {
    return ContentService.createTextOutput(JSON.stringify({ "status": "error", "message": error.toString() })).setMimeType(ContentService.MimeType.JSON);
  }
}

function getOrCreateSheet(sheetName) {
    let sheet = doc.getSheetByName(sheetName);
    if (!sheet) {
        sheet = doc.insertSheet(sheetName);
    }
    return sheet;
}

function appendData(sheet, headers, data) {
  const currentData = sheet.getDataRange().getValues();
  if (currentData.length === 0) {
    sheet.appendRow(headers);
  }
  const rows = data.map(row => headers.map(header => row[header]));
  sheet.getRange(sheet.getLastRow() + 1, 1, rows.length, headers.length).setValues(rows);
}

function upsertData(sheet, headers, data, uniqueKey, sortColumnIndex) {
  let range = sheet.getDataRange();
  let values = range.getValues();

  // If sheet is empty, set headers
  if (values.length === 0 || values[0].join("").length === 0) {
      sheet.appendRow(headers);
      values = [headers];
  }

  const headerRow = values[0];
  const uniqueKeyIndex = headerRow.indexOf(uniqueKey);

  if (uniqueKeyIndex === -1) {
    throw new Error(`Unique key "${uniqueKey}" not found in sheet headers.`);
  }

  const existingDataMap = new Map();
  for (let i = 1; i < values.length; i++) {
      existingDataMap.set(values[i][uniqueKeyIndex], i + 1); // Store row number
  }

  const newRows = [];
  const updatedRows = [];

  data.forEach(item => {
    const key = item[uniqueKey];
    const rowData = headers.map(h => item[h]);
    if (existingDataMap.has(key)) {
      // Update existing row
      const rowIndex = existingDataMap.get(key);
      sheet.getRange(rowIndex, 1, 1, rowData.length).setValues([rowData]);
    } else {
      // Add to new rows to be appended
      newRows.push(rowData);
    }
  });

  if (newRows.length > 0) {
    sheet.getRange(sheet.getLastRow() + 1, 1, newRows.length, newRows[0].length).setValues(newRows);
  }

  // Sort the sheet after upserting
  const dataRange = sheet.getRange(2, 1, sheet.getLastRow() - 1, sheet.getLastColumn());
  dataRange.sort({ column: sortColumnIndex, ascending: false });
}

```

---

## Step 3: Deploy the Script as a Web App

1.  **Save the script** by clicking the floppy disk icon.
2.  Click the blue **Deploy** button in the top-right corner and select **New deployment**.
3.  Click the gear icon next to "Select type" and choose **Web app**.
4.  In the "Deployment configuration" screen, fill out these details:
    *   **Description:** `eBay Sales Tracker v4.0 Backend`
    *   **Execute as:** `Me (your email address)`
    *   **Who has access:** `Anyone` (This is required for the extension to communicate with the script. The URL is secret and unguessable.)
5.  Click **Deploy**.
6.  **Authorize access:** Google will ask you to review and authorize the script's permissions. Follow the prompts. You may see a "Google hasn't verified this app" warning. Click **Advanced**, then **Go to [Your Project Name] (unsafe)**. This is expected behavior for your own scripts. Grant the permissions.
7.  After a successful deployment, you will be shown a **Deployment ID** and a **Web app URL**. **Copy the Web app URL**. It will look something like this: `https://script.google.com/macros/s/xxxxxxxxxxxxxxxxxxxxxxxxxxxx/exec`.

## Step 4: Configure the Chrome Extension

1.  Open the `background.js` file in the extension's source code.
2.  Find the line starting with `const SERVER_URL = ...`.
3.  **Replace the entire placeholder URL** (`"https://script.google.com/macros/s/YOUR_APPS_SCRIPT_ID/exec"`) with the full Web app URL you copied in the previous step.
4.  Save the `background.js` file.

You have now successfully configured the extension! You can load it into Chrome using "Load unpacked" on the `chrome://extensions` page.