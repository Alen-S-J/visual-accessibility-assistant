// Background service worker for Visual Accessibility Assistant

chrome.runtime.onInstalled.addListener(() => {
  console.log('Visual Accessibility Assistant installed');
});

// Handle keyboard shortcuts
chrome.commands.onCommand.addListener((command) => {
  if (command === 'toggle-assistant') {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      chrome.tabs.sendMessage(tabs[0].id, { action: 'toggleAssistant' });
    });
  } else if (command === 'describe-page') {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      chrome.tabs.sendMessage(tabs[0].id, { action: 'describePage' });
    });
  }
});

// Handle messages from content scripts
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'toggleAssistant') {
    // Toggle assistant state
    chrome.storage.local.get(['assistantEnabled'], (result) => {
      const enabled = !result.assistantEnabled;
      chrome.storage.local.set({ assistantEnabled: enabled });
      sendResponse({ enabled });
    });
    return true;
  }
});

