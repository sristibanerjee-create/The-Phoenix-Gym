
document.addEventListener("DOMContentLoaded", function () {

    // 1. Phone number validation
    const phoneInput = document.querySelector('input[name="phone"]');

    if (phoneInput) {
        phoneInput.setAttribute("maxlength", "10");
        phoneInput.setAttribute("inputmode", "numeric");

        phoneInput.addEventListener("input", function () {
            this.value = this.value.replace(/\D/g, "").slice(0, 10);
        });
    }


    // 2. View facilities for each membership plan
    document.querySelectorAll(".facilities-toggle").forEach(function (button) {

        button.addEventListener("click", async function () {

            const output = button.nextElementSibling;

            // Hide facilities if already displayed
            if (!output.hidden) {
                output.hidden = true;
                button.textContent = "View Facilities";
                return;
            }

            output.hidden = false;
            output.innerHTML = "<p>Loading facilities...</p>";

            try {
                const response = await fetch(button.dataset.api, {
                    headers: {
                        "X-Requested-With": "XMLHttpRequest"
                    }
                });

                if (!response.ok) {
                    throw new Error("Unable to load facilities");
                }

                const data = await response.json();

                output.innerHTML = "";

                if (data.facilities.length === 0) {
                    output.textContent = "No facilities available for this plan.";
                } else {
                    const heading = document.createElement("h4");
                    heading.textContent = "Included Facilities";
                    output.appendChild(heading);

                    const list = document.createElement("ul");

                    data.facilities.forEach(function (facility) {
                        const item = document.createElement("li");
                        item.textContent = facility;
                        list.appendChild(item);
                    });

                    output.appendChild(list);
                }

                button.textContent = "Hide Facilities";

            } catch (error) {
                output.textContent = "Unable to load facilities. Please try again.";
                button.textContent = "Try Again";
            }

        });

    });

});

// Automatically hide Django messages after 4 seconds

document.addEventListener("DOMContentLoaded", function () {

    const messages = document.querySelectorAll(".auto-dismiss-message");

    messages.forEach(function (message) {

        setTimeout(function () {

            message.classList.add("hide-message");

            setTimeout(function () {
                message.remove();
            }, 500);

        }, 4000);

    });

});