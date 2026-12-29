// Search: loads /search.json the first time it is needed.
const dialog = document.querySelector(".search");
const input = dialog.querySelector("input");
const status = dialog.querySelector(".status");
const results = dialog.querySelector(".results");
const opener = document.querySelector("[data-search]");
let index;

// "dom" finds "Đóm".
const plain = (s) => s.toLowerCase().replace(/đ/g, "d").normalize("NFD").replace(/\p{M}/gu, "");

// "Wi-Fi" is found by "wi-fi", "wi" and "fi".
const starts = (s) => [...s.split(/[^\p{L}\p{N}]+/u), ...s.split(/\s+/).map((w) => w.replace(/^[^\p{L}\p{N}]+/u, ""))];

const load = () => (index ??= fetch("/search.json")
  .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
  .then((items) => items.map((x) => ({ ...x, title: plain(x.t), all: plain([x.t, x.d, x.k].join(" ")), text: starts(plain(x.x)) })))
  .catch((e) => { index = undefined; throw e; }));

const open = () => {
  if (dialog.open) return;
  dialog.showModal();
  opener.setAttribute("aria-expanded", "true");
  input.select();
  load().then(search, () => {});
};

const row = (x) => {
  const li = document.createElement("li");
  const a = li.appendChild(document.createElement("a"));
  a.href = x.u;
  if (x.a && x.i) {
    const img = a.appendChild(new Image(40, 40));
    img.className = "icon";
    img.alt = "";
    img.src = x.i;
    if (x.b) img.style.background = x.b;
  }
  const text = a.appendChild(document.createElement("span"));
  text.appendChild(document.createElement("b")).textContent = x.t;
  text.appendChild(document.createElement("small")).textContent = x.a ? x.d : x.y;
  return li;
};

async function search() {
  const query = plain(input.value.trim());
  if (!query) { results.replaceChildren(); status.textContent = ""; return; }
  let items;
  try { items = await load(); } catch {
    status.textContent = "Search couldn't load. Check your connection and try again.";
    return;
  }
  if (query !== plain(input.value.trim())) return;
  const words = query.split(/\s+/);
  const score = (x) => (x.title.startsWith(query) ? 0 : x.title.includes(query) ? 1 : words.every((w) => x.title.includes(w)) ? 2 : words.every((w) => x.all.includes(w)) ? 3 : 4);
  // The page text matches only from the start of a word, so "dom" doesn't find "random" there.
  const has = (x, w) => x.all.includes(w) || x.text.some((t) => t.startsWith(w));
  const found = items.filter((x) => words.every((w) => has(x, w)))
    .map((x) => [score(x), x]).sort((a, b) => a[0] - b[0]).map((p) => p[1]);
  const group = (name, list, max = 30) => {
    if (!list.length) return [];
    const h = document.createElement("h2");
    h.textContent = list.length > max ? `${name}: first ${max} of ${list.length}` : name;
    const ul = document.createElement("ul");
    ul.append(...list.slice(0, max).map(row));
    return [h, ul];
  };
  results.replaceChildren(...group("Apps", found.filter((x) => x.a)), ...group("Posts", found.filter((x) => !x.a)));
  status.textContent = found.length ? `${found.length} ${found.length === 1 ? "result" : "results"}` : "Nothing found. Try another word.";
}

