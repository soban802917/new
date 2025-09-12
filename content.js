// Prevent the script from running in iframes
if (window.self !== window.top) {
    return;
}

// NOTE: The following XPaths were provided in the project requirements.
// They are highly specific and may break if AliExpress changes its page structure.
// A more robust solution would use more flexible selectors (e.g., based on class names).
const XPATHS = {
    size: '//*[@id="root"]/div/div[1]/div/div[1]/div[1]/div[2]/div[6]/div/div[2]/div[2]',
    color: '//*[@id="root"]/div/div[1]/div/div[1]/div[1]/div[2]/div[6]/div/div[1]/div[2]',
    variationRoot: '//*[@id="root"]/div/div[1]/div/div[1]/div[1]/div[2]/div[6]/div'
};

// Debounce function to limit how often a function is called
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function getElementByXPath(xpath) {
    try {
        return document.evaluate(xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
    } catch (error) {
        console.error("Error evaluating XPath:", xpath, error);
        return null;
    }
}

// Function to get the number of variations
function getVariationCount(xpath) {
    const container = getElementByXPath(xpath);
    if (container) {
        // Count child elements that represent variations
        return container.children.length;
    }
    return 0;
}

// Function to display the variation counts
function displayVariations() {
    const sizeCount = getVariationCount(XPATHS.size);
    const colorCount = getVariationCount(XPATHS.color);

    let popup = document.getElementById('variation-popup');
    if (!popup) {
        popup = document.createElement('div');
        popup.id = 'variation-popup';
        popup.style.backgroundColor = 'rgba(0, 0, 0, 0.8)';
        popup.style.color = 'white';
        popup.style.padding = '10px';
        popup.style.borderRadius = '5px';
        popup.style.zIndex = '9999';
        popup.style.marginTop = '10px';
        popup.style.marginBottom = '10px';
        popup.style.fontFamily = 'Arial, sans-serif';

        const productHeader = document.querySelector('.product-title, h1');
        if (productHeader && productHeader.parentElement) {
            productHeader.parentElement.insertBefore(popup, productHeader);
        } else {
            popup.style.display = 'none';
            document.body.prepend(popup);
        }
    }

    popup.style.display = 'block';

    if (sizeCount === 0 && colorCount === 0) {
        popup.innerHTML = `<p>No variations detected.</p>`;
    } else {
        // If a variation type (e.g., size) doesn't exist, we treat its count as 1 for the total calculation.
        // The display will show "N/A" for the non-existent type, which is clear for the user.
        const totalVariations = (sizeCount || 1) * (colorCount || 1);
        popup.innerHTML = `
            <p style="margin: 0; padding: 2px 0;">Unique Size Variations: <strong>${sizeCount > 0 ? sizeCount : 'N/A'}</strong></p>
            <p style="margin: 0; padding: 2px 0;">Unique Color Variations: <strong>${colorCount > 0 ? colorCount : 'N/A'}</strong></p>
            <p style="margin: 0; padding: 2px 0;">Total Unique Variations: <strong>${totalVariations}</strong></p>
        `;
    }
}

const debouncedDisplayVariations = debounce(displayVariations, 500);

// Initial display
debouncedDisplayVariations();

// Set up the MutationObserver
const observerTarget = getElementByXPath(XPATHS.variationRoot) || document.body;
if (observerTarget === document.body) {
    console.warn("Variation root element not found. Falling back to observing document.body. This may impact performance.");
}

const observer = new MutationObserver(debouncedDisplayVariations);

observer.observe(observerTarget, {
    childList: true,
    subtree: true
});
