const world = document.querySelector(".world");
const articles = [...world.querySelectorAll("article")];
const frames = [...world.querySelectorAll(".frames button")];
const scenes = world.querySelectorAll(".horizons img");
const inspect = world.querySelector(".inspect");
const turn = world.querySelector(".turn");
const covers = world.querySelectorAll(".cover");
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const tones = {
  eclipse: "#ffce88",
  nebula: "#bddfff",
  moon: "#b6ffd8",
  shire: "#f7e39b",
  gold: "#ffe7b5",
  code: "#8deaff",
};
let current = 0,
  book = null,
  drag = null,
  zoomed = false;
if (!reduce) {
  for (let i = 0; i < 48; i++) {
    const mote = document.createElement("i");
    const size = 1 + Math.random() * 2.5 + "px";
    Object.assign(mote.style, {
      width: size,
      height: size,
      left: Math.random() * 100 + "%",
      top: 20 + Math.random() * 75 + "%",
      animationDuration: 6 + Math.random() * 10 + "s",
      animationDelay: -Math.random() * 15 + "s",
    });
    world.querySelector(".dust").append(mote);
  }
}
function focusBook(on) {
  zoomed = on;
  world.classList.toggle("closeup", on);
  world.querySelector(".introductions").inert = on;
  inspect.setAttribute("aria-pressed", on);
  book?.focus(on);
}
function fallback() {
  book = null;
  focusBook(false);
  inspect.querySelector("canvas")?.remove();
  inspect.disabled = true;
  inspect.classList.remove("rendered");
  turn.hidden = true;
}
async function display(direction) {
  const el = articles[current];
  try {
    await book.change(
      {
        art: Number(el.dataset.art),
        title: el.querySelector("h1").textContent,
        author: el.querySelector("em").textContent,
      },
      direction,
    );
  } catch {
    fallback();
  }
}
function show(index) {
  const direction = Math.sign(index - current);
  current = (index + articles.length) % articles.length;
  focusBook(false);
  articles.forEach((article, i) => {
    article.hidden = i !== current;
    frames[i]?.setAttribute("aria-pressed", i === current);
    scenes[i].classList.toggle("active", i === current);
    covers[i].hidden = i !== current;
  });
  world.style.setProperty("--tone", tones[articles[current].dataset.scene]);
  if (!frames.length) return;
  world.querySelector(".counter b").textContent = String(current + 1).padStart(
    2,
    "0",
  );
  world.querySelector(".counter i").style.width =
    ((current + 1) / articles.length) * 100 + "%";
  if (book) display(direction);
}
show(0);
frames.forEach((button, i) => (button.onclick = () => show(i)));
world
  .querySelectorAll(".steer button")
  .forEach((b, i) => (b.onclick = () => show(current + (i ? 1 : -1))));
document.addEventListener("keydown", (e) => {
  if (
    document.querySelector("dialog[open]") ||
    e.target.matches("input,select,textarea") ||
    e.altKey ||
    e.metaKey ||
    e.ctrlKey ||
    world.getBoundingClientRect().bottom < 100
  )
    return;
  if (e.key === "Escape") focusBook(false);
  if (frames.length && (e.key === "ArrowRight" || e.key === "ArrowLeft")) {
    e.preventDefault();
    show(current + (e.key === "ArrowRight" ? 1 : -1));
  }
});
turn.onclick = () => book?.flip();
inspect.onpointerdown = (e) => {
  if (!e.isPrimary || e.button !== 0) return;
  inspect.setPointerCapture(e.pointerId);
  drag = { x: e.clientX, y: e.clientY, distance: 0 };
};
inspect.onpointermove = (e) => {
  if (!drag || !e.isPrimary) return;
  const dx = e.clientX - drag.x,
    dy = e.clientY - drag.y;
  drag.distance += Math.abs(dx) + Math.abs(dy);
  drag.x = e.clientX;
  drag.y = e.clientY;
  if (drag.distance > 4)
    book?.drag((dx * 5) / inspect.clientWidth, (dy * 4) / inspect.clientHeight);
};
inspect.onpointercancel = () => (drag = null);
inspect.onpointerup = () => {
  if (drag && drag.distance <= 4) focusBook(!zoomed);
  drag = null;
};
inspect.onclick = (e) => {
  if (!e.detail) focusBook(!zoomed);
};
try {
  const canvas = document.createElement("canvas");
  const { makeBook } = await import("./book.js");
  book = makeBook(canvas, reduce);
  canvas.addEventListener(
    "rendered",
    () => {
      inspect.disabled = false;
      inspect.classList.add("rendered");
      turn.hidden = false;
    },
    { once: true },
  );
  canvas.addEventListener("webglcontextlost", fallback);
  inspect.append(canvas);
  await document.fonts.ready;
  if (book) await display(0);
} catch {
  fallback();
}
