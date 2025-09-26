console.log("Ebay Order Counter: Content script loaded.");

function extractOrderData() {
  // Extract profile name
  const profileElement = document.querySelector('div.shui-header__user-profile span.shui-header__user-name span');
  const profileName = profileElement ? profileElement.textContent.trim() : 'Unknown Profile';

  // Extract item IDs and count them
  const itemElements = document.querySelectorAll('span.item-itemID');
  const itemCounts = {};

  itemElements.forEach(element => {
    // The item ID is typically preceded by "Item ID: "
    const itemID = element.textContent.replace('Item ID:', '').trim();
    if (itemID) {
      itemCounts[itemID] = (itemCounts[itemID] || 0) + 1;
    }
  });

  // Send the data to the background script if any items were found
  if (Object.keys(itemCounts).length > 0) {
    chrome.runtime.sendMessage({
      action: "sendData",
      data: {
        profileName: profileName,
        items: itemCounts,
        url: window.location.href
      }
    });
  }
}

// Run the extraction function
// Using a small delay to ensure the page is fully loaded
setTimeout(extractOrderData, 2000);

// We can also use a MutationObserver to listen for changes in the order list
const observer = new MutationObserver(extractOrderData);
const targetNode = document.body; // Or a more specific container if available
const config = { childList: true, subtree: true };
observer.observe(targetNode, config);