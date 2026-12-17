// This page also runs from file://, where fetching local JSON is restricted.
const get = (s) => document.querySelector(s);
const models = get("#models");
const viewer = get("#viewer");
const aside = get("aside");
const mobile = matchMedia("(max-width: 810px)");
const report = "docs/report/Folio.pdf#page=";
const atlas = "docs/uml/Folio.pdf#page=";
const evidence = "docs/Acceptance.pdf#page=";
const editor = "docs/uml/Edit.html?";
const phases = [
  [
    "Requirements engineering",
    "Compare the manual desk with the proposed workflow. The report separates assumptions about the existing library from the wish list and user stories.",
    2,
    [
      [1, "Manual workflow"],
      [2, "Proposed workflow"],
    ],
    [
      ["User stories", report + 3],
      ["Requirements", report + 6],
    ],
  ],
  [
    "Feasibility",
    "The five-year estimate values staff time. At 20 transactions a day, each transaction must save 40 seconds to cover the estimated cost.",
    4,
    [[3, "System hierarchy"]],
    [["Cost estimate", report + 5]],
  ],
  [
    "Use cases and iterations",
    "The traceability matrix connects each story to a requirement, use case, iteration and test. Choose an iteration to see its actors and services.",
    7,
    [
      [4, "Iteration 1 · Discovery"],
      [5, "Iteration 2 · Circulation"],
      [6, "Iteration 3 · Operations"],
    ],
    [["Requirements", report + 6]],
  ],
  [
    "Architecture",
    "The browser sends requests to a local Flask application. The library service checks borrowing rules and stores the result in SQLite.",
    8,
    [[7, "Logical layers"]],
    [["Interfaces", report + 19]],
  ],
  [
    "Domain and data models",
    "A title can have several physical copies. Each copy has its own reading and loan history. Reservations apply to the title.",
    9,
    [
      [8, "Domain model"],
      [9, "Database schema"],
    ],
  ],
  [
    "Verification and change",
    "The verification record covers 13 scenarios and 62 observations. The loan policy experiment tests whether existing deadlines survive a change to the lending period.",
    18,
    [
      [17, "Checkout sequence"],
      [19, "Return sequence"],
    ],
    [
      ["Results", evidence + 1],
      ["Quality", evidence + 3],
      ["Alternatives", evidence + 4],
    ],
  ],
];
const cases = [
  [
    "Search the catalog",
    1,
    "Search by author, then issue the last copy and check that the title still appears with no free copies.",
  ],
  [
    "Read on site",
    2,
    "A visitor can read without joining. Checkout must wait until the reading session ends.",
  ],
  [
    "Register a member",
    1,
    "Two people with similar names receive different member IDs. The new card must work at checkout.",
  ],
  [
    "Borrow a copy",
    2,
    "An eligible member can borrow a free copy for 14 days. A duplicate issue or a fourth concurrent loan must fail.",
  ],
  [
    "Return a copy",
    2,
    "Close the loan once. Each day after its recorded deadline costs EGP 2.",
  ],
  [
    "Reserve a title",
    3,
    "A returned copy goes to the first member in the queue. Later requests retain their order.",
  ],
  [
    "Manage inventory",
    1,
    "Two copies of one title have distinct IDs. Lending one leaves the other available.",
  ],
  [
    "Reconcile reports",
    3,
    "The open loan count rises at checkout and falls on return. The export retains the completed loan.",
  ],
];
const quality = [
  [
    "Offline persistence",
    "Reopen the database in a separate process and check the saved member, return date and integrity of the data.",
    9,
    "Database schema",
  ],
  [
    "Access control",
    "Visitors cannot issue loans. Only administrators can restore a snapshot or inspect the audit log.",
    6,
    "Operations",
  ],
  [
    "Concurrent requests",
    "Two clients request one copy at the same time for reading and borrowing. Only one can succeed.",
    5,
    "Circulation",
  ],
  [
    "Bilingual search",
    "Compare the book IDs for English and Arabic searches and verify the right-to-left layout.",
    11,
    "Search sequence",
  ],
  [
    "Backup recovery",
    "Restore a snapshot after a temporary change. Compare the original member and loan fields with the restored records.",
    9,
    "Database schema",
  ],
];

