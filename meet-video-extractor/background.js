chrome.action.onClicked.addListener(async (tab) => {
  if (!tab.id || !tab.url) return;

  // Avoid running on restricted browser pages (chrome://, edge://, etc.)
  if (!tab.url.startsWith("http://") && !tab.url.startsWith("https://")) {
    return;
  }

  try {
    await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      files: ["wss-logo.js", "extractor.js"]
    });
  } catch (err) {
    console.error("Failed to inject extractor:", err);
  }
});
