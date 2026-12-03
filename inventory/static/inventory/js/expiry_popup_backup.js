document.addEventListener("DOMContentLoaded", () => {
    const banner = document.getElementById("warrantyBanner");
    const closeBtn = document.getElementById("closeBannerBtn");

    if (!banner) return;

    // Remove if already dismissed
    if (sessionStorage.getItem("warrantyBannerDismissed") === "true") {
        banner.remove();
        return;
    }

    // Apply styles
    Object.assign(banner.style, {
        position: "fixed",
        top: "15px",
        right: "15px",
        width: "350px",
        padding: "15px",
        background: "#fff8e1",
        border: "2px solid #fbc02d",
        borderRadius: "10px",
        boxShadow: "0 2px 8px rgba(0,0,0,0.2)",
        zIndex: "10000",
        transition: "opacity 0.3s ease",
    });

    if (closeBtn) {
        Object.assign(closeBtn.style, {
            position: "absolute",
            top: "5px",
            right: "10px",
            background: "transparent",
            border: "none",
            fontSize: "16px",
            cursor: "pointer",
            color: "#333",
        });

        closeBtn.addEventListener("click", () => {
            banner.style.opacity = "0";
            setTimeout(() => banner.remove(), 300);
            sessionStorage.setItem("warrantyBannerDismissed", "true");
        });
    }
});
