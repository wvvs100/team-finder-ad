const skillField = document.querySelector("#id_skill_names");
const options = document.querySelector("#skill-options");
skillField.addEventListener("input", async () => {
  const value = skillField.value;
  const separator = value.lastIndexOf(",") + 1;
  const query = value.slice(separator).trim();
  options.replaceChildren();
  if (!query) return;
  const response = await fetch("/users/skills/?q=" + encodeURIComponent(query));
  if (!response.ok) return;
  const skills = await response.json();
  if (skillField.value !== value) return;
  for (const skill of skills) {
    const prefix = separator ? value.slice(0, separator) + " " : "";
    options.append(new Option(prefix + skill.name));
  }
});
