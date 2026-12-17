lucide.createIcons();
const $ = (s) => document.querySelector(s);
const cases = JSON.parse($("#data").textContent);
const entries = [...document.querySelectorAll(".entry")];
const ticks = [...document.querySelectorAll(".track i")];
const results = new Map();
const pages = {
  models: [
    "Model atlas",
    "Explore the 25 diagrams. Open a model to edit it and save your own copy.",
  ],
  checks: [
    "Acceptance checks",
    "Trace each requirement from the report to a working test.",
  ],
  policy: [
    "Loan policy",
    "Test a change without rewriting an existing borrower’s deadline.",
  ],
  cost: [
    "Feasibility",
    "How much time would staff need to save to cover costs?",
  ],
};
let selected = cases[3],
  running = "",
  busy = false;
function node(tag, text) {
  const el = document.createElement(tag);
  el.textContent = text;
  return el;
}
function diagram(which) {
  const number = selected[which];
  $("#diagram").src = "/lab/file/editor?preview&page=" + number;
  $("#edit").href = "/lab/file/editor?page=" + number;
  for (const button of ["design", "analysis"])
    $("#" + button).setAttribute("aria-pressed", which === button);
}
$("#design").onclick = () => diagram("design");
$("#analysis").onclick = () => diagram("analysis");

function selectModel() {
  const page = $("#model-list").value;
  $("#preview").src = "/lab/file/editor?preview&page=" + page;
  $("#draw").href = "/lab/file/editor?page=" + page;
  $("#atlas").href = "/lab/file/atlas#page=" + page;
}
$("#model-list").onchange = selectModel;

