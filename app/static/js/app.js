"use strict";

const errorBox = document.getElementById("request-error");

document.addEventListener("htmx:beforeRequest", () => {
    if (errorBox) errorBox.hidden = true;
});

document.addEventListener("htmx:responseError", (event) => {
    const status = event.detail.xhr.status;
    if (status === 401) {
        window.location.assign("/");
        return;
    }
    if (errorBox) {
        errorBox.textContent = status === 403
            ? "Request rejected. Reload the page and try again."
            : "Could not load the requested content. Please try again.";
        errorBox.hidden = false;
    }
});

document.addEventListener("htmx:sendError", () => {
    if (errorBox) {
        errorBox.textContent = "Connection lost. Please try again.";
        errorBox.hidden = false;
    }
});
