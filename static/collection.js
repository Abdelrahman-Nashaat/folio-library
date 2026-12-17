const gallery = document.querySelector(".landscapes");
if (gallery) {
  // Sparse drifting highlights in the light from the library windows.
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
    for (let i = 0; i < 30; i++) {
      const mote = document.createElement("span");
      mote.style.left = 19 + Math.random() * 80 + "%";
      mote.style.top = 10 + Math.random() * 85 + "%";
      mote.style.animationDuration = 5 + Math.random() * 9 + "s";
      mote.style.animationDelay = -Math.random() * 12 + "s";
      gallery.append(mote);
    }
  }
  const scenes = [...gallery.querySelectorAll("img")];
  const ticks = document.querySelectorAll(".scenes i");
  let current = 0;
  function show(index) {
    current = (index + scenes.length) % scenes.length;
    scenes.forEach((image, i) => {
      image.classList.toggle("shown", i === current);
      ticks[i].classList.toggle("chosen", i === current);
    });
    gallery.parentNode.dataset.scene = current;
    sessionStorage.setItem("folio-scene", current);
  }
  if (scenes.length > 1)
    show(Number(sessionStorage.getItem("folio-scene")) || 0);
  document
    .querySelectorAll("[data-step]")
    .forEach(
      (control) =>
        (control.onclick = () => show(current + Number(control.dataset.step))),
    );
  const shelf = document.querySelector(".shelf");
  const formats = document.querySelectorAll("[data-layout]");
  function layout(mode) {
    shelf.classList.toggle("list", mode === "list");
    formats.forEach((control) =>
      control.setAttribute("aria-pressed", control.dataset.layout === mode),
    );
    sessionStorage.setItem("folio-layout", mode);
  }
  layout(sessionStorage.getItem("folio-layout") || "grid");
  formats.forEach(
    (control) => (control.onclick = () => layout(control.dataset.layout)),
  );
  const surprise = document.querySelector("#surprise");
  if (surprise) {
    surprise.disabled = !shelf.querySelector(".tile");
    surprise.onclick = () => {
      const choices = [
        ...shelf.querySelectorAll(".volume:not([hidden]) .tile"),
      ];
      choices[Math.floor(Math.random() * choices.length)]?.click();
    };
  }
  const search = document.querySelector(".search input[type=search]");
  document.addEventListener("keydown", (event) => {
    if (
      event.key === "/" &&
      !document.querySelector("dialog[open]") &&
      event.target !== search
    ) {
      event.preventDefault();
      if (gallery.parentNode.hidden) {
        location.href = "/catalog#search";
        return;
      }
      search.focus();
    }
  });
  if (location.hash === "#search") search.focus();
  const marks = [...document.querySelectorAll("[data-save]")];
  for (const mark of marks) {
    mark.onclick = async () => {
      const id = mark.dataset.save;
      marks.forEach((b) => (b.disabled = true));
      try {
        const response = await fetch("/shelf/" + id, {
          method: "POST",
        });
        if (!response.ok) throw Error();
        const { saved } = await response.json();
        marks
          .filter((b) => b.dataset.save === id)
          .forEach((b) => {
            b.setAttribute("aria-pressed", saved);
            const volume = b.closest(".volume");
            if (volume && document.body.dataset.personal === "1")
              volume.hidden = !saved;
          });
        const count = shelf.querySelectorAll(".volume:not([hidden])").length;
        document.querySelector("#result-count").textContent = count;
        document.querySelector(".empty").hidden = !!count;
        if (surprise) surprise.disabled = !count;
        document.dispatchEvent(new CustomEvent("shelfchange"));
      } catch {
        alert(
          document.documentElement.lang === "ar"
            ? "تعذر تحديث الرف"
            : "Could not update this shelf.",
        );
      } finally {
        marks.forEach((b) => (b.disabled = false));
      }
    };
  }
}
for (const dialog of document.querySelectorAll("dialog")) {
  dialog.addEventListener("click", (e) => {
    if (e.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (
      e.clientX < r.left ||
      e.clientX > r.right ||
      e.clientY < r.top ||
      e.clientY > r.bottom
    )
      dialog.close();
  });
}
const guide = document.querySelector(".practice");
if (guide)
  document.addEventListener("click", (e) => {
    if (!guide.contains(e.target)) guide.open = false;
  });
