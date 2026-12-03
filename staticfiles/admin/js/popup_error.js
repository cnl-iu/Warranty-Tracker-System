document.addEventListener("DOMContentLoaded", function() {
    fetch(window.location.pathname + "?popup_error_check=true")
        .then(response => response.json())
        .then(data => {
            if (data.popup_error) {
                alert("⚠️ " + data.popup_error);
            }
        })
        .catch(() => {});
});