function renderPage() {
  const key = location.hash.slice(1);
  const tab = Object.hasOwn(pages, key) ? key : "checks";
  for (const name of Object.keys(pages)) {
    $("#" + name).hidden = name !== tab;
    document
      .querySelector('nav a[href="#' + name + '"]')
      .classList.toggle("current", name === tab);
  }
  $("#heading").textContent = pages[tab][0];
  $("#subheading").textContent = pages[tab][1];
  if (tab === "models") selectModel();
  if (tab !== "checks") return;
  selected = cases.find((c) => c.id === key) || selected;
  const c = selected;
  entries.forEach((b) => b.setAttribute("aria-pressed", b.dataset.id === c.id));
  const picked = entries[cases.indexOf(c)];
  if ($("aside").scrollWidth > $("aside").clientWidth)
    $("aside").scrollLeft = picked.offsetLeft - $("aside").offsetLeft - 10;
  const uc = "UC" + c.id.slice(1);
  $("#trace").textContent = c.iteration
    ? "Iteration " + c.iteration + "   /   " + c.requirement + "   /   " + uc
    : "Quality   /   " + c.requirement;
  $("#title").textContent = c.title;
  $("#rule").textContent = c.rule;
  $("#extension").hidden = !c.extension;
  if (c.extension) {
    $("#extension-title").textContent = c.extension.title;
    $("#actor").textContent = c.extension.action;
    $("#response").textContent = c.extension.response;
    $("#recovery").textContent = c.extension.recovery;
  }
  $("#one span").textContent = "Run " + c.id;
  $("#implementation").textContent =
    "Depends on " + c.depends + "   ·   " + c.source;
  $("#links").replaceChildren();
  function link(text, url) {
    const a = node("a", text + " ↗");
    a.href = url;
    a.target = "_blank";
    a.rel = "noopener";
    $("#links").append(a);
  }
  link("Report p. " + c.report, "/lab/file/report#page=" + c.report);
  link("Traceability matrix", "/lab/file/report#page=7");
  if (c.design)
    link(
      "UML pp. " + c.analysis + "–" + c.design,
      "/lab/file/atlas#page=" + c.analysis,
    );
  if (["T04", "T05"].includes(c.id)) link("Live checkout", "/demo");
  $("#model").hidden = !c.design;
  if (c.design) diagram("design");
  renderResults();
}
function part(run, extension = false) {
  if (!run) return null;
  const rows = run.rows.filter((row) => Boolean(row.extension) === extension);
  if (!rows.length) return null;
  return { ...run, rows, passed: rows.every((r) => r.passed) };
}
function showResult(box, res, empty) {
  box.replaceChildren();
  box.dataset.state = "";
  if (!res) {
    box.textContent = empty;
    return;
  }
  box.dataset.state = res.passed ? "passed" : "failed";
  box.append(
    node("strong", res.passed ? "Passed" : "Failed"),
    "   ·   " + res.elapsed + " ms total",
  );
  const table = document.createElement("table");
  const head = table.createTHead().insertRow();
  for (const label of ["Check", "Expected", "Observed"])
    head.append(node("th", label));
  const body = table.createTBody();
  for (const record of res.rows) {
    const row = body.insertRow();
    row.dataset.state = record.passed ? "passed" : "failed";
    for (const value of [record.label, record.expected, record.actual])
      row.append(node("td", value));
  }
  box.append(table);
}
function renderResults() {
  const passed = [...results.values()].filter((r) => r.passed).length;
  $("#summary").textContent = results.size + " of " + cases.length + " tested";
  $("#counts").textContent = running
    ? "Running " + running
    : results.size
      ? passed + " passed · " + (results.size - passed) + " failed"
      : "";
  $("#export").disabled = $("#print").disabled = busy || !results.size;
  $("#run").disabled = $("#one").disabled = busy;
  entries.forEach((button, i) => {
    const id = button.dataset.id;
    const state =
      id === running
        ? "running"
        : !results.has(id)
          ? "untested"
          : results.get(id).passed
            ? "passed"
            : "failed";
    const lamp = button.querySelector(".lamp");
    lamp.setAttribute("aria-label", state);
    ticks[i].dataset.state = lamp.dataset.state = state;
  });
  showResult(
    $("#observations"),
    part(results.get(selected.id)),
    running === selected.id
      ? "Running in an isolated library…"
      : "Run " + selected.id + " to compare expected and recorded values.",
  );
  if (selected.extension) {
    const run = results.get(selected.id),
      extra = part(run, true);
    $("#branch-state").textContent = extra
      ? extra.passed
        ? "Passed"
        : "Failed"
      : "Untested";
    $("#branch-state").dataset.state = extra && !extra.passed ? "failed" : "";
    if (extra && !extra.passed) $("#extension").open = true;
    showResult(
      $("#integrity"),
      extra,
      run
        ? "Main check interrupted. The extension did not run."
        : "Run " + selected.id + " to verify the response and stored records.",
    );
  }
}
async function execute(id, days) {
  try {
    const response = await fetch("/lab/check/" + id, {
      method: "POST",
      body: new URLSearchParams(days ? { days } : {}),
    });
    if (!response.ok) throw Error("HTTP " + response.status);
    return await response.json();
  } catch {
    return {
      id,
      passed: false,
      time: new Date().toISOString(),
      elapsed: 0,
      rows: [
        {
          label: "Rehearsal server",
          expected: "Connected",
          actual: "Check session and retry",
          passed: false,
        },
      ],
    };
  }
}
async function run(list) {
  if (busy) return;
  busy = true;
  if (list.length > 1) results.clear();
  for (const c of list) {
    running = c.id;
    results.delete(c.id);
    renderResults();
    results.set(c.id, await execute(c.id));
  }
  busy = false;
  running = "";
  renderResults();
}
$("#one").onclick = () => run([selected]);
$("#print").onclick = () => window.print();
window.addEventListener("beforeprint", () => {
  const output = $("#printout");
  output.replaceChildren();
  if (!results.size || $("#checks").hidden) {
    document.body.classList.remove("printing");
    return;
  }
  document.body.classList.add("printing");
  const totals = [...results.values()].filter((r) => r.passed).length;
  const groups = [
    "Catalog and borrowing",
    "Returns and reporting",
    "Quality requirements",
  ];
  for (const [index, title] of groups.entries()) {
    const sheet = node("section", "");
    sheet.append(
      node(
        "small",
        "FOLIO     /     CCE 418     /     VERIFICATION     " +
          (index + 1) +
          " OF 5",
      ),
    );
    sheet.append(node("h1", title));
    sheet.append(
      node(
        "p",
        totals +
          " passed out of " +
          results.size +
          " tested across all 13 cases. Printed " +
          new Date().toLocaleString("en-GB") +
          ".",
      ),
    );
    for (const c of cases.slice(index * 4, index === 2 ? 13 : index * 4 + 4)) {
      const run = part(results.get(c.id));
      const h = node(
        "h2",
        c.id + "   ·   " + c.requirement + "   /   " + c.title,
      );
      const tag = node(
        "strong",
        !run ? "Untested" : run.passed ? "Passed" : "Failed",
      );
      if (run && !run.passed) tag.className = "fail";
      h.prepend(tag);
      sheet.append(h);
      const reference = c.design
        ? "Report p. " +
          c.report +
          "   ·   UML pp. " +
          c.analysis +
          "–" +
          c.design
        : "Report p. 7";
      sheet.append(node("p", reference + "   ·   " + c.source));
      if (!run) continue;
      const div = node("div", "");
      showResult(div, run, "");
      sheet.append(div.querySelector("table"));
    }
    sheet.append(
      node(
        "p",
        "Each scenario uses a separate SQLite database and a simulated calendar starting 1 December 2026. Q01 checks persistence after reopening the app. Physical network disconnection requires a separate check.",
      ),
    );
    output.append(sheet);
  }
  for (const offset of [0, 4]) {
    const sheet = node("section", "");
    sheet.append(
      node(
        "small",
        "FOLIO     /     CCE 418     /     VERIFICATION     " +
          (offset === 0 ? 4 : 5) +
          " OF 5",
      ),
    );
    sheet.append(node("h1", "Alternative interactions"));
    sheet.append(
      node(
        "p",
        "The following extensions cover exceptions to the main actor–system interactions in the report.",
      ),
    );
    for (const c of cases.slice(offset, offset + 4)) {
      const ext = c.extension,
        extra = part(results.get(c.id), true);
      const h = node("h2", "UC" + c.id.slice(1) + "   /   " + ext.title);
      const status = node(
        "strong",
        !extra ? "Untested" : extra.passed ? "Passed" : "Failed",
      );
      if (extra && !extra.passed) status.className = "fail";
      h.prepend(status);
      sheet.append(h, node("p", ext.action));
      if (extra) {
        const div = node("div", "");
        showResult(div, extra, "");
        sheet.append(div.querySelector("table"));
      } else sheet.append(node("p", "Expected response — " + ext.response));
      const next = node("p", ext.recovery);
      next.style.marginTop = "1.5mm";
      next.prepend(node("b", "Next action   /   "));
      sheet.append(next);
    }
    sheet.append(
      node(
        "p",
        "The check compares all rows in seven tables before and after the request. A rejection must preserve the catalog, readers, open transactions, reservations and audit history.",
      ),
    );
    output.append(sheet);
  }
});
$("#run").onclick = () => run(cases);
entries.forEach(
  (button) => (button.onclick = () => (location.hash = button.dataset.id)),
);
$("#export").onclick = () => {
  const runs = cases.map((c) => ({
    ...c,
    ...(results.get(c.id) || { passed: null, rows: [] }),
  }));
  const data = {
    project: "Folio · CCE 418",
    environment: "Isolated SQLite · simulated calendar from 2026-12-01",
    exported: new Date().toISOString(),
    runs,
  };
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }),
  );
  a.download = "Folio-verification.json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 3000);
};

