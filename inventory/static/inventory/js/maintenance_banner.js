document.addEventListener("DOMContentLoaded", function() {
    if (document.querySelector(".messagelist")) {
        const messages = document.querySelectorAll(".messagelist .warning");
        messages.forEach(msg => {
            if (msg.textContent.includes("server is under maintenance")) {
                const banner = document.createElement("div");
                banner.style.position = "fixed";
                banner.style.top = "0";
                banner.style.left = "0";
                banner.style.width = "100%";
                banner.style.backgroundColor = "#ff9800";
                banner.style.color = "#fff";
                banner.style.fontWeight = "bold";
                banner.style.textAlign = "center";
                banner.style.padding = "10px";
                banner.style.zIndex = "9999";
                banner.textContent = msg.textContent;
                document.body.appendChild(banner);
            }
        });
    }
});
