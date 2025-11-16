// Popup script for Visual Accessibility Assistant

const API_BASE_URL = 'http://localhost:5000/api';

// DOM elements
const describePageBtn = document.getElementById('describePage');
const describeImagesBtn = document.getElementById('describeImages');
const describeLayoutBtn = document.getElementById('describeLayout');
const clearOutputBtn = document.getElementById('clearOutput');
const verbositySelect = document.getElementById('verbosity');
const autoDescribeCheckbox = document.getElementById('autoDescribe');
const enableNarrationCheckbox = document.getElementById('enableNarration');
const statusDiv = document.getElementById('status');
const outputDiv = document.getElementById('output');
const descriptionDiv = document.getElementById('description');

// Load saved settings
chrome.storage.sync.get(['verbosity', 'autoDescribe', 'enableNarration'], (result) => {
  if (result.verbosity) verbositySelect.value = result.verbosity;
  if (result.autoDescribe !== undefined) autoDescribeCheckbox.checked = result.autoDescribe;
  if (result.enableNarration !== undefined) enableNarrationCheckbox.checked = result.enableNarration;
});

// Save settings
verbositySelect.addEventListener('change', () => {
  chrome.storage.sync.set({ verbosity: verbositySelect.value });
});

autoDescribeCheckbox.addEventListener('change', () => {
  chrome.storage.sync.set({ autoDescribe: autoDescribeCheckbox.checked });
});

enableNarrationCheckbox.addEventListener('change', () => {
  chrome.storage.sync.set({ enableNarration: enableNarrationCheckbox.checked });
});

// Show status message
function showStatus(message, type = 'info') {
  statusDiv.textContent = message;
  statusDiv.className = `status ${type}`;
  statusDiv.classList.remove('hidden');
  setTimeout(() => {
    statusDiv.classList.add('hidden');
  }, 3000);
}

// Show description output
function showDescription(text) {
  descriptionDiv.textContent = text;
  outputDiv.classList.remove('hidden');
  
  // Auto-scroll to bottom
  outputDiv.scrollTop = outputDiv.scrollHeight;
  
  // Text-to-speech if enabled
  if (enableNarrationCheckbox.checked) {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.9;
    utterance.pitch = 1;
    speechSynthesis.speak(utterance);
  }
}

// Clear output
clearOutputBtn.addEventListener('click', () => {
  outputDiv.classList.add('hidden');
  descriptionDiv.textContent = '';
  speechSynthesis.cancel();
});

// Get current active tab
async function getCurrentTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  return tab;
}

// Send message to content script
async function sendToContentScript(action, data = {}) {
  const tab = await getCurrentTab();
  return chrome.tabs.sendMessage(tab.id, { action, ...data });
}

// API call to backend
async function callAPI(endpoint, data) {
  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        ...data,
        verbosity: verbositySelect.value,
      }),
    });
    
    if (!response.ok) {
      throw new Error(`API error: ${response.statusText}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('API call failed:', error);
    throw error;
  }
}

// Describe page
describePageBtn.addEventListener('click', async () => {
  try {
    showStatus('Analyzing page...', 'info');
    
    const tab = await getCurrentTab();
    const pageData = await sendToContentScript('extractPageData');
    
    const result = await callAPI('/describe-page', {
      url: tab.url,
      html: pageData.html,
      images: pageData.images,
      layout: pageData.layout,
    });
    
    showDescription(result.description);
    showStatus('Page description generated', 'success');
  } catch (error) {
    showStatus(`Error: ${error.message}`, 'error');
    console.error(error);
  }
});

// Describe images
describeImagesBtn.addEventListener('click', async () => {
  try {
    showStatus('Analyzing images...', 'info');
    
    const pageData = await sendToContentScript('extractPageData');
    
    if (!pageData.images || pageData.images.length === 0) {
      showStatus('No images found on this page', 'info');
      return;
    }
    
    const result = await callAPI('/describe-images', {
      images: pageData.images,
    });
    
    showDescription(result.description);
    showStatus('Image descriptions generated', 'success');
  } catch (error) {
    showStatus(`Error: ${error.message}`, 'error');
    console.error(error);
  }
});

// Describe layout
describeLayoutBtn.addEventListener('click', async () => {
  try {
    showStatus('Analyzing layout...', 'info');
    
    const pageData = await sendToContentScript('extractPageData');
    
    const result = await callAPI('/describe-layout', {
      layout: pageData.layout,
      html: pageData.html,
    });
    
    showDescription(result.description);
    showStatus('Layout description generated', 'success');
  } catch (error) {
    showStatus(`Error: ${error.message}`, 'error');
    console.error(error);
  }
});

// Auto-describe on page load if enabled
chrome.storage.sync.get(['autoDescribe'], (result) => {
  if (result.autoDescribe) {
    describePageBtn.click();
  }
});

