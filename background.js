let appWindowId = null;

chrome.action.onClicked.addListener(() => {
  // If our window is already open, just focus it
  if (appWindowId !== null) {
    chrome.windows.get(appWindowId, win => {
      if (chrome.runtime.lastError || !win) {
        openAppWindow();
      } else {
        chrome.windows.update(appWindowId, { focused: true });
      }
    });
  } else {
    openAppWindow();
  }
});

function openAppWindow() {
  // Use 'normal' (not 'popup') so the window survives focus loss when the
  // OS file picker opens — some Linux window managers dismiss popup-type
  // windows the moment another modal takes focus.
  chrome.windows.create({
    url:     chrome.runtime.getURL('popup.html'),
    type:    'normal',
    width:   500,
    height:  660,
    focused: true,
  }, win => {
    appWindowId = win.id;
  });
}

// Clear the saved ID when the user closes the window
chrome.windows.onRemoved.addListener(windowId => {
  if (windowId === appWindowId) appWindowId = null;
});

// Relay fill messages from popup to the active tab's content script
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message && message.message === 'fill') {
    chrome.tabs.query({ active: true }, tabs => {
      const target = tabs.find(t => t.id !== sender.tab?.id);
      const tabId  = target ? target.id : tabs[0]?.id;
      if (tabId) chrome.tabs.sendMessage(tabId, { message: 'fill' });
    });
  }
});
