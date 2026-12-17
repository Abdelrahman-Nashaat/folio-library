const isArabic = document.documentElement.lang === "ar";
const directory = document.querySelector("#filter");
if (directory) {
  const people = [...document.querySelectorAll(".person")];
  const groups = document.querySelectorAll("[data-group]");
  function filterDirectory() {
    const query = directory.value.trim().toLowerCase();
    const group = document.querySelector("[data-group][aria-pressed=true]")
      .dataset.group;
    let count = 0;
    for (const person of people) {
      const matches = /^m\d+$/.test(query)
        ? person.dataset.id.toLowerCase() === query
        : person
            .querySelector(".identity")
            .textContent.toLowerCase()
            .includes(query);
      person.hidden =
        !matches || (group !== "all" && !Number(person.dataset[group]));
      if (!person.hidden) count++;
    }
    document.querySelector("#people-count").textContent =
      count + " / " + people.length;
    document.querySelector("#no-people").hidden = Boolean(count);
  }
  directory.oninput = filterDirectory;
  groups.forEach(
    (button) =>
      (button.onclick = () => {
        groups.forEach((b) => b.setAttribute("aria-pressed", b === button));
        filterDirectory();
      }),
  );
  filterDirectory();
}

const issue = document.querySelector(".issue form");
if (issue) {
  function preview() {
    const member = issue.elements.member,
      copy = issue.elements.copy;
    function option(input, prefix) {
      const raw = input.value.trim().toUpperCase();
      const digits = raw.startsWith(prefix) ? raw.slice(1) : raw;
      if (!/^\d{1,9}$/.test(digits)) return;
      const value = prefix + Number(digits);
      return [...input.list.options].find((o) => o.value === value);
    }
    const reader = option(member, "M"),
      book = option(copy, "C");
    const unknown = isArabic ? "تحقق من الرقم" : "Check ID";
    document.querySelector("#reader").textContent =
      reader?.text || (member.value ? unknown : "—");
    issue.querySelector(".avatar").textContent = reader?.text[0] || "·";
    document.querySelector("#edition").textContent =
      book?.text || (copy.value ? unknown : "—");
    const jacket = document.querySelector("#jacket");
    jacket.replaceChildren();
    if (book)
      jacket.append(
        document
          .getElementById("art-" + book.dataset.book)
          .content.cloneNode(true),
      );
    const queue = book?.dataset.queue;
    document.querySelector("#notice").textContent =
      book?.dataset.state ||
      (queue
        ? (isArabic ? "محجوز للعضو " : "Reserved for ") + "M" + queue
        : "");
  }
  issue.addEventListener("input", preview);
  preview();
}

const ring = document.querySelector(".ring");
if (ring) {
  const total = Number(ring.querySelector("strong").textContent);
  let angle = 0;
  const arcs = [];
  document.querySelectorAll(".key b").forEach((el, i) => {
    if (!Number(el.textContent)) return;
    const next = angle + (360 * Number(el.textContent)) / total;
    arcs.push("var(--c" + (i + 1) + ") " + angle + "deg " + next + "deg");
    angle = next;
  });
  if (total) ring.style.background = "conic-gradient(" + arcs.join(",") + ")";
  const weeks = [...document.querySelectorAll(".week")];
  const max = Math.max(
    2,
    ...weeks.flatMap((w) => [
      Number(w.dataset.issued),
      Number(w.dataset.returned),
    ]),
  );
  const plot = document.querySelector(".timeline");
  for (const [i, key] of ["issued", "returned"].entries()) {
    const points = weeks.map((week, x) => {
      const h = (100 * week.dataset[key]) / max;
      week.children[i].style.bottom = h + "%";
      return x * 100 + " " + (136 - 1.36 * h);
    });
    const d = "M" + points.join(" L");
    plot.querySelector("." + key).setAttribute("d", d);
    if (!i) plot.querySelector(".area").setAttribute("d", d + " V136 H0 Z");
  }
  for (let i = 0; i <= Math.min(max, 4); i++) {
    const tick = document.createElement("small");
    const n = Math.round((i * max) / Math.min(max, 4));
    tick.textContent = n;
    tick.style.bottom = (100 * n) / max + "%";
    plot.append(tick);
  }
}
