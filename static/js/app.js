// ============================================================
// CarDocManagement — custom JS
// Bootstrap 5.3 bundle is loaded via CDN in base.html
// ============================================================

document.addEventListener('DOMContentLoaded', function () {

    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bsAlert.close();
        }, 5000);
    });

    // Confirm dangerous actions (delete buttons)
    const dangerForms = document.querySelectorAll('[data-confirm]');
    dangerForms.forEach(function (el) {
        el.addEventListener('submit', function (e) {
            const msg = el.dataset.confirm || 'Are you sure you want to proceed?';
            if (!window.confirm(msg)) {
                e.preventDefault();
            }
        });
    });

    // Uppercase VIN input as user types
    const vinInputs = document.querySelectorAll('input[name="vehicle_vin"]');
    vinInputs.forEach(function (input) {
        input.addEventListener('input', function () {
            const pos = this.selectionStart;
            this.value = this.value.toUpperCase();
            this.setSelectionRange(pos, pos);
        });
    });

});
