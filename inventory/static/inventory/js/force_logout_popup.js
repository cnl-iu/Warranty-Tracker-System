// ===================================================================
// FORCE LOGOUT POPUP - FIXED VERSION
// File: static/inventory/js/force_logout_popup.js
// ===================================================================
// This checks if user is logged in on multiple devices

(function() {
    function checkSession() {
        // ✅ FIX: Use relative URL instead of hardcoded localhost
        fetch('/inventory/session-check/', {
            method: 'GET',
            credentials: 'same-origin',
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.multi_login) {
                // Show force logout warning
                if (!document.getElementById('force-logout-warning')) {
                    showForceLogoutWarning();
                }
            }
        })
        .catch(error => {
            // Silently fail - don't spam console
            // Only log if it's not a connection issue
            if (error.message !== 'Failed to fetch') {
                console.error('Session check error:', error);
            }
        });
    }

    function showForceLogoutWarning() {
        const warning = document.createElement('div');
        warning.id = 'force-logout-warning';
        warning.style.cssText = 'position:fixed;top:20px;right:20px;background:#f44336;color:white;padding:20px;border-radius:8px;z-index:9999;box-shadow:0 4px 12px rgba(0,0,0,0.3);max-width:400px;';
        warning.innerHTML = `
            <h3 style="margin:0 0 10px 0;">⚠️ Multiple Login Detected</h3>
            <p style="margin:0 0 15px 0;">You are logged in on another device. You will be logged out for security.</p>
            <button onclick="location.reload()" style="background:white;color:#f44336;border:none;padding:10px 20px;border-radius:4px;cursor:pointer;font-weight:bold;">Refresh Now</button>
        `;
        document.body.appendChild(warning);

        // Auto logout after 10 seconds
        setTimeout(() => {
            window.location.href = '/admin/logout/';
        }, 10000);
    }

    // Check every 30 seconds
    setInterval(checkSession, 30000);
    
    // Initial check after 5 seconds
    setTimeout(checkSession, 5000);
})();