# eBay Sales Tracker v4.0 - Features

This version focuses on providing a professional-grade, reliable data tracking system by prioritizing data integrity and ease of use.

### 1. **Zero-Duplication, Update-in-Place Data Integrity System**
This is the core feature of the extension. Powered by a sophisticated Google Apps Script backend, the system ensures that your Listings and Orders data is never duplicated.
- **Upsert Logic:** When you sync, the system checks if a Listing ID or Order ID already exists in your Google Sheet. If it does, it updates the existing row with the latest data (like `Sold Count` or `Views`). If it's a new ID, it appends a new row.
- **Result:** A clean, accurate, and professional dataset you can rely on for analysis.

### 2. **Automated Data Sorting**
To keep your most important data front-and-center, the backend script automatically sorts your sheets after every sync.
- **Listings:** Sorted by the highest `Sold Quantity`.
- **Orders (All & Today's):** Sorted by the highest `Sales Count`.

### 3. **Single, Unified Data Target**
All data—Sales, Listings, All Orders, and Today's Orders—is sent to a single, mandatory Google Sheet named `today's-order`. This simplifies setup and ensures all your data is in one predictable location.

### 4. **Consolidated One-Click Sync**
The simplified UI removes all complexity. A single "Sync Data" button intelligently detects which eBay page you are on and extracts the relevant data.

### 5. **Dedicated "Today's Orders" Filter**
The extension automatically identifies and extracts orders that were sold *today*, placing them in a separate `Today's Orders` data sheet for easy daily tracking.

### 6. **Robust Backend Validation**
The Google Apps Script includes error handling to verify that the `today's-order` sheet exists before attempting to write data, preventing data loss from misconfiguration. The script will **not** create the sheet for the user, enforcing the setup requirement.