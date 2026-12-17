// Search previews and related titles share the same local catalog and cover sheets.
(() => {
  const isRTL = document.documentElement.dir === "rtl";
  const text = (en, ar) => (isRTL ? ar : en);
  const sign = document.querySelector("#login");
  if (sign) {
    const field = sign.querySelector("#pin"),
      eye = sign.querySelector("#reveal");
    function reveal(on) {
      field.type = on ? "text" : "password";
      eye.setAttribute("aria-pressed", on);
    }
    eye.onclick = () => {
      reveal(field.type === "password");
      field.focus();
    };
    function clear() {
      field.value = "";
      reveal(false);
      field.removeAttribute("aria-invalid");
      field.removeAttribute("aria-describedby");
      sign.querySelector("#pin-error")?.remove();
    }
    sign.onclose = clear;
    sign.querySelector("fieldset").onchange = () => {
      clear();
      field.focus();
    };
    if (sign.querySelector("#pin-error")) sign.showModal();
  }

  const search = document.querySelector(".search input[type=search]");
  const matches = document.querySelector("#matches");
  let current = -1,
    timer,
    task;

  function part(parent, tag, value) {
    const element = document.createElement(tag);
    if (value !== undefined) element.textContent = value;
    parent.append(element);
    return element;
  }
  function suggestion(panel, b, tag) {
    const item = part(panel, tag);
    item.className = "suggestion";
    const cover = part(item, "span");
    cover.setAttribute("aria-hidden", "true");
    const art = b.art;
    if (art === null) {
      cover.className = "cover custom hue" + (b.id % 3);
      cover.textContent = "F";
    } else
      cover.className =
        "cover sheet" +
        (1 + Math.floor(art / 6)) +
        " col" +
        (art % 3) +
        " line" +
        Math.floor((art % 6) / 3);
    const copy = part(item, "span");
    part(copy, "strong", b.title).dir = "auto";
    part(copy, "span", b.author).dir = "auto";
    const available = b.available && !b.reserved;
    const status = part(
      item,
      "span",
      available
        ? text("Available", "متاح")
        : b.available
          ? text("Held", "محجوز")
          : text("In use", "قيد الاستخدام"),
    );
    status.className = available ? "badge" : "badge out";
    return item;
  }
  async function previews(params, signal) {
    const res = await fetch("/api/preview?" + params, { signal });
    if (!res.ok) throw Error("No preview available");
    return res.json();
  }
  function dismiss() {
    clearTimeout(timer);
    task?.abort();
    matches.hidden = true;
    search.setAttribute("aria-expanded", "false");
    search.removeAttribute("aria-activedescendant");
    current = -1;
  }
  function openBook(id) {
    dismiss();
    const book = document.getElementById("b" + id);
    if (!book) {
      location.assign("/catalog#book-" + id);
      return;
    }
    document.querySelector(".book-info[open]")?.close();
    book.showModal();
    book.scrollTop = 0;
  }
  const stack = document.querySelector(".saved-stack");
  if (stack) {
    function paintShelf() {
      stack.replaceChildren();
      const saved = [
        ...document.querySelectorAll(".volume:not([hidden])"),
      ].slice(0, 3);
      for (const item of saved) {
        const button = part(stack, "button");
        const title = item.querySelector(".byline strong").textContent;
        button.title = title;
        button.setAttribute("aria-label", title);
        button.append(item.querySelector(".cover").cloneNode(true));
        button.onclick = () =>
          openBook(item.querySelector(".mark").dataset.save);
      }
    }
    paintShelf();
    document.addEventListener("shelfchange", paintShelf);
  }
  function place() {
    if (matches.hidden) return;
    const rect = search.form.getBoundingClientRect();
    const room = (window.visualViewport?.height || innerHeight) - rect.bottom;
    const above = room < 170 && rect.top > room;
    matches.style.cssText =
      "width:" +
      rect.width +
      "px;left:" +
      rect.left +
      "px;max-height:" +
      Math.max(80, (above ? rect.top : room) - 18) +
      "px;" +
      (above
        ? "bottom:" + (innerHeight - rect.top + 7)
        : "top:" + (rect.bottom + 7)) +
      "px";
  }
  function highlight(index) {
    const items = matches.querySelectorAll("[role=option]");
    if (!items.length) return;
    current = (index + items.length) % items.length;
    items.forEach((row, i) => row.setAttribute("aria-selected", i === current));
    search.setAttribute("aria-activedescendant", items[current].id);
    items[current].scrollIntoView({ block: "nearest" });
  }
  function suggest() {
    dismiss();
    if (!search.value.trim()) return;
    timer = setTimeout(async () => {
      task = new AbortController();
      const signal = task.signal;
      try {
        const books = await previews(
          new URLSearchParams(new FormData(search.form)),
          signal,
        );
        if (signal.aborted || document.activeElement !== search) return;
        matches.replaceChildren();
        if (!books.length)
          part(matches, "p", text("No matching books", "لا توجد كتب مطابقة"));
        books.forEach((book, i) => {
          const item = suggestion(matches, book, "div");
          item.id = "match-" + book.id;
          item.setAttribute("role", "option");
          item.setAttribute("aria-selected", "false");
          item.onclick = () => openBook(book.id);
          item.onpointermove = (e) => {
            if (e.pointerType === "mouse" && i !== current) highlight(i);
          };
        });
        matches.hidden = false;
        search.setAttribute("aria-expanded", "true");
        place();
      } catch {
        /* The ordinary form still works if previews are unavailable. */
      }
    }, 130);
  }
  search.addEventListener("input", suggest);
  search.addEventListener("click", () => {
    if (matches.hidden) suggest();
  });
  search.onkeydown = (e) => {
    if (e.key === "Escape" && !matches.hidden) {
      e.preventDefault();
      dismiss();
      return;
    }
    if (e.isComposing || matches.hidden) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      highlight(
        e.key === "ArrowDown" ? current + 1 : current === -1 ? -1 : current - 1,
      );
    } else if (e.key === "Enter" && current >= 0) {
      e.preventDefault();
      matches.children[current].click();
    }
  };
  matches.onmousedown = (e) => e.preventDefault();
  search.addEventListener("blur", dismiss);
  search.form.addEventListener("submit", dismiss);
  window.addEventListener("resize", place);
  window.addEventListener("scroll", place, { passive: true });
  window.visualViewport?.addEventListener("resize", place);

  const observer = new MutationObserver((changes) => {
    for (const { target } of changes) {
      if (!target.open) continue;
      const group = target.querySelector(".related");
      if (!group) continue;
      previews("related=" + target.dataset.book)
        .then((books) => {
          const list = group.querySelector("div");
          list.replaceChildren();
          for (const b of books) {
            const link = suggestion(list, b, "a");
            link.href = "/catalog#book-" + b.id;
            link.onclick = (e) => {
              if (e.ctrlKey || e.shiftKey || e.metaKey || e.altKey) return;
              e.preventDefault();
              openBook(b.id);
            };
          }
          group.hidden = !books.length;
        })
        .catch(() => {
          group.hidden = true;
        });
    }
  });
  document
    .querySelectorAll(".book-info")
    .forEach((dialog) =>
      observer.observe(dialog, { attributes: true, attributeFilter: ["open"] }),
    );
  function fromLink() {
    const match = location.hash.match(/^#book-(\d+)$/);
    if (match && document.getElementById("b" + match[1]) && !sign?.open)
      openBook(match[1]);
  }
  window.addEventListener("hashchange", fromLink);
  fromLink();
})();
