// VAJB appwindow.js 1.1 - behavior of an app window in Edge --app (RULES.md P3, UI20). Based on PDFactory.
// Include once on every page (after base.css). Usage:
//   appwin.centerInView(hitElement, scroller)   // a search hit (or any found element) in the middle of the view
//   appwin.menu(event, [[iconHtml, "Label", fn, {danger, disabled, key}], "-", ...])   // the app's own right-click menu;
//   "-" = separator, key = shortcut shown on the right ("Ctrl+C"); falsy items are skipped (build lists with conditions)
(function () {
  // P3: no browser menu (Save image as, Copy image link...) anywhere, except where text is typed or selected
  document.addEventListener("contextmenu", (e) => {
    if (e.defaultPrevented) return;
    if (e.target.closest("input, textarea, [contenteditable=true], [contenteditable='']")) return;
    if (String(window.getSelection() || "").trim()) return;
    e.preventDefault();
  });

  // UI20: the found element goes to the middle of the scrolling area (vertically and, if needed, horizontally)
  function centerInView(el, scroller) {
    if (!el) return;
    const host = scroller || document.scrollingElement;
    const r = el.getBoundingClientRect();
    const hr = host === document.scrollingElement ? { top: 0, left: 0 } : host.getBoundingClientRect();
    host.scrollTop += (r.top + r.height / 2) - (hr.top + host.clientHeight / 2);
    if (r.left < hr.left + 40 || r.right > hr.left + host.clientWidth - 40)
      host.scrollLeft += (r.left + r.width / 2) - (hr.left + host.clientWidth / 2);
  }

  function close() { document.querySelectorAll(".aw-menu").forEach((m) => m.remove()); }
  function menu(e, items) {
    e.preventDefault(); close();
    const m = document.createElement("div"); m.className = "aw-menu";
    let prev = "-";
    for (const it of items) {
      if (!it) continue;
      if (it === "-") { if (prev !== "-") m.appendChild(document.createElement("hr")); prev = "-"; continue; }
      prev = it;
      const [ic, label, fn, o = {}] = it;
      const b = document.createElement("button"); b.type = "button";
      if (o.danger) b.className = "danger";
      b.disabled = !!o.disabled;
      b.innerHTML = (ic || "") + "<span></span>"; b.querySelector("span").textContent = label;
      if (o.key) { const k = document.createElement("kbd"); k.textContent = o.key; b.appendChild(k); }
      b.onclick = () => { close(); fn(); };
      m.appendChild(b);
    }
    if (m.lastChild && m.lastChild.tagName === "HR") m.lastChild.remove();
    if (!m.children.length) return;
    document.body.appendChild(m);
    m.style.left = Math.min(e.clientX, innerWidth - m.offsetWidth - 8) + "px";
    m.style.top = Math.min(e.clientY, innerHeight - m.offsetHeight - 8) + "px";
    setTimeout(() => document.addEventListener("pointerdown", (ev) => { if (!m.contains(ev.target)) close(); }, { once: true }));
    document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") close(); }, { once: true });
  }

  window.appwin = { centerInView, menu, closeMenu: close };
})();
