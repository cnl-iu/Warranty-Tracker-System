document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll(".trash-icon").forEach(icon => {
        icon.addEventListener("click", () => {
            // Find closest row
            const row = icon.closest("tr");
            if (!row) return;

            // Find DELETE checkbox and check it
            const deleteCheckbox = row.querySelector("input[type='checkbox'][name$='-DELETE']");
            if (deleteCheckbox) {
                deleteCheckbox.checked = true;
                row.style.opacity = 0.5;  // visually show deleted
            }
        });
    });
});
