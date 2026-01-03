chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "fetchBackend") {
        fetch("http://127.0.0.1:8000/analyze-hotel", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(request.data)
        })
        .then(res => res.json())
        .then(data => sendResponse({success: true, data}))
        .catch(err => sendResponse({success: false, error: err.message}));

        // Needed for async response
        return true;
    }
});
