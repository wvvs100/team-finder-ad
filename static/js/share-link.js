// Global share button handler
// Works for any element with class="share-button" and optional data-url attribute

document.addEventListener("click", function (e) {
  const btn = e.target.closest(".share-button");
  if (!btn) return;

  e.preventDefault();

  const url = btn.dataset.url
    ? window.location.origin + btn.dataset.url
    : window.location.href;

  if (!navigator.clipboard) { showShareLink(url); return; }
  navigator.clipboard
    .writeText(url)
    .then(() => {
      if (window.toast) {
        window.toast("Ссылка скопирована: " + url, { type: 'info' });
      } else {
        alert("Ссылка скопирована: " + url);
      }
    })
    .catch((err) => {
      console.error("Ошибка копирования: ", err);
      showShareLink(url);
    });
});

function showShareLink(url) {
  document.querySelector(".share-link")?.remove();
  const input = document.createElement("input");
  input.className = "share-link";
  input.value = url;
  input.readOnly = true;
  input.setAttribute("aria-label", "Ссылка для копирования");
  document.body.append(input);
  input.select();
  input.addEventListener("blur", () => input.remove());
}
