// Search: loads /search.json the first time it is needed.
const dialog = document.querySelector(".search");
const input = dialog.querySelector("input");
const status = dialog.querySelector(".status");
const results = dialog.querySelector(".results");
const opener = document.querySelector("[data-search]");
let index;

// "dom" finds "Đóm".
const plain = (s) => s.toLowerCase().replace(/đ/g, "d").normalize("NFD").replace(/\p{M}/gu, "");

const load = () => (index ??= fetch("/search.json")
  .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
  .then((items) => items.map((x) => ({ ...x, title: plain(x.t), all: plain([x.t, x.d, x.k].join(" ")) })))
  .catch((e) => { index = undefined; throw e; }));

const open = () => {
  if (dialog.open) return;
  dialog.showModal();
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
  const score = (x) => (x.title.startsWith(query) ? 0 : x.title.includes(query) ? 1 : words.every((w) => x.title.includes(w)) ? 2 : 3);
  const found = items.filter((x) => words.every((w) => x.all.includes(w)))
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
if (!/Mac|iPhone|iPad/.test(navigator.platform)) opener.querySelector("kbd").textContent = "Ctrl K";
opener.addEventListener("click", open);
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
