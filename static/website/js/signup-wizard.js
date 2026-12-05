
document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("organizationSignupForm");

    if (!form) return;

    const steps = Array.from(form.querySelectorAll(".wizard-step"));
    const progressItems = Array.from(
        document.querySelectorAll(".wizard-progress-item")
    );

    let currentStep = 1;

    function getFieldValue(name) {
        const field = form.elements.namedItem(name);

        if (!field) return "";

        return String(field.value || "").trim();
    }

    function updateReview() {
        const firstName = getFieldValue("first_name");
        const lastName = getFieldValue("last_name");

        const values = {
            full_name: [firstName, lastName].filter(Boolean).join(" "),
            email: getFieldValue("email"),
            organization_name: getFieldValue("organization_name"),
            organization_email: getFieldValue("organization_email"),
            organization_phone: getFieldValue("organization_phone"),
            organization_address: getFieldValue("organization_address")
        };

        Object.entries(values).forEach(function ([key, value]) {
            const target = document.querySelector(
                '[data-review="' + key + '"]'
            );

            if (target) {
                target.textContent = value || "Not provided";
            }
        });
    }

    function showStep(stepNumber) {
        currentStep = stepNumber;

        steps.forEach(function (step) {
            const isActive = Number(step.dataset.step) === stepNumber;
            step.classList.toggle("is-active", isActive);
        });

        progressItems.forEach(function (item) {
            const itemStep = Number(item.dataset.progress);

            item.classList.toggle("is-active", itemStep === stepNumber);
            item.classList.toggle("is-complete", itemStep < stepNumber);
        });

        if (stepNumber === 3) {
            updateReview();
        }

        const heading = steps[stepNumber - 1]?.querySelector("h3");

        if (heading) {
            heading.setAttribute("tabindex", "-1");
            heading.focus({ preventScroll: true });
        }
    }

    function validateStep(stepNumber) {
        const step = steps[stepNumber - 1];

        if (!step) return false;

        const fields = Array.from(
            step.querySelectorAll("input, select, textarea")
        );

        let firstInvalid = null;

        fields.forEach(function (field) {
            field.classList.remove("wizard-invalid");

            if (field.type === "hidden" || field.disabled) return;

            const value = String(field.value || "").trim();
            let invalid = false;

            if (field.required && !value) {
                invalid = true;
            }

            if (field.type === "email" && value) {
                const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                invalid = invalid || !emailPattern.test(value);
            }

            if (field.name === "password2" && value) {
                const password1 = form.elements.namedItem("password1");

                if (password1 && value !== password1.value) {
                    invalid = true;
                }
            }

            if (invalid) {
                field.classList.add("wizard-invalid");
                if (!firstInvalid) firstInvalid = field;
            }
        });

        if (firstInvalid) {
            firstInvalid.focus();
            firstInvalid.scrollIntoView({
                behavior: "smooth",
                block: "center"
            });
            return false;
        }

        return true;
    }

    form.querySelectorAll(".wizard-next").forEach(function (button) {
        button.addEventListener("click", function () {
            if (!validateStep(currentStep)) return;

            if (currentStep < steps.length) {
                showStep(currentStep + 1);
            }
        });
    });

    form.querySelectorAll(".wizard-previous").forEach(function (button) {
        button.addEventListener("click", function () {
            if (currentStep > 1) {
                showStep(currentStep - 1);
            }
        });
    });

    document.querySelectorAll("[data-edit-step]").forEach(function (button) {
        button.addEventListener("click", function () {
            const targetStep = Number(button.dataset.editStep);

            if (targetStep >= 1 && targetStep <= steps.length) {
                showStep(targetStep);
            }
        });
    });

    /*
     * If Django returns the form with validation errors, open the step
     * containing the first invalid field so the user can correct it.
     */
    const invalidField = form.querySelector(
        ".is-invalid, .wizard-invalid, .error"
    );

    if (invalidField) {
        const containingStep = invalidField.closest(".wizard-step");

        if (containingStep) {
            showStep(Number(containingStep.dataset.step));
        }
    }

    form.addEventListener("submit", function () {
        const submitButton = form.querySelector('button[type="submit"]');

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.dataset.originalText = submitButton.textContent.trim();
            submitButton.textContent = "Creating organization...";
        }
    });

    showStep(currentStep);
});
