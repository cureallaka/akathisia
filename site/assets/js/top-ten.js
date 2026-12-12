/* Top 10 lists on the home page: show one list at a time and cycle with buttons.
   Without JavaScript every list stays visible and the cycle buttons stay hidden. */
(function () {
  "use strict";

  var wrap = document.querySelector(".t10-wrap");
  if (!wrap) return;
  var lists = Array.prototype.slice.call(wrap.querySelectorAll("section.t10"));
  var chips = Array.prototype.slice.call(wrap.querySelectorAll(".t10-nav a"));
  var bars = Array.prototype.slice.call(wrap.querySelectorAll(".t10-bar"));
  var nav = wrap.querySelector(".t10-nav");
  if (lists.length < 2) return;
  var cur = 0;
  // The lists swap in place, so they lose their ids: a #list address then picks the
  // list without the browser jumping down to it.
  lists.forEach(function (l) { l.setAttribute("data-list", l.id); l.removeAttribute("id"); });

  function indexOf(id) {
    for (var i = 0; i < lists.length; i++) if (lists[i].getAttribute("data-list") === id) return i;
    return -1;
  }
  function title(i) { return lists[i].querySelector("h2").textContent; }
  function wrapIndex(i) { return (i + lists.length) % lists.length; }

  function show(i, opts) {
    opts = opts || {};
    cur = wrapIndex(i);
    lists.forEach(function (l, k) { l.hidden = k !== cur; });
    chips.forEach(function (c, k) {
      if (k === cur) c.setAttribute("aria-current", "true");
      else c.removeAttribute("aria-current");
    });
    var prev = title(wrapIndex(cur - 1)), next = title(wrapIndex(cur + 1));
    bars.forEach(function (bar) {
      bar.querySelector(".t10-pos").textContent = (cur + 1) + " / " + lists.length;
      var steps = bar.querySelectorAll(".t10-step");
      steps[0].setAttribute("aria-label", "Previous list: " + prev);
      steps[1].setAttribute("aria-label", "Next list: " + next);
      if (bar.classList.contains("t10-bar-bottom")) {
        steps[0].querySelector(".t10-lab").textContent = prev;
        steps[1].querySelector(".t10-lab").textContent = next;
      }
    });
    if (opts.hash !== false && history.replaceState) history.replaceState(null, "", "#" + lists[cur].getAttribute("data-list"));
    if (opts.focus) {
      // Bring the top of the lists back into view, then move focus to the new heading.
      if (nav.getBoundingClientRect().top < 0) nav.scrollIntoView({ block: "start" });
      lists[cur].querySelector("h2").focus({ preventScroll: true });
    }
  }

  chips.forEach(function (chip, k) {
    chip.addEventListener("click", function (e) {
      e.preventDefault();
      show(k);
    });
  });
  bars.forEach(function (bar) {
    bar.hidden = false;
    Array.prototype.forEach.call(bar.querySelectorAll(".t10-step"), function (b) {
      b.addEventListener("click", function () {
        show(cur + Number(b.getAttribute("data-step")), { focus: bar.classList.contains("t10-bar-bottom") });
      });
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
