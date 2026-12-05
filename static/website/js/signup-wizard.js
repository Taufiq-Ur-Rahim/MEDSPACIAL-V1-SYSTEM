
document.addEventListener("DOMContentLoaded", function () {
    "use strict";

    const form = document.getElementById("organizationSignupForm");

    if (!form) {
        return;
    }

    const steps = Array.from(
        form.querySelectorAll(".wizard-step")
    );

    const progressItems = Array.from(
        document.querySelectorAll(".wizard-progress-item")
    );

    const nextButtons = form.querySelectorAll(".wizard-next");
    const previousButtons = form.querySelectorAll(".wizard-previous");
    const editButtons = document.querySelectorAll("[data-edit-step]");

    const submitButton = document.getElementById(
        "createOrganizationButton"
    );

    let currentStep = 1;

    function getField(name) {
        return form.elements.namedItem(name);
    }

    function getValue(name) {
        const field = getField(name);

        if (!field) {
            return "";
        }

        return String(field.value || "").trim();
    }

    function setReviewValue(name, value) {
        const target = document.querySelector(
            '[data-review="' + name + '"]'
        );

        if (target) {
            target.textContent = value || "Not provided";
        }
    }

    function updateReview() {
        const firstName = getValue("first_name");
        const lastName = getValue("last_name");

        const organizationEmail = getValue("organization_email");
        const administratorEmail = getValue("email");

        setReviewValue(
            "full_name",
            [firstName, lastName].filter(Boolean).join(" ")
        );

        setReviewValue("email", administratorEmail);

        setReviewValue(
            "organization_name",
            getValue("organization_name")
        );

        setReviewValue(
            "organization_email",
            organizationEmail || administratorEmail + " (administrator email)"
        );

        setReviewValue(
            "organization_phone",
            getValue("organization_phone")
        );

        setReviewValue(
            "organization_address",
            getValue("organization_address")
        );
    }

    function updateProgress(stepNumber) {
        progressItems.forEach(function (item) {
            const itemStep = Number(item.dataset.progress);

            item.classList.toggle(
                "is-active",
                itemStep === stepNumber
            );

            item.classList.toggle(
                "is-complete",
                itemStep < stepNumber
            );
        });
    }

    function showStep(stepNumber) {
        if (stepNumber < 1 || stepNumber > steps.length) {
            return;
        }

        currentStep = stepNumber;

        steps.forEach(function (step) {
            const isActive =
                Number(step.dataset.step) === stepNumber;

            step.classList.toggle("is-active", isActive);
            step.setAttribute("aria-hidden", String(!isActive));
        });

        updateProgress(stepNumber);

        if (stepNumber === 3) {
            updateReview();
        }

        const heading = steps[stepNumber - 1].querySelector("h3");

        if (heading) {
            heading.setAttribute("tabindex", "-1");
            heading.focus({ preventScroll: true });
        }

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });
    }

    function clearFieldState(field) {
        field.classList.remove("wizard-invalid");
        field.removeAttribute("aria-invalid");

        const wrapper = field.closest(".auth-field");

        if (wrapper) {
            wrapper.classList.remove("has-wizard-error");
        }
    }

    function markFieldInvalid(field) {
        field.classList.add("wizard-invalid");
        field.setAttribute("aria-invalid", "true");

        const wrapper = field.closest(".auth-field");

        if (wrapper) {
            wrapper.classList.add("has-wizard-error");
        }
    }

    function validateStep(stepNumber) {
        const step = steps[stepNumber - 1];

        if (!step) {
            return false;
        }

        const fields = Array.from(
            step.querySelectorAll("input, select, textarea")
        );

        let firstInvalidField = null;

        fields.forEach(function (field) {
            clearFieldState(field);

            if (
                field.type === "hidden" ||
                field.disabled
            ) {
                return;
            }

            if (!field.checkValidity()) {
                markFieldInvalid(field);

                if (!firstInvalidField) {
                    firstInvalidField = field;
                }
            }
        });

        // Confirm password fields match before proceeding.
        if (stepNumber === 1) {
            const password1 = getField("password1");
            const password2 = getField("password2");

            if (
                password1 &&
                password2 &&
                password1.value &&
                password2.value &&
                password1.value !== password2.value
            ) {
                markFieldInvalid(password2);

                password2.setCustomValidity(
                    "The passwords do not match."
                );

                if (!firstInvalidField) {
                    firstInvalidField = password2;
                }
            }
        }

        if (firstInvalidField) {
            firstInvalidField.focus();

            if (typeof firstInvalidField.reportValidity === "function") {
                firstInvalidField.reportValidity();
            }

            return false;
        }

        return true;
    }

    // Remove the custom password mismatch message as the user edits.
    ["password1", "password2"].forEach(function (name) {
        const field = getField(name);

        if (!field) {
            return;
        }

        field.addEventListener("input", function () {
            const password2 = getField("password2");

            if (password2) {
                password2.setCustomValidity("");
                clearFieldState(password2);
            }
        });
    });

    // Continue to the next step.
    nextButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            if (!validateStep(currentStep)) {
                return;
            }

            showStep(currentStep + 1);
        });
    });

    // Return to the previous step.
    previousButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            showStep(currentStep - 1);
        });
    });

    // Allow the user to edit details from the review page.
    editButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            const targetStep = Number(button.dataset.editStep);

            showStep(targetStep);
        });
    });

    /*
     * If Django returns validation errors after submission,
     * automatically open the step containing the invalid field.
     */
    function findServerErrorStep() {
        const fieldWrappers = Array.from(
            form.querySelectorAll(".auth-field[data-field-name]")
        );

        for (const wrapper of fieldWrappers) {
            const hasError =
                wrapper.querySelector(
                    ".invalid-feedback, .errorlist, .is-invalid"
                ) ||
                wrapper.classList.contains("has-error");

            if (hasError) {
                const step = wrapper.closest(".wizard-step");

                if (step) {
                    return Number(step.dataset.step);
                }
            }
        }

        // Also handle Django error classes applied directly to fields.
        const invalidField = form.querySelector(
            ".wizard-invalid, .is-invalid"
        );

        if (invalidField) {
            const step = invalidField.closest(".wizard-step");

            if (step) {
                return Number(step.dataset.step);
            }
        }

        return null;
    }

    const serverErrorStep = findServerErrorStep();

    if (serverErrorStep) {
        showStep(serverErrorStep);
    } else {
        showStep(1);
    }

    // Prevent repeated clicks while the final registration is submitted.
    form.addEventListener("submit", function (event) {
        if (!validateStep(1) || !validateStep(2)) {
            event.preventDefault();

            const firstStepInvalid = !validateStep(1);

            showStep(firstStepInvalid ? 1 : 2);

            return;
        }

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.innerHTML =
                'Creating organization <i class="ri-loader-4-line"></i>';
        }
    });
});
