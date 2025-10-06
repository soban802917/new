# Implementation Summary: eBay Sales Tracker v4.0

This document outlines the technical architecture and logic of the "eBay Sales Tracker v4.0 - Data Integrity Zenith" Chrome Extension.

## 1. Architecture Overview

The system is composed of three main components:
1.  **Content Script (`content.js`):** Injected into active eBay tabs to extract data.
2.  **Background Service Worker (`background.js`):** A persistent script that orchestrates communication between the UI, content script, and the backend.
3.  **Google Apps Script (Backend):** A user-deployed script that receives data and performs all the complex logic for data integrity (upserting, sorting).

The core architectural change in v4.0 is the complete removal of "Full Scraping Mode" and the mandate to use a single target Google Sheet named `today's-order`.

## 2. Backend Logic: Google Apps Script

The extension's primary value lies in the backend processing. The Google Apps Script is responsible for the following critical tasks, which are **not** handled by the extension itself:

-   **Sheet Validation:** On receiving data, the script first checks if a spreadsheet named `today's-order` exists. If not, it returns an error and stops. **It will not create the sheet automatically.**
-   **Upsert Logic (for Listings & Orders):**
    -   The script uses the `Listing ID` or `Order ID` as a unique key.
    -   It reads the existing data in the target sheet (`Listings`, `All Orders`, `Today's Orders`) and creates a map of existing IDs to their row numbers.
    -   When new data comes in, it iterates through each item. If an item's ID exists in the map, the script performs an **update** on the corresponding row.
    -   If the ID does not exist in the map, it performs an **insert** by appending a new row.
-   **Sorting Logic:**
    -   After every successful upsert operation, the script sorts the relevant sheet in descending order.
    -   `Listings` are sorted by `Sold Quantity`.
    -   `All Orders` and `Today's Orders` are sorted by `Sales Count`.
-   **Data Routing:** The script inspects the incoming JSON payload and routes the `salesData`, `listingsData`, `allOrdersData`, and `todaysOrdersData` arrays to their respective sheets within the `today's-order` workbook, creating the sheets if they don't exist.

## 3. Frontend Logic

### `content.js`
-   **Page Detection:** Uses `window.location.href` to determine which scraping logic to execute (`/sh/ovw`, `/sh/lst/active`, or `/sh/ord/*`).
-   **Data Consolidation:** Scrapes all relevant data from the current page. Every record from every data type has a `Profile-ID` column added.
-   **"Today's Orders" Filter:** On an orders page, it scrapes all visible orders into `allOrdersData`. It then applies a filter by comparing the `Date Sold` string to the current system date, and pushes matching rows into a separate `todaysOrdersData` array.
-   **Communication:** Bundles the four data arrays into a single payload object and sends it to `background.js` via `chrome.runtime.sendMessage`.

### `background.js`
-   **Sync Trigger:** Listens for the `syncData` message from `popup.js`.
-   **Script Injection:** On receiving the trigger, it uses `chrome.scripting.executeScript` to inject `content.js` into the active tab.
-   **Payload Forwarding:** Listens for the `sendData` message from `content.js`.
-   **Targeting:** It receives the data payload, adds the mandatory `targetSheet: 'today\'s-order'` property, and sends the final, unified JSON object to the `SERVER_URL` via a `fetch` POST request.

### `popup.js` & `popup.html`
-   **Simplified UI:** The HTML contains only a single "Sync Data" button and a status display area. All UI elements related to "Full Scraping Mode" have been removed.
-   **Interaction Logic:** `popup.js` sends a message to `background.js` to initiate the sync and listens for status update messages to display feedback to the user (e.g., "Syncing...", "Sync successful!", "Error...").