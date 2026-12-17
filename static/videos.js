const $ = selector => document.querySelector(selector);
const video = $("video");
const chapters = window.chapters;
const points = chapters.flatMap(c => c.items.map(item => ({...item, time: item.time + c.start, chapter: c.title})));
const full = {key: "presentation", title: "Full presentation", items: points,
  duration: chapters.at(-1).start + chapters.at(-1).duration};
const library = [full, ...chapters];

function clock(seconds) {
  return Math.floor(seconds / 60) + ":" + String(Math.floor(seconds % 60)).padStart(2, "0");
}
if (location.protocol === "file:") {
  $("#demo").hidden = true;
} else {
  $("#home").href = "./";
}
for (const [index, film] of library.entries()) {
  const link = document.createElement("a");
  link.href = "#" + film.key;
  link.innerHTML = "<span></span><strong></strong><span></span>";
  link.firstChild.textContent = index ? String(index).padStart(2, "0") : "▶";
  link.querySelector("strong").textContent = film.title;
  link.lastChild.textContent = clock(Math.round(film.duration));
  link.addEventListener("click", e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if (location.hash !== link.hash) history.pushState({}, "", link.hash);
    show(true);
    if (innerWidth <= 920) $(".heading").scrollIntoView();
  });
  $("#list").append(link);
}
let selected;
let current;
function update() {
  const item = selected.items.findLast(item => item.time <= video.currentTime + .01) || selected.items[0];
  if (item === current) return;
  current = item;
  $("#current").textContent = (item.chapter ? item.chapter + "  /  " : "") + item.label;
  document.querySelector("#transcript [aria-current]")?.removeAttribute("aria-current");
  $("#transcript").children[selected.items.indexOf(item)].setAttribute("aria-current", "true");
}
function show(play = false) {
  selected = library.find(f => "#" + f.key === location.hash) || full;
  current = null;
  $("#heading").textContent = selected.title;
  $("#runtime").textContent = clock(Math.round(selected.duration)) + "  ·  English";
  for (const [i, link] of Array.from($("#list").children).entries()) {
    if (library[i] === selected) link.setAttribute("aria-current", "true");
    else link.removeAttribute("aria-current");
  }
  $("#transcript").replaceChildren();
  for (const item of selected.items) {
    const button = document.createElement("button");
    const time = document.createElement("span");
    time.textContent = clock(item.time);
    button.append(time, item.text);
    button.onclick = () => {
      video.currentTime = item.time;
      video.play().catch(() => {});
      video.scrollIntoView({block: "center"});
    };
    $("#transcript").append(button);
  }
  const base = "docs/videos/";
  video.poster = base + (selected === full ? "opening" : selected.key) + ".webp";
  $("#download").href = video.src = base + selected.key + ".mp4";
  video.replaceChildren();
  if (location.protocol !== "file:") {
    const track = document.createElement("track");
    Object.assign(track, {kind: "captions", src: base + selected.key + ".vtt", srclang: "en", label: "English"});
    video.append(track);
  }
  update();
  if (play) video.play().catch(() => {});
}
video.addEventListener("timeupdate", update);
window.addEventListener("hashchange", () => show());
show();
