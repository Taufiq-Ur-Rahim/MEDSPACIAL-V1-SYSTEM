
(function () {
    "use strict";

    const body = document.body;
    const sidebar = document.getElementById("ms-sidebar");
    const openButton = document.querySelector("[data-sidebar-toggle]");
    const closeButtons = document.querySelectorAll("[data-sidebar-close]");

    function openSidebar() {
        if (!sidebar) return;

        body.classList.add("ms-sidebar-open");

        if (openButton) {
            openButton.setAttribute("aria-expanded", "true");
        }
    }

    function closeSidebar() {
        body.classList.remove("ms-sidebar-open");

        if (openButton) {
            openButton.setAttribute("aria-expanded", "false");
        }
    }

    if (openButton) {
        openButton.addEventListener("click", openSidebar);
    }

    closeButtons.forEach(function (button) {
        button.addEventListener("click", closeSidebar);
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            closeSidebar();
        }
    });

    // Dismiss individual Django messages.
    document.querySelectorAll("[data-alert-close]").forEach(function (button) {
        button.addEventListener("click", function () {
            const alert = button.closest(".ms-alert");

            if (alert) {
                alert.remove();
            }
        });
    });

    // Close the mobile drawer when switching to desktop width.
    window.addEventListener("resize", function () {
        if (window.innerWidth > 900) {
            closeSidebar();
        }
    });
})();
