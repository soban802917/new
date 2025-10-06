# eBay Sales Tracker v4.0 - Data Integrity Zenith

Welcome to the eBay Sales Tracker, a production-ready Chrome Extension designed for professional sellers who demand data accuracy.

This tool guarantees zero data duplication for your critical sales, listing, and order information. It achieves this through a sophisticated backend data handling system, ensuring that every record is unique and your data sheet remains clean, sorted, and easy to analyze.

## Core Feature: Zero-Duplication Data System

The cornerstone of this extension is its **Update-in-Place Data Integrity System**. Instead of simply appending new data, which can lead to duplicate entries, this system intelligently "upserts" information for Listings and Orders.

- **If a Listing ID or Order ID already exists:** The system updates the existing row with the latest information (e.g., a new sold count).
- **If the ID is new:** A new row is appended.

After every update, the data is automatically sorted by the highest `Sold Count` or `Sales Count`, keeping your most important items at the top. This advanced logic is handled by a powerful Google Apps Script on the backend, which you will install in your own Google Sheet.

## Key Features

- **One-Click Sync:** Extract and sync sales, listings, and order data from any relevant eBay page with a single click.
- **Unified Data Target:** All data is consolidated into a single, mandatory Google Sheet named `today's-order`.
- **Automated Sorting:** Your data is always sorted to show the most active listings and orders first.
- **Error Handling:** The system includes validation to ensure the target sheet exists, preventing accidental data loss.

For detailed setup instructions, please see the [SETUP_GUIDE.md](SETUP_GUIDE.md).