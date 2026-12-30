document.addEventListener("DOMContentLoaded", () => {
  const menuButton = document.querySelector(".user-menu-toggle");
  const menu = document.querySelector(".user-menu");
  if (menuButton && menu) {
    menuButton.addEventListener("click", () => {
      const open = menuButton.getAttribute("aria-expanded") === "true";
      menuButton.setAttribute("aria-expanded", String(!open));
      menu.hidden = open;
    });
    document.addEventListener("click", (event) => {
      if (!event.target.closest(".user-menu-wrap")) {
        menu.hidden = true;
        menuButton.setAttribute("aria-expanded", "false");
      }
    });
  }

  document.querySelectorAll(".post-menu-toggle").forEach((button) => {
    button.addEventListener("click", () => {
      const popover = button.nextElementSibling;
      const open = button.getAttribute("aria-expanded") === "true";
      button.setAttribute("aria-expanded", String(!open));
      popover.hidden = open;
    });
  });

  document.querySelectorAll("[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  document.querySelectorAll("[data-gallery]").forEach((gallery) => {
    const photos = [...gallery.querySelectorAll("img")];
    if (photos.length < 2) return;
    let current = 0;
    const count = gallery.querySelector(".gallery-count");
    const show = (index) => {
      current = (index + photos.length) % photos.length;
      photos.forEach((photo, photoIndex) => { photo.hidden = photoIndex !== current; });
      count.textContent = `${current + 1} / ${photos.length}`;
    };
    gallery.querySelector(".gallery-prev").addEventListener("click", () => show(current - 1));
    gallery.querySelector(".gallery-next").addEventListener("click", () => show(current + 1));
  });

  document.querySelectorAll('input[type="file"][multiple]').forEach((input) => {
    input.addEventListener("change", () => {
      const files = [...input.files];
      const invalid = files.find((file) => file.size > 5 * 1024 * 1024);
      if (files.length > 5 || invalid) {
        input.setCustomValidity(files.length > 5 ? "Choose no more than 5 images." : "Each image must be 5 MB or smaller.");
      } else {
        input.setCustomValidity("");
      }
      input.reportValidity();
    });
  });

  document.querySelectorAll("form.stack-form").forEach((form) => {
    form.addEventListener("submit", () => {
      const button = form.querySelector('button[type="submit"]');
      if (button && form.checkValidity()) {
        button.disabled = true;
        button.dataset.originalText = button.textContent;
        button.textContent = "Saving…";
      }
    });
  });
});
