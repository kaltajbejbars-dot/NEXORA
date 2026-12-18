
document.addEventListener("DOMContentLoaded", () => {

    // ==========================================
    // MOBILE NAVIGATION
    // ==========================================

    const menuToggle = document.getElementById("mobileMenuToggle");
    const mainNav = document.getElementById("mainNav");

    if (menuToggle && mainNav) {
        menuToggle.addEventListener("click", () => {
            const isOpen = mainNav.classList.toggle("is-open");

            menuToggle.setAttribute(
                "aria-expanded",
                String(isOpen)
            );
        });

        mainNav.querySelectorAll("a").forEach(link => {
            link.addEventListener("click", () => {
                mainNav.classList.remove("is-open");
                menuToggle.setAttribute("aria-expanded", "false");
            });
        });

        document.addEventListener("click", event => {
            const clickedInsideMenu = mainNav.contains(event.target);
            const clickedToggle = menuToggle.contains(event.target);

            if (!clickedInsideMenu && !clickedToggle) {
                mainNav.classList.remove("is-open");
                menuToggle.setAttribute("aria-expanded", "false");
            }
        });
    }

    // ==========================================
    // FLASH MESSAGE CLOSE BUTTONS
    // ==========================================

    document.querySelectorAll(".flash-close").forEach(button => {
        button.addEventListener("click", () => {
            const message = button.closest(".flash-message");

            if (message) {
                message.style.opacity = "0";
                message.style.transform = "translateY(-8px)";

                setTimeout(() => {
                    message.remove();
                }, 250);
            }
        });
    });

    // ==========================================
    // FORM CONFIRMATION
    // ==========================================

    document.querySelectorAll("form[data-confirm]").forEach(form => {
        form.addEventListener("submit", event => {
            const message = form.dataset.confirm;

            if (message && !window.confirm(message)) {
                event.preventDefault();
            }
        });
    });

    // ==========================================
    // PRODUCT IMAGE FILE NAME
    // ==========================================

    const productImageInput = document.getElementById("product-image");
    const productFileName = document.getElementById("productFileName");

    if (productImageInput && productFileName) {
        productImageInput.addEventListener("change", () => {
            const file = productImageInput.files[0];

            if (!file) {
                productFileName.textContent = "No file selected";
                return;
            }

            const allowedTypes = [
                "image/jpeg",
                "image/png",
                "image/webp"
            ];

            if (!allowedTypes.includes(file.type)) {
                productImageInput.value = "";
                productFileName.textContent = "Unsupported image format";
                alert("Please select a JPG, PNG or WEBP image.");
                return;
            }

            if (file.size > 5 * 1024 * 1024) {
                productImageInput.value = "";
                productFileName.textContent = "File is too large";
                alert("Maximum image size is 5 MB.");
                return;
            }

            productFileName.textContent = file.name;
        });
    }

    // ==========================================
    // PRODUCT IMAGE URL / FILE PRIORITY HINT
    // ==========================================

    const imageUrlInput = document.getElementById("product-image-url");

    if (productImageInput && imageUrlInput) {
        productImageInput.addEventListener("change", () => {
            if (productImageInput.files.length > 0) {
                imageUrlInput.placeholder =
                    "Uploaded file will be used instead of this URL.";
            } else {
                imageUrlInput.placeholder =
                    "https://example.com/product-image.jpg";
            }
        });
    }

    // ==========================================
    // QUANTITY INPUT VALIDATION
    // ==========================================

    document.querySelectorAll('input[name="quantity"]').forEach(input => {
        input.addEventListener("change", () => {
            const min = Number(input.min || 1);
            const max = Number(input.max || 999999);
            let value = Number(input.value);

            if (!Number.isFinite(value)) {
                value = min;
            }

            value = Math.floor(value);
            value = Math.max(min, Math.min(max, value));

            input.value = value;
        });
    });

    // ==========================================
    // PREVENT MULTIPLE FORM SUBMISSIONS
    // ==========================================

    document.querySelectorAll("form").forEach(form => {
        if (
            form.dataset.confirm !== undefined ||
            form.action.includes("/logout")
        ) {
            return;
        }

        form.addEventListener("submit", () => {
            const submitButton = form.querySelector(
                'button[type="submit"], input[type="submit"]'
            );

            if (!submitButton) {
                return;
            }

            if (form.checkValidity()) {
                submitButton.dataset.originalText =
                    submitButton.textContent;

                submitButton.disabled = true;
                submitButton.textContent = "Please wait...";
            }
        });
    });

    // ==========================================
    // PAYMENT METHOD VISUAL FEEDBACK
    // ==========================================

    const paymentOptions = document.querySelectorAll(
        '.payment-option input[type="radio"]'
    );

    paymentOptions.forEach(option => {
        option.addEventListener("change", () => {
            document.querySelectorAll(".payment-option").forEach(label => {
                label.classList.remove("payment-selected");
            });

            if (option.checked) {
                option.closest(".payment-option")
                    .classList.add("payment-selected");
            }
        });
    });

    // ==========================================
    // SMOOTH INTERNAL NAVIGATION
    // ==========================================

    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener("click", event => {
            const targetId = link.getAttribute("href");

            if (!targetId || targetId === "#") {
                return;
            }

            const target = document.querySelector(targetId);

            if (target) {
                event.preventDefault();

                target.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            }
        });
    });

    // ==========================================
    // ADMIN EDIT DETAILS
    // ==========================================

    document.querySelectorAll(".edit-product-details").forEach(details => {
        details.addEventListener("toggle", () => {
            if (!details.open) {
                return;
            }

            document.querySelectorAll(".edit-product-details").forEach(other => {
                if (other !== details) {
                    other.open = false;
                }
            });
        });
    });

});