const sections = new Map();
const pad = (n) => String(n).padStart(2, "0");
function entry(
  section,
  id,
  code,
  title,
  description,
  page,
  diagrams,
  links = [],
) {
  const a = document.createElement("a");
  a.href = "#" + id;
  a.id = id;
  const number = document.createElement("span");
  number.textContent = code;
  const arrow = document.createElement("i");
  arrow.dataset.lucide = "chevron-right";
  a.append(number, title, arrow);
  get("#" + section + " .entries").append(a);
  sections.set(id, {
    a,
    section,
    code,
    title,
    description,
    page,
    diagrams,
    links,
  });
}
phases.forEach(([title, desc, page, diagrams, links], i) =>
  entry(
    "phases",
    "phase" + (i + 1),
    pad(i + 1),
    title,
    desc,
    page,
    diagrams,
    links,
  ),
);
cases.forEach(([title, iteration, desc], i) => {
  const n = pad(i + 1),
    test = 1 + Math.floor(i / 4);
  entry(
    "cases",
    "UC" + n,
    "UC" + n,
    title,
    desc,
    i + 10,
    [
      [10 + 2 * i, "Manual sequence"],
      [11 + 2 * i, "Design sequence"],
    ],
    [
      ["T" + n + " result", evidence + test],
      ["Exception", evidence + (test + 3)],
      ["Matrix", report + 7],
    ],
  );
});
quality.forEach(([title, desc, page, diagram], i) => {
  const id = "Q" + pad(i + 1);
  entry(
    "quality",
    id,
    id,
    title,
    desc,
    7,
    [[page, diagram]],
    [
      [id + " result", evidence + 3],
      ["Test log", "docs/verification.txt"],
    ],
  );
});
lucide.createIcons();
function showModel() {
  const page = models.value;
  get("#edit").href = editor + "page=" + page;
  get("#viewer iframe").src = editor + "preview&page=" + page;
  get("#page").href = atlas + page;
  get("#page").textContent = "UML p. " + page;
}
models.onchange = showModel;
function link(label, url) {
  const a = document.createElement("a");
  a.href = url;
  a.textContent = label;
  a.rel = "noopener";
  a.target = "_blank";
  get("#references").append(a);
  return a;
}
function selectEntry() {
  const hash = location.hash.slice(1);
  const fallback = { cases: "UC04", quality: "Q01" };
  const item =
    sections.get(hash) ||
    sections.get(fallback[hash]) ||
    sections.get("phase1");
  const { section, code, title, description, page, diagrams, links, a } = item;
  document
    .querySelectorAll("nav a,.entries a")
    .forEach((el) => el.removeAttribute("aria-current"));
  a.setAttribute("aria-current", "true");
  get('nav a[href="#' + section + '"]').setAttribute("aria-current", "true");
  if (mobile.matches) a.after(viewer);
  else if (viewer.parentNode !== aside) aside.append(viewer);
  viewer.scrollTop = 0;
  get("#selection").textContent = title;
  get("#description").textContent = description;
  const num = code.slice(-2);
  get("#context").textContent =
    section === "cases"
      ? "FR" + num + " / " + code + " / Iteration " + cases[Number(num) - 1][1]
      : section === "quality"
        ? code + " / NFR" + num
        : "Project phase " + code;
  get("#references").replaceChildren();
  link("Report p. " + page, report + page);
  link("", atlas).id = "page";
  links.forEach((args) => link(...args));
  models.replaceChildren(
    ...diagrams.map(
      ([page, name]) => new Option(pad(page) + " · " + name, page),
    ),
  );
  models.disabled = diagrams.length < 2;
  models.selectedIndex = section === "cases" ? 1 : 0;
  showModel();
  if (
    hash &&
    (sections.has(hash) || ["phases", "cases", "quality"].includes(hash))
  ) {
    const target = mobile.matches || sections.has(hash) ? a : get("#" + hash);
    target.scrollIntoView({ block: mobile.matches ? "start" : "nearest" });
    if (!mobile.matches && viewer.getBoundingClientRect().top > 100) {
      get(".layout").scrollIntoView({ block: "start" });
      window.scrollBy(0, -90);
    }
  }
}
window.addEventListener("hashchange", selectEntry);
mobile.addEventListener("change", selectEntry);
selectEntry();

const modal = get("dialog"),
  video = get("video"),
  enlarged = get("dialog iframe");
get(".close").onclick = () => modal.close();
get(".enlarge").onclick = () => {
  enlarged.src = get("#viewer iframe").src;
  enlarged.hidden = false;
  modal.showModal();
};
for (const button of document.querySelectorAll("[data-film]"))
  button.onclick = () => {
    video.src = "docs/Folio-" + button.dataset.film + ".mp4";
    video.hidden = false;
    modal.showModal();
    video.play().catch(() => {
      /* Native controls remain available for manual playback. */
    });
  };
modal.onclose = () => {
  video.pause();
  video.removeAttribute("src");
  video.load();
  enlarged.removeAttribute("src");
  enlarged.hidden = video.hidden = true;
};
