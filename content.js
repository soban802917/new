// Prevent the script from running in iframes
if (window.self !== window.top) {
    return;
}

const XPATHS = {
    size: '//*[@id="root"]/div/div[1]/div/div[1]/div[1]/div[2]/div[6]/div/div[2]/div[2]',
    color: '//*[@id="root"]/div/div[1]/div/div[1]/div[1]/div[2]/div[6]/div/div[1]/div[2]',
    variationRoot: '//*[@id="root"]/div/div[1]/div/div[1]/div[1]/div[2]/div[6]/div'
};

function getElementByXPath(xpath) {
    try {
        return document.evaluate(xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
    } catch (error) {
        console.error("Error evaluating XPath:", xpath, error);
        return null;
    }
}

function getUniqueSizeCount() {
    const sizeContainer = getElementByXPath(XPATHS.size);
    const sizeOptions = new Set();
    if (sizeContainer) {
        const sizeElements = sizeContainer.querySelectorAll('*');
        sizeElements.forEach(option => {
            const optionText = option.innerText.trim().toLowerCase();
            if (optionText) {
                const sizeLabel = optionText.split('(')[0].trim();
                if (sizeLabel.length > 0) {
                    sizeOptions.add(sizeLabel);
                }
            }
        });
    }
    return sizeOptions.size;
}

function getUniqueColorCount() {
    const colorContainer = getElementByXPath(XPATHS.color);
    const colorOptions = new Set();
    if (colorContainer) {
        const colorElements = colorContainer.querySelectorAll('*');
        colorElements.forEach(option => {
            const optionText = option.innerText.trim().toLowerCase();
            const imgSrc = option.querySelector('img') ? option.querySelector('img').src : '';
            if (optionText.length > 0) {
                colorOptions.add(optionText);
            } else if (imgSrc) {
                colorOptions.add(imgSrc);
            }
        });
    }
    return colorOptions.size;
}

function displayVariations() {
    const sizeCount = getUniqueSizeCount();
    const colorCount = getUniqueColorCount();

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
        const injectionPoint = document.getElementById('root') || document.body;
        injectionPoint.prepend(popup);
    }

    if (sizeCount === 0 && colorCount === 0) {
        popup.innerHTML = `<p>No variations detected.</p>`;
    } else {
        let totalVariations = 0;
        if (sizeCount > 0 || colorCount > 0) {
            totalVariations = (sizeCount || 1) * (colorCount || 1);
        }
        popup.innerHTML = `
            <p style="margin: 0; padding: 2px 0;">Unique Size Variations: <strong>${sizeCount > 0 ? sizeCount : 'N/A'}</strong></p>
            <p style="margin: 0; padding: 2px 0;">Unique Color Variations: <strong>${colorCount > 0 ? colorCount : 'N/A'}</strong></p>
            <p style="margin: 0; padding: 2px 0;">Total Unique Variations: <strong>${totalVariations}</strong></p>
        `;
    }
}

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

const debouncedDisplayVariations = debounce(displayVariations, 500);

// Initial display
debouncedDisplayVariations();

// Set up the MutationObserver
const observerTarget = getElementByXPath(XPATHS.variationRoot) || document.body;
const observer = new MutationObserver(debouncedDisplayVariations);
observer.observe(observerTarget, {
    childList: true,
    subtree: true
});
