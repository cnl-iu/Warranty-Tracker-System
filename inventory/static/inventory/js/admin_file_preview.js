document.addEventListener("DOMContentLoaded", function () {
    // Preview handler for images
    function handleImagePreview(input) {
        const previewContainer = input.closest(".inline-related")?.querySelector(".image-preview");
        if (!previewContainer) return;

        const file = input.files[0];
        if (file?.type.startsWith("image/")) {
            const reader = new FileReader();
            reader.onload = function (e) {
                let img = previewContainer.querySelector("img");
                if (!img) {
                    img = document.createElement("img");
                    previewContainer.appendChild(img);
                }
                img.src = e.target.result;
                Object.assign(img.style, {
                    width: "120px",
                    height: "auto",
                    objectFit: "cover",
                    borderRadius: "4px",
                    marginTop: "5px",
                });
            };
            reader.readAsDataURL(file);
        }
    }

    // Preview handler for PDFs
    function handleFilePreview(input) {
        const linkContainer = input.closest(".inline-related")?.querySelector(".file-link");
        if (!linkContainer) return;

        const file = input.files[0];
        if (file?.type === "application/pdf") {
            const blobUrl = URL.createObjectURL(file);
            linkContainer.innerHTML = `<a href="${blobUrl}" target="_blank">Preview PDF</a>`;
        }
    }

    // Attach change events to all file inputs in inlines
    document.querySelectorAll(".inline-related input[type='file']").forEach(input => {
        input.addEventListener("change", () => {
            const container = input.closest(".inline-related");
            if (!container) return;

            // Remove previous preview
            container.querySelector("img, a")?.remove();

            // Add new preview
            if (container.querySelector(".image-preview")) handleImagePreview(input);
            if (container.querySelector(".file-link")) handleFilePreview(input);
        });
    });
});
