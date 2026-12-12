/* Top 10 lists on the home page: show one list at a time, switched by the list
   buttons (and the left and right arrow keys). Without JavaScript every list stays visible. */
(function () {
  "use strict";

  var wrap = document.querySelector(".t10-wrap");
  if (!wrap) return;
  var lists = Array.prototype.slice.call(wrap.querySelectorAll("section.t10"));
  var chips = Array.prototype.slice.call(wrap.querySelectorAll(".t10-nav a"));
  if (lists.length < 2) return;
  var cur = 0;
  // The lists swap in place, so they lose their ids: a #list address then picks the
  // list without the browser jumping down to it.
  lists.forEach(function (l) { l.setAttribute("data-list", l.id); l.removeAttribute("id"); });

  function indexOf(id) {
    for (var i = 0; i < lists.length; i++) if (lists[i].getAttribute("data-list") === id) return i;
    return -1;
  }
  function wrapIndex(i) { return (i + lists.length) % lists.length; }

  function show(i, opts) {
    opts = opts || {};
    cur = wrapIndex(i);
    lists.forEach(function (l, k) { l.hidden = k !== cur; });
    chips.forEach(function (c, k) {
      if (k === cur) c.setAttribute("aria-current", "true");
      else c.removeAttribute("aria-current");
    });
    if (opts.hash !== false && history.replaceState) history.replaceState(null, "", "#" + lists[cur].getAttribute("data-list"));
  }

  chips.forEach(function (chip, k) {
    chip.addEventListener("click", function (e) {
      e.preventDefault();
      show(k);
    });
  });
  document.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    var t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    if (e.key === "ArrowRight") { show(cur + 1); e.preventDefault(); }
    else if (e.key === "ArrowLeft") { show(cur - 1); e.preventDefault(); }
  });
  window.addEventListener("hashchange", function () {
    var i = indexOf(location.hash.slice(1));
    if (i !== -1 && i !== cur) show(i, { hash: false });
  });

  wrap.classList.add("t10-js");
  var start = indexOf(location.hash.slice(1));
  show(start === -1 ? 0 : start, { hash: false });
  if (start !== -1) window.scrollTo(0, 0);
})();
