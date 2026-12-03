document.addEventListener("DOMContentLoaded", function () {
    const purchaseDate = document.getElementById("id_purchase_date");
    const warrantyMonths = document.getElementById("id_warranty_months");
    const warrantyExpiry = document.getElementById("id_warranty_expiry");
    const statusField = document.getElementById("id_status");

    if (!purchaseDate || !warrantyMonths || !warrantyExpiry || !statusField) return;

    function calculateExpiry() {
        if (statusField.value.toLowerCase() === "borrow") {
            warrantyExpiry.value = "";
            warrantyExpiry.style.background = "#ffffff";
            return;
        }

        const pv = purchaseDate.value;
        const mv = parseInt(warrantyMonths.value);
        if (!pv || isNaN(mv)) {
            warrantyExpiry.value = "";
            warrantyExpiry.style.background = "#ffffff";
            return;
        }

        const [year, month, day] = pv.split("-").map(Number);
        const d = new Date(year, month - 1, day);
        d.setMonth(d.getMonth() + mv);

        const yyyy = d.getFullYear();
        const mm = String(d.getMonth() + 1).padStart(2, "0");
        const dd = String(d.getDate()).padStart(2, "0");

        warrantyExpiry.value = `${yyyy}-${mm}-${dd}`;
        warrantyExpiry.style.background = d >= new Date() ? "#d4ffd4" : "#ffd6d6";
    }

    purchaseDate.addEventListener("change", calculateExpiry);
    warrantyMonths.addEventListener("input", calculateExpiry);
    statusField.addEventListener("change", calculateExpiry);

    // Initial calculation
    calculateExpiry();
});
