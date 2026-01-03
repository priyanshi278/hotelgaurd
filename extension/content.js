// Wait for page to fully load
window.addEventListener("load", () => {

    // 1️⃣ Extract hotel name
    let hotelName = document.querySelector("h2")?.innerText?.trim() ||
                    document.querySelector("h1")?.innerText?.trim() ||
                    "Unknown Hotel";

    // 2️⃣ Extract a few reviews (if available)
    let reviewNodes = document.querySelectorAll("p, span, div");
    let reviews = [];
    reviewNodes.forEach((r, i) => {
        if (i < 5) reviews.push(r.innerText);
    });

    // 3️⃣ Prepare data for backend
    let data = {
        hotel_name: hotelName,
        reviews: reviews,
        hotel_url: window.location.href
    };

    // 4️⃣ Send to background script
    chrome.runtime.sendMessage(
        { action: "fetchBackend", data: data },
        (response) => {
            if (!response.success) {
                console.error("HotelGuard backend error:", response.error);
                return;
            }

            const result = response.data;

            // 5️⃣ Create badge
            let badge = document.createElement("div");
            badge.style.position = "fixed";
            badge.style.top = "20px";
            badge.style.right = "20px";
            badge.style.padding = "10px 15px";
            badge.style.borderRadius = "5px";
            badge.style.zIndex = "10000";
            badge.style.color = "white";
            badge.style.fontWeight = "bold";
            badge.style.boxShadow = "0px 0px 5px black";
            badge.style.fontFamily = "Arial, sans-serif";
            badge.style.cursor = "default";

            // 6️⃣ Color based on risk
            if (result.risk_level === "LOW") badge.style.backgroundColor = "green";
            else if (result.risk_level === "MEDIUM") badge.style.backgroundColor = "orange";
            else badge.style.backgroundColor = "red";

            // 7️⃣ Set badge text and tooltip
            badge.innerText = "HotelGuard Risk: " + result.risk_level;
            badge.title = result.reasons.join("\n");

            // 8️⃣ Append badge to page
            document.body.appendChild(badge);
        }
    );

});