opener.hidden = false;
const isApple = /Mac|iPhone|iPad/i.test(navigator.userAgentData?.platform || navigator.platform || navigator.userAgent);
if (!isApple) opener.querySelector("kbd").textContent = "Ctrl K";
opener.addEventListener("click", open);
dialog.addEventListener("close", () => opener.setAttribute("aria-expanded", "false"));
opener.addEventListener("pointerenter", () => load().catch(() => {}), { once: true });
input.addEventListener("input", search);
dialog.querySelector("form").addEventListener("submit", (e) => {
  e.preventDefault();
  results.querySelector("a")?.click();
});
dialog.querySelector("form button").addEventListener("click", () => dialog.close());
dialog.addEventListener("click", (e) => { if (e.target === dialog) dialog.close(); });
dialog.addEventListener("keydown", (e) => {
  if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
  const links = [input, ...results.querySelectorAll("a")];
  const next = links[links.indexOf(document.activeElement) + (e.key === "ArrowDown" ? 1 : -1)];
  if (next) { e.preventDefault(); next.focus(); }
});
addEventListener("keydown", (e) => {
  if ((e.metaKey || e.ctrlKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === "k") { e.preventDefault(); open(); }
});

// "Show more" adds the next page in place. Without JavaScript it is a normal link.
document.addEventListener("click", async (e) => {
  const link = e.target.closest("[data-more]");
  if (!link || e.metaKey || e.ctrlKey || e.shiftKey) return;
  e.preventDefault();
  if (link.ariaBusy === "true") return;
  link.ariaBusy = "true";
  link.textContent = "Loading…";
  try {
    const r = await fetch(link.href);
    if (!r.ok) throw new Error(r.status);
    const page = new DOMParser().parseFromString(await r.text(), "text/html");
    const list = document.querySelector("[data-list]");
    const added = [...page.querySelector("[data-list]").children];
    let first = added[0];
    // A year split over two pages continues under the same heading.
    const last = list.lastElementChild;
    if (first?.dataset.year && first.dataset.year === last?.dataset.year) {
      const rows = [...first.querySelectorAll("li")];
      last.querySelector("ul").append(...rows);
      added.shift();
      first = rows[0];
    }
    list.append(...added);
    const next = page.querySelector("[data-more]");
    if (next) { link.href = next.getAttribute("href"); link.textContent = "Show more"; link.ariaBusy = "false"; }
    else link.parentElement.remove();
    first?.querySelector("a")?.focus({ preventScroll: true });
  } catch { location.href = link.href; }
});

// Screenshot lightbox on app pages.
const shots = [...document.querySelectorAll("[data-full]")];
if (shots.length) {
  const lb = document.createElement("dialog");
  lb.className = "lightbox";
  lb.setAttribute("aria-label", "Screenshot preview");
  const btn = (cls, label, text) => {
    const b = lb.appendChild(document.createElement("button"));
    b.type = "button";
    if (cls) b.className = cls;
    b.setAttribute("aria-label", label);
    b.textContent = text;
    return b;
  };
  const closeBtn = btn("close", "Close", "×");
  const prevBtn = shots.length > 1 ? btn("prev", "Previous screenshot", "‹") : null;
  const nextBtn = shots.length > 1 ? btn("next", "Next screenshot", "›") : null;
  const img = lb.appendChild(document.createElement("img"));
  const cap = lb.appendChild(document.createElement("p"));
  document.body.append(lb);
  let idx = 0;
  const show = (i) => {
    idx = (i + shots.length) % shots.length;
    img.src = shots[idx].dataset.full;
    img.alt = shots[idx].alt;
    cap.textContent = shots.length > 1 ? `${shots[idx].alt} (${idx + 1} / ${shots.length})` : shots[idx].alt;
    if (!lb.open) lb.showModal();
  };
  shots.forEach((s, i) => {
    s.tabIndex = 0;
    s.setAttribute("role", "button");
    if (s.alt) s.setAttribute("aria-label", `View screenshot: ${s.alt}`);
    s.addEventListener("click", () => show(i));
    s.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); show(i); } });
  });
  closeBtn.addEventListener("click", () => lb.close());
  prevBtn?.addEventListener("click", () => show(idx - 1));
  nextBtn?.addEventListener("click", () => show(idx + 1));
  lb.addEventListener("click", (e) => { if (e.target === lb) lb.close(); });
  lb.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") { e.preventDefault(); show(idx + 1); }
    if (e.key === "ArrowLeft") { e.preventDefault(); show(idx - 1); }
  });
}

// Light / Dark theme toggle.
const themeBtn = document.querySelector("[data-theme-toggle]");
if (themeBtn) {
  const root = document.documentElement;
  const darkQuery = matchMedia("(prefers-color-scheme: dark)");
  const isDark = () => root.dataset.theme === "dark" || (!root.dataset.theme && darkQuery.matches);
  const syncTheme = () => {
    const dark = isDark();
    themeBtn.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
    themeBtn.setAttribute("aria-pressed", String(dark));
  };
  themeBtn.hidden = false;
  syncTheme();
  themeBtn.addEventListener("click", () => {
    const next = isDark() ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch {}
    document.querySelectorAll('meta[name="theme-color"]').forEach((m) => {
      m.removeAttribute("media");
      m.content = next === "dark" ? "#0e0e10" : "#ffffff";
    });
    syncTheme();
  });
}

// Copy-to-clipboard button on code blocks.
if (navigator.clipboard) {
  document.querySelectorAll(".prose pre > code").forEach((code) => {
    const pre = code.parentElement;
    const btn = pre.appendChild(document.createElement("button"));
    btn.type = "button";
    btn.className = "copy-btn";
    btn.textContent = "Copy";
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(code.textContent);
        btn.textContent = "Copied ✓";
        setTimeout(() => { btn.textContent = "Copy"; }, 1500);
      } catch {}
    });
  });
}
