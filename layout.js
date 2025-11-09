// Layout control JavaScript
function initializeLayout() {
    // Fix input area with maximum priority
    const inputAreas = document.querySelectorAll('.input-area, [data-testid="stVerticalBlock"]:last-child');
    inputAreas.forEach(inputArea => {
        if (inputArea) {
            inputArea.style.setProperty('position', 'fixed', 'important');
            inputArea.style.setProperty('bottom', '0', 'important');
            inputArea.style.setProperty('left', '0', 'important');
            inputArea.style.setProperty('right', '0', 'important');
            inputArea.style.setProperty('width', '100%', 'important');
            inputArea.style.setProperty('background', 'white', 'important');
            inputArea.style.setProperty('padding', '1rem 2rem', 'important');
            inputArea.style.setProperty('box-shadow', '0 -2px 10px rgba(0,0,0,0.1)', 'important');
            inputArea.style.setProperty('z-index', '9999', 'important');
            inputArea.style.setProperty('transform', 'none', 'important');
            inputArea.style.setProperty('margin', '0', 'important');
        }
    });

    // Fix chat container
    const chatContainer = document.querySelector('.chat-container');
    if (chatContainer) {
        chatContainer.style.setProperty('position', 'fixed', 'important');
        chatContainer.style.setProperty('top', '80px', 'important');
        chatContainer.style.setProperty('bottom', '120px', 'important');
        chatContainer.style.setProperty('left', '0', 'important');
        chatContainer.style.setProperty('right', '0', 'important');
        chatContainer.style.setProperty('overflow-y', 'auto', 'important');
        chatContainer.style.setProperty('padding', '1.5rem 2rem', 'important');
    }

    // Prevent Streamlit from moving input area
    const mainContainer = document.querySelector('.main');
    if (mainContainer) {
        mainContainer.style.setProperty('padding-bottom', '0', 'important');
        mainContainer.style.setProperty('margin-bottom', '0', 'important');
    }
}

// Run on page load and when Streamlit reruns
document.addEventListener('DOMContentLoaded', initializeLayout);
window.addEventListener('load', initializeLayout);

// For Streamlit reruns - more aggressive
const observer = new MutationObserver(() => {
    setTimeout(initializeLayout, 10);
    setTimeout(initializeLayout, 100);
    setTimeout(initializeLayout, 500);
});
observer.observe(document.body, { childList: true, subtree: true, attributes: true });

// Continuous monitoring
setInterval(initializeLayout, 1000);