function policy() {
  const days = Number($("#days").value);
  $("#period").value = days + (days === 1 ? " day" : " days");
  const length = Math.max(22, days + 2);
  $(".dates").style.setProperty("--returned", (17 / length) * 100 + "%");
  for (const [id, term, title] of [
    ["old", 14, "C2 · Existing loan"],
    ["new", days, "C4 · New loan"],
  ]) {
    const box = $("#" + id);
    const label = node("div", "");
    const date = new Date(Date.UTC(2026, 11, 1 + term)).toLocaleDateString(
      "en-GB",
      { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" },
    );
    label.append(node("strong", title), node("span", "Due " + date));
    const line = node("div", "");
    line.className = "line";
    const bar = node("i", "");
    bar.style.width = (term / length) * 100 + "%";
    line.append(bar);
    box.replaceChildren(label, line);
  }
  showResult(
    $("#policy-result"),
    null,
    "The white line marks 18 December. Run both loans to check the stored deadlines and fees.",
  );
}
$("#days").oninput = policy;
$("#apply").onclick = async () => {
  $("#days").disabled = $("#apply").disabled = true;
  $("#policy-result").textContent =
    "Issuing and returning copies in a temporary library…";
  const result = await execute("policy", $("#days").value);
  showResult($("#policy-result"), result);
  $("#days").disabled = $("#apply").disabled = false;
};

const fmt = (n) => n.toLocaleString("en-US", { maximumFractionDigits: 2 });
function cost() {
  const [traffic, seconds, wage] = ["traffic", "seconds", "wage"].map(
    (name) => {
      const value = Number($("#" + name).value);
      $("#" + name + "-value").value = value;
      return value;
    },
  );
  const annual = (traffic * 240 * seconds * wage) / 3600;
  const expenses = 9500 + 2100 * 5;
  const total = 5 * annual;
  const net = total - expenses;
  $("#net").textContent = (net < 0 ? "−" : "") + "EGP " + fmt(Math.abs(net));
  $("#net").style.color = net < 0 ? "#ffad8d" : "var(--mint)";
  const threshold = Math.ceil((expenses * 3600) / (traffic * 240 * wage * 5));
  $("#verdict").textContent =
    "At " +
    traffic +
    " transactions per day, saving " +
    threshold +
    " seconds each covers costs over five years.";
  $("#ratio").textContent = (total / expenses).toFixed(2);
  $("#payback").textContent =
    annual > 2100 ? fmt(9500 / (annual - 2100)) + " years" : "No payback";
  $("#minimum").textContent = seconds
    ? Math.ceil((expenses * 3600) / (seconds * wage * 240 * 5)) + " per day"
    : "Unreachable";
  drawChart(annual);
}
function drawChart(annual) {
  const chart = $("#chart");
  chart.replaceChildren();
  const max = Math.ceil(Math.max(annual * 5, 20000) / 10000) * 10000;
  const x = (i) => 76 + i * 110;
  const y = (v) => 217 - (184 * v) / max;
  function svg(type, attrs, text = "") {
    const el = document.createElementNS("http://www.w3.org/2000/svg", type);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
    el.textContent = text;
    chart.append(el);
    return el;
  }
  for (let i = 0; i <= 4; i++) {
    const value = (i * max) / 4;
    svg("line", {
      x1: x(0),
      x2: x(5),
      y1: y(value),
      y2: y(value),
      stroke: "#38423d",
    });
    svg(
      "text",
      { x: x(0) - 12, y: y(value) + 4, fill: "#b7c6bc", "text-anchor": "end" },
      fmt(value),
    );
  }
  for (let i = 0; i <= 5; i++)
    svg(
      "text",
      { x: x(i), y: 248, fill: "#b7c6bc", "text-anchor": "middle" },
      i ? "Year " + i : "Start",
    );
  for (const [color, amount, offset] of [
    ["#9bdfc3", (t) => annual * t, -13],
    ["#edc687", (t) => 9500 + 2100 * t, 18],
  ]) {
    svg("line", {
      x1: x(0),
      x2: x(5),
      y1: y(amount(0)),
      y2: y(amount(5)),
      stroke: color,
      "stroke-width": 3,
    });
    for (let i = 0; i <= 5; i++)
      svg("circle", { cx: x(i), cy: y(amount(i)), r: 4.5, fill: color });
    const side = annual * 5 < 20000 ? -1 : 1;
    svg(
      "text",
      {
        x: x(5),
        y: y(amount(5)) + offset * side,
        fill: color,
        "text-anchor": "middle",
        "font-weight": 700,
      },
      fmt(amount(5)),
    );
  }
}
$("#cost").oninput = cost;
$("#reset").onclick = () => {
  document
    .querySelectorAll("#cost input")
    .forEach((el) => (el.value = el.defaultValue));
  cost();
};
function route() {
  renderPage();
  if (["#checks", "#cost", "#policy", "#models"].includes(location.hash))
    window.scrollTo(0, 0);
}
window.addEventListener("hashchange", route);
policy();
cost();
route();
