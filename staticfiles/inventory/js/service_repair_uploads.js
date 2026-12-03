document.addEventListener("DOMContentLoaded", function () {
    const imageInput = document.querySelector("input[name='images']");
    const docInput = document.querySelector("input[name='documents']");

    function createPreview(container, file, type) {
        const preview = document.createElement("div");
        preview.style.display = "inline-block";
        preview.style.margin = "5px";

        if (type === "image") {
            const img = document.createElement("img");
            img.src = URL.createObjectURL(file);
            img.style.maxHeight = "50px";
            preview.appendChild(img);
        } else {
            const link = document.createElement("span");
            link.textContent = file.name;
            link.style.display = "block";
            preview.appendChild(link);
        }

        container.appendChild(preview);
    }

    function handleFiles(input, type) {
        const containerId = type === "image" ? "image-preview" : "doc-preview";
        let container = document.getElementById(containerId);
        if (!container) {
            container = document.createElement("div");
            container.id = containerId;
            input.parentNode.appendChild(container);
        }
        container.innerHTML = "";
        for (const file of input.files) {
            createPreview(container, file, type);
        }
    }

    if (imageInput) {
        imageInput.addEventListener("change", () => handleFiles(imageInput, "image"));
    }
    if (docInput) {
        docInput.addEventListener("change", () => handleFiles(docInput, "doc"));
    }
});
