document.addEventListener("DOMContentLoaded", () => {
    const banner = document.getElementById("warrantyBanner");
    const closeBtn = document.getElementById("closeBannerBtn");

    if (!banner) return;

    const today = new Date().toISOString().slice(0, 10); // YYYY-MM-DD

    // Check sessionStorage if user closed today
    const dismissedToday = sessionStorage.getItem("warrantyBannerDismissedDate");
    if (dismissedToday === today) {
        banner.remove();
        return;
    }

    // Delay popup
    setTimeout(() => {
        banner.classList.add("show");

        // Auto hide after 15 seconds
        setTimeout(() => {
            banner.classList.add("hide");
            setTimeout(() => banner.remove(), 400);
        }, 15000);

    }, 2000);

    // Close button
    if (closeBtn) {
        closeBtn.addEventListener("click", () => {
            banner.classList.add("hide");
            setTimeout(() => banner.remove(), 400);
            // Store dismissal for today
            sessionStorage.setItem("warrantyBannerDismissedDate", today);
        });
    }
});