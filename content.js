// Content script for Visual Accessibility Assistant
// Extracts DOM structure, images, and layout information

(function() {
  'use strict';

  // Extract all images from the page
  function extractImages() {
    const images = [];
    const imgElements = document.querySelectorAll('img');
    
    imgElements.forEach((img, index) => {
      const rect = img.getBoundingClientRect();
      const alt = img.alt || img.title || '';
      
      images.push({
        index,
        src: img.src || img.currentSrc,
        alt: alt,
        width: rect.width,
        height: rect.height,
        position: {
          x: rect.left + window.scrollX,
          y: rect.top + window.scrollY,
        },
        visible: rect.width > 0 && rect.height > 0 && 
                 window.getComputedStyle(img).display !== 'none' &&
                 window.getComputedStyle(img).visibility !== 'hidden',
      });
    });
    
    return images.filter(img => img.visible);
  }

  // Extract layout structure
  function extractLayout() {
    const layout = {
      sections: [],
      navigation: [],
      mainContent: null,
      header: null,
      footer: null,
    };

    // Find header
    const header = document.querySelector('header, [role="banner"], .header, #header');
    if (header) {
      layout.header = {
        tag: header.tagName.toLowerCase(),
        text: header.innerText.substring(0, 200),
        position: getElementPosition(header),
      };
    }

    // Find navigation
    const navElements = document.querySelectorAll('nav, [role="navigation"], .nav, .navigation');
    navElements.forEach((nav, index) => {
      const links = Array.from(nav.querySelectorAll('a')).map(a => ({
        text: a.innerText.trim(),
        href: a.href,
      }));
      
      layout.navigation.push({
        index,
        links: links.slice(0, 10), // Limit to first 10 links
        position: getElementPosition(nav),
      });
    });

    // Find main content
    const main = document.querySelector('main, [role="main"], .main, .content, article');
    if (main) {
      layout.mainContent = {
        tag: main.tagName.toLowerCase(),
        text: main.innerText.substring(0, 500),
        position: getElementPosition(main),
      };
    }

    // Find footer
    const footer = document.querySelector('footer, [role="contentinfo"], .footer, #footer');
    if (footer) {
      layout.footer = {
        tag: footer.tagName.toLowerCase(),
        text: footer.innerText.substring(0, 200),
        position: getElementPosition(footer),
      };
    }

    // Find major sections
    const sections = document.querySelectorAll('section, [role="region"], .section');
    sections.forEach((section, index) => {
      if (index < 10) { // Limit to first 10 sections
        layout.sections.push({
          index,
          tag: section.tagName.toLowerCase(),
          heading: getSectionHeading(section),
          text: section.innerText.substring(0, 300),
          position: getElementPosition(section),
        });
      }
    });

    return layout;
  }

  // Get element position information
  function getElementPosition(element) {
    const rect = element.getBoundingClientRect();
    return {
      top: rect.top + window.scrollY,
      left: rect.left + window.scrollX,
      width: rect.width,
      height: rect.height,
      visible: rect.width > 0 && rect.height > 0,
    };
  }

  // Get section heading
  function getSectionHeading(section) {
    const heading = section.querySelector('h1, h2, h3, h4, h5, h6, [role="heading"]');
    return heading ? heading.innerText.trim() : '';
  }

  // Extract page data
  function extractPageData() {
    return {
      url: window.location.href,
      title: document.title,
      html: document.documentElement.outerHTML.substring(0, 50000), // Limit HTML size
      images: extractImages(),
      layout: extractLayout(),
      textContent: document.body.innerText.substring(0, 5000), // Limit text content
    };
  }

  // Convert image to base64 for API
  async function imageToBase64(imgElement) {
    return new Promise((resolve, reject) => {
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      const img = new Image();
      
      img.crossOrigin = 'anonymous';
      img.onload = () => {
        canvas.width = Math.min(img.width, 800); // Limit size
        canvas.height = Math.min(img.height, 800);
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        try {
          const base64 = canvas.toDataURL('image/jpeg', 0.8);
          resolve(base64);
        } catch (error) {
          reject(error);
        }
      };
      
      img.onerror = reject;
      img.src = imgElement.src;
    });
  }

  // Message listener
  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'extractPageData') {
      try {
        const data = extractPageData();
        sendResponse(data);
      } catch (error) {
        sendResponse({ error: error.message });
      }
    } else if (request.action === 'getImageBase64') {
      const img = document.querySelectorAll('img')[request.index];
      if (img) {
        imageToBase64(img)
          .then(base64 => sendResponse({ base64 }))
          .catch(error => sendResponse({ error: error.message }));
        return true; // Async response
      } else {
        sendResponse({ error: 'Image not found' });
      }
    }
    return true;
  });

  // Keyboard shortcuts for accessibility
  document.addEventListener('keydown', (e) => {
    // Ctrl+Shift+A: Toggle assistant
    if (e.ctrlKey && e.shiftKey && e.key === 'A') {
      e.preventDefault();
      chrome.runtime.sendMessage({ action: 'toggleAssistant' });
    }
    
    // Ctrl+Shift+D: Describe page
    if (e.ctrlKey && e.shiftKey && e.key === 'D') {
      e.preventDefault();
      chrome.runtime.sendMessage({ action: 'describePage' });
    }
  });

  // Add ARIA labels for better screen reader support
  function enhanceAccessibility() {
    // Add skip links if not present
    if (!document.querySelector('.skip-link')) {
      const skipLink = document.createElement('a');
      skipLink.href = '#main-content';
      skipLink.className = 'skip-link';
      skipLink.textContent = 'Skip to main content';
      skipLink.style.cssText = 'position: absolute; left: -9999px; z-index: 999;';
      skipLink.addEventListener('focus', () => {
        skipLink.style.left = '10px';
        skipLink.style.top = '10px';
      });
      document.body.insertBefore(skipLink, document.body.firstChild);
    }
  }

  // Initialize accessibility enhancements
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', enhanceAccessibility);
  } else {
    enhanceAccessibility();
  }

})();

