document.addEventListener('DOMContentLoaded', function() {
  const dataContainer = document.getElementById('data-container');

  // Load data from storage
  chrome.storage.local.get('ebayOrderData', (result) => {
    const allData = result.ebayOrderData;
    if (!allData || Object.keys(allData).length === 0) {
      dataContainer.innerHTML = '<p>No data collected yet. Please visit an eBay orders page.</p>';
      return;
    }

    // Aggregate data from all profiles and filters
    const aggregatedItems = {};
    for (const profile in allData) {
      for (const filter in allData[profile]) {
        const items = allData[profile][filter];
        for (const itemId in items) {
          aggregatedItems[itemId] = (aggregatedItems[itemId] || 0) + items[itemId];
        }
      }
    }

    // Sort items by count in descending order
    const sortedItems = Object.entries(aggregatedItems).sort(([, a], [, b]) => b - a);

    if (sortedItems.length === 0) {
      dataContainer.innerHTML = '<p>No items found on the pages visited.</p>';
      return;
    }

    // Display the sorted data
    sortedItems.forEach(([itemId, count]) => {
      const itemElement = document.createElement('div');
      itemElement.className = 'item-entry';

      const itemLink = document.createElement('a');
      itemLink.href = `https://www.ebay.com/itm/${itemId}`;
      itemLink.textContent = `Item ID: ${itemId}`;
      itemLink.target = '_blank'; // Open in new tab

      const itemCount = document.createElement('span');
      itemCount.className = 'item-count';
      itemCount.textContent = `Sold: ${count}`;

      itemElement.appendChild(itemLink);
      itemElement.appendChild(itemCount);
      dataContainer.appendChild(itemElement);
    });
  });
});