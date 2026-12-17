const hall = document.querySelector("#exhibit");
if (hall) {
  const find = (s) => hall.querySelector(s);
  const rack = find(".rack"),
    bar = find("input");
  const openers = document.querySelectorAll("[data-exhibit]");
  const books = [...document.querySelectorAll(".volume")].map((el) => ({
    el,
    mark: el.querySelector(".mark"),
    title: el.querySelector(".byline strong").textContent,
    author: el.querySelector(".byline span").textContent,
    category: el.dataset.category,
    state: el.querySelector(".badge"),
  }));
  let titles = [],
    index = 0,
    start = null,
    moved = false;
  const stands = new Map();
  const pad = (n) => String(n).padStart(2, "0");
  function sync() {
    const previous = titles[index];
    titles = books.filter((b) => !b.el.hidden);
    openers.forEach((b) => (b.disabled = !titles.length));
    if (!titles.length) {
      hall.close();
      return;
    }
    if (titles.includes(previous)) index = titles.indexOf(previous);
    bar.max = titles.length;
    find("#extent").textContent = pad(titles.length);
    for (const control of [
      bar,
      find("#back-title"),
      find("#next-title"),
      find("#mix"),
    ])
      control.disabled = titles.length < 2;
    if (hall.open) show(index);
  }
  function stand(book) {
    const button = document.createElement("button");
    button.className = "binding";
    button.tabIndex = -1;
    button.setAttribute("aria-label", book.title);
    button.append(book.el.querySelector(".cover").cloneNode(true));
    const spine = document.createElement("span");
    spine.className = "gilt";
    spine.textContent = book.title;
    button.append(spine);
    button.onclick = () => {
      if (moved) return;
      if (book === titles[index]) details();
      else show(titles.indexOf(book));
    };
    rack.append(button);
    stands.set(book, button);
    return button;
  }
  function show(n) {
    const len = titles.length;
    index = ((n % len) + len) % len;
    const book = titles[index];
    bar.value = index + 1;
    bar.setAttribute("aria-valuetext", book.title);
    bar.style.setProperty(
      "--played",
      (100 * index) / Math.max(1, len - 1) + "%",
    );
    find("#index").textContent = pad(index + 1);
    find(".hall-category").textContent = book.category;
    const h = find("h2");
    h.textContent = book.title;
    h.classList.toggle("verbose", book.title.length > 24);
    find(".hall-meta span").textContent = book.author;
    const status = find(".hall-meta strong");
    status.textContent = book.state.textContent.trim();
    status.classList.toggle("out", book.state.classList.contains("out"));
    const mark = find(".mark");
    mark.dataset.save = book.mark.dataset.save;
    mark.setAttribute("aria-pressed", book.mark.getAttribute("aria-pressed"));
    const visible = new Set();
    for (
      let i = -Math.min(3, Math.floor((len - 1) / 2));
      i <= Math.min(3, Math.floor(len / 2));
      i++
    ) {
      const b = titles[(index + i + len) % len];
      visible.add(b);
      const el = stands.get(b) || stand(b);
      const depth = Math.abs(i);
      el.dataset.offset = i;
      el.style.setProperty("--side", Math.sign(i));
      el.style.setProperty("--depth", depth);
      el.style.zIndex = 10 - depth;
      el.setAttribute("aria-current", i === 0);
    }
    for (const [b, el] of stands)
      if (!visible.has(b)) {
        stands.delete(b);
        el.remove();
      }
  }
  const details = () =>
    document.getElementById("b" + titles[index].mark.dataset.save).showModal();
  for (const b of openers)
    b.onclick = () => {
      sync();
      if (!titles.length) return;
      hall.showModal();
      show(index);
    };
  find("#back-title").onclick = () => show(index - 1);
  find("#next-title").onclick = () => show(index + 1);
  find("#mix").onclick = () =>
    show(index + 1 + Math.floor(Math.random() * (titles.length - 1)));
  find("#open-title").onclick = details;
  find("#leave").onclick = () => hall.close();
  bar.oninput = () => show(Number(bar.value) - 1);
  document.addEventListener("shelfchange", sync);
  hall.onkeydown = (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const actions = {
      ArrowLeft: index - 1,
      ArrowRight: index + 1,
      Home: 0,
      End: titles.length - 1,
    };
    if (Object.hasOwn(actions, e.key)) {
      e.preventDefault();
      show(actions[e.key]);
    }
  };
  rack.onpointerdown = (e) => {
    if (!e.isPrimary) return;
    moved = false;
    start = { x: e.clientX, i: index };
    e.target.setPointerCapture(e.pointerId);
  };
  rack.onpointermove = (e) => {
    if (!start || !e.isPrimary) return;
    const dx = start.x - e.clientX;
    if (Math.abs(dx) < 10 && !moved) return;
    moved = true;
    const diff = Math.round(dx / Math.min(154, innerWidth * 0.21));
    const next =
      (start.i + (diff % titles.length) + titles.length) % titles.length;
    if (next !== index) show(next);
  };
  rack.onpointerup =
    rack.onpointercancel =
    rack.onlostpointercapture =
      () => (start = null);
  const expand = find("#expand");
  if (!document.fullscreenEnabled) expand.hidden = true;
  let ownFull = false;
  expand.onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else {
        await document.documentElement.requestFullscreen();
        ownFull = true;
      }
    } catch {
      expand.hidden = true;
    }
  };
  document.addEventListener("fullscreenchange", () => {
    if (!document.fullscreenElement) ownFull = false;
    expand.setAttribute("aria-pressed", !!document.fullscreenElement);
  });
  hall.onclose = () => {
    if (ownFull && document.fullscreenElement) document.exitFullscreen();
    rack.replaceChildren();
    stands.clear();
  };
}
