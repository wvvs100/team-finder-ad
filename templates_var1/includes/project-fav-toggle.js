<script>
document.addEventListener("click", async event => {
    const button = event.target.closest("button.project-fav-icon");
    if (!button || button.disabled) return;
    button.disabled = true;
    try {
        const response = await fetch(`/projects/${button.dataset.projectId}/toggle-favorite/`, {
            method: "POST", headers: {"X-CSRFToken": window.getCookie("csrftoken")}
        });
        if (!response.ok) throw new Error();
        const {favorited} = await response.json();
        if (document.body.dataset.page === "favorites" && !favorited) {
            location.reload();
            return;
        }
        button.classList.toggle("favorite", favorited);
        button.classList.toggle("not-favorite", !favorited);
        button.setAttribute("aria-pressed", String(favorited));
        button.title = favorited ? "Убрать из избранного" : "Добавить в избранное";
    } catch {
        window.toast("Не удалось обновить избранное", {type: "error"});
    } finally {
        button.disabled = false;
    }
});
</script>
