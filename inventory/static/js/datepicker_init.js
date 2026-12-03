// ===================================================================
// jQuery UI Datepicker Initialization - MM-DD-YYYY Format
// ===================================================================

(function($) {
    $(document).ready(function() {
        // Initialize datepicker on all fields with 'datepicker' class
        $('.datepicker').datepicker({
            dateFormat: 'mm-dd-yy',  // jQuery UI format (mm-dd-yy displays as MM-DD-YYYY)
            changeMonth: true,        // Show month dropdown
            changeYear: true,         // Show year dropdown
            yearRange: '1900:2100',   // Year range for dropdown
            showButtonPanel: true,    // Show "Today" and "Done" buttons
            beforeShow: function(input, inst) {
                // Add custom class for styling if needed
                setTimeout(function() {
                    inst.dpDiv.addClass('datepicker-custom');
                }, 0);
            }
        });
        
        // Also initialize on dynamically added fields (for inlines)
        $(document).on('focus', '.datepicker:not(.hasDatepicker)', function() {
            $(this).datepicker({
                dateFormat: 'mm-dd-yy',
                changeMonth: true,
                changeYear: true,
                yearRange: '1900:2100',
                showButtonPanel: true
            });
        });
    });
})(django.jQuery);
