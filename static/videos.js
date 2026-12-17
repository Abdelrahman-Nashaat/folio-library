const $ = selector => document.querySelector(selector);
const video = $("video");
const chapters = window.chapters;
const points = chapters.flatMap(c => c.items.map(item => ({...item, time: item.time + c.start, chapter: c.title})));
const full = {key: "presentation", title: "Full presentation", items: points,
  duration: chapters.at(-1).start + chapters.at(-1).duration};
const arabic = window.arabicFilm;
const library = [full, arabic, ...chapters];
const jump = $("#jump");
let markers = [];
function seek(time) {
  video.currentTime = time;
  video.play().catch(() => {});
}
jump.onchange = () => seek(Number(jump.value));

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
  link.firstChild.textContent = index > 1 ? String(index - 1).padStart(2, "0") : "▶";
  link.querySelector("strong").textContent = film === arabic ? "Arabic presentation · بالعربي" : film.title;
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
  if (item.chapter) jump.selectedIndex = markers.findIndex(m => m.chapter === item.chapter);
  $("#current").textContent = (item.chapter ? item.chapter + "  /  " : "") + item.label;
  document.querySelector("#transcript [aria-current]")?.removeAttribute("aria-current");
  $("#transcript").children[selected.items.indexOf(item)].setAttribute("aria-current", "true");
}
function show(play = false) {
  selected = library.find(f => "#" + f.key === location.hash) || full;
  current = null;
  $("#heading").textContent = selected.title;
  const isArabic = selected === arabic;
  $("#runtime").textContent = clock(Math.round(selected.duration)) + (isArabic ? "  ·  Arabic" : "  ·  English");
  markers = selected.items.filter((item, i, all) => item.chapter && item.chapter !== all[i-1]?.chapter);
  jump.hidden = !markers.length;
  jump.replaceChildren(...markers.map(m => new Option(clock(m.time) + "   ·   " + m.chapter, m.time)));
  for (const [i, link] of Array.from($("#list").children).entries()) {
    if (library[i] === selected) link.setAttribute("aria-current", "true");
    else link.removeAttribute("aria-current");
  }
  $("#transcript").replaceChildren();
  for (const item of selected.items) {
    const button = document.createElement("button");
    const time = document.createElement("span");
    time.textContent = clock(item.time);
    const line = document.createElement("bdi");
    line.dir = isArabic ? "rtl" : "ltr";
    line.lang = isArabic ? "ar" : "en";
    line.textContent = item.text;
    button.append(time, line);
    button.onclick = () => {
      seek(item.time);
      video.scrollIntoView({block: "center"});
    };
    $("#transcript").append(button);
  }
  const base = "docs/videos/";
  video.poster = base + (selected === full || isArabic ? "opening" : selected.key) + ".webp";
  $("#download").href = video.src = base + selected.key + ".mp4";
  video.replaceChildren();
  if (location.protocol !== "file:") {
    const track = document.createElement("track");
    Object.assign(track, {kind: "captions", src: base + selected.key + ".vtt", srclang: isArabic ? "ar" : "en", label: isArabic ? "العربية" : "English"});
    video.append(track);
  }
  update();
  if (play) video.play().catch(() => {});
}
video.addEventListener("timeupdate", update);
window.addEventListener("hashchange", () => show());
show();
