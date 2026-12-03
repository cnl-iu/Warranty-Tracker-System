document.addEventListener("DOMContentLoaded", () => {
    const POPUP_ID = "duplicateLoginPopup";

    function checkSession() {
        fetch("/inventory/session-check/")
            .then((res) => res.json())
            .then((data) => {
                if (data.multi_login) showDuplicateLoginPopup();
            })
            .catch((err) => console.error("Session check failed:", err));
    }

    function showDuplicateLoginPopup() {
        if (document.getElementById(POPUP_ID)) return;

        const popup = document.createElement("div");
        popup.id = POPUP_ID;
        popup.className = "force-logout-overlay";
        popup.innerHTML = `
            <div class="force-logout-content">
                <h4>⚠️ Account Logged In Elsewhere</h4>
                <p>Your account has been accessed from another device.</p>
                <p>Please verify if this was you.</p>
                <button id="dismissPopupBtn" class="btn btn-danger mt-3">Dismiss</button>
            </div>
        `;
        document.body.appendChild(popup);

        document.getElementById("dismissPopupBtn").addEventListener("click", () => popup.remove());
    }

    // Poll every 5 seconds
    setInterval(checkSession, 5000);
    checkSession();
});
