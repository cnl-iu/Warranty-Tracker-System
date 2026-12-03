(function() {
    // Wait for page to load
    document.addEventListener('DOMContentLoaded', function() {
        
        // Find the sidebar navigation
        const sidebar = document.querySelector('.sidebar-menu') || 
                       document.querySelector('.main-sidebar') ||
                       document.querySelector('[class*="sidebar"]');
        
        if (!sidebar) {
            console.log('Sidebar not found');
            return;
        }
        
        // Create QR Scanner link
        const qrLink = document.createElement('li');
        qrLink.className = 'nav-item';
        qrLink.innerHTML = `
            <a href="/inventory/qr-scan/" class="nav-link">
                <i class="nav-icon fas fa-qrcode"></i>
                <p>📱 QR Scanner</p>
            </a>
        `;
        
        // Create Global Search link (if not already there)
        const searchLink = document.createElement('li');
        searchLink.className = 'nav-item';
        searchLink.innerHTML = `
            <a href="/inventory/search/" class="nav-link">
                <i class="nav-icon fas fa-search"></i>
                <p>🔍 Global Search</p>
            </a>
        `;
        
        // Find inventory section or create it
        let inventorySection = sidebar.querySelector('[class*="inventory"]');
        
        if (!inventorySection) {
            // If no inventory section, add to top of sidebar
            const firstItem = sidebar.querySelector('li');
            if (firstItem) {
                firstItem.parentNode.insertBefore(qrLink, firstItem);
                firstItem.parentNode.insertBefore(searchLink, firstItem);
            }
        } else {
            // Add to inventory section
            inventorySection.appendChild(qrLink);
            inventorySection.appendChild(searchLink);
        }
        
        console.log('QR Scanner link injected into mobile menu');
    });
})();