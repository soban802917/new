// eBay Sales Tracker v4.0 - content.js
// Extracts data from eBay pages and sends it to the background script.

(async () => {
    const getProfileId = () => {
        const profileElement = document.querySelector('.page-header .profile-name');
        return profileElement ? profileElement.innerText.trim() : 'N/A';
    };

    const profileId = getProfileId();
    const url = window.location.href;
    let payload = {
        profileId: profileId,
        salesData: [],
        listingsData: [],
        allOrdersData: [],
        todaysOrdersData: []
    };

    // 1. Sales Overview Page (/sh/ovw)
    if (url.includes('/sh/ovw')) {
        const salesContainer = document.querySelector('div.performance-summary-panel');
        if (salesContainer) {
            const extractSales = (title) => {
                const el = salesContainer.querySelector(`div[data-title="${title}"] .money`);
                return el ? el.innerText.trim() : 'N/A';
            };
            payload.salesData.push({
                "Profile-ID": profileId,
                "Metric": "Today's Sales",
                "Value": extractSales("Today's sales")
            });
            payload.salesData.push({
                "Profile-ID": profileId,
                "Metric": "7-Day Sales",
                "Value": extractSales("7-day sales")
            });
            payload.salesData.push({
                "Profile-ID": profileId,
                "Metric": "30-Day Sales",
                "Value": extractSales("30-day sales")
            });
            payload.salesData.push({
                "Profile-ID": profileId,
                "Metric": "90-Day Sales",
                "Value": extractSales("90-day sales")
            });
        }
    }

    // 2. Active Listings Page (/sh/lst/active)
    else if (url.includes('/sh/lst/active')) {
        const rows = document.querySelectorAll('table.ebay-data-table tbody tr');
        rows.forEach(row => {
            const cells = row.querySelectorAll('td');
            if (cells.length >= 7) {
                payload.listingsData.push({
                    "Profile-ID": profileId,
                    "Listing ID": cells[1]?.querySelector('div > span')?.innerText.trim() || 'N/A',
                    "Title": cells[1]?.querySelector('div > a')?.innerText.trim() || 'N/A',
                    "Price": cells[2]?.innerText.trim() || 'N/A',
                    "Sold Quantity": cells[3]?.innerText.trim() || 'N/A',
                    "Views": cells[5]?.innerText.trim() || 'N/A',
                    "Listing Status": cells[6]?.innerText.trim() || 'N/A'
                });
            }
        });
    }

    // 3. Orders Page (/sh/ord/*)
    else if (url.includes('/sh/ord/')) {
        const rows = document.querySelectorAll('table.ebay-data-table tbody tr');
        const today = new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });

        rows.forEach(row => {
            const cells = row.querySelectorAll('td');
            if (cells.length >= 6) {
                const orderData = {
                    "Profile-ID": profileId,
                    "Order ID": cells[1]?.querySelector('a')?.innerText.trim() || 'N/A',
                    "Item ID": cells[0]?.querySelector('span.item-id')?.innerText.replace('Item ID: ', '').trim() || 'N/A',
                    "Order Total": cells[4]?.innerText.trim() || 'N/A',
                    "Sales Count": cells[3]?.innerText.trim() || 'N/A',
                    "Date Sold": cells[5]?.innerText.trim() || 'N/A'
                };
                payload.allOrdersData.push(orderData);

                // Today's Orders Filter
                const dateSoldElement = row.querySelector('td.order-default-cell');
                if (dateSoldElement) {
                    const orderDateStr = new Date(dateSoldElement.innerText.trim()).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
                    if (orderDateStr === today) {
                        payload.todaysOrdersData.push(orderData);
                    }
                }
            }
        });
    }

    // Send the consolidated data to the background script
    if (payload.salesData.length > 0 || payload.listingsData.length > 0 || payload.allOrdersData.length > 0) {
        chrome.runtime.sendMessage({ action: "sendData", payload: payload });
    }
})();