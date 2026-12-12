/* The home gallery: a preview window for each card. Screenshot or Live (the real page in a
   frame, laid out at 1440x900 and scaled to fit), arrow keys to step, L and S to switch, Esc
   to close. Without JavaScript every card is a plain link and the window never opens. */
(function () {
  "use strict";

  var lb = document.getElementById("lb");
  var cards = Array.prototype.slice.call(document.querySelectorAll(".card[data-href]"));
  if (!lb || !cards.length) return;

  function byId(id) { return document.getElementById(id); }
  var frame = byId("lb-frame"), foot = byId("lb-foot"), proj = byId("lb-proj"), title = byId("lb-title");
  var path = byId("lb-path"), open = byId("lb-open"), closeBtn = byId("lb-close"), stage = byId("lb-stage");
  var segs = Array.prototype.slice.call(lb.querySelectorAll(".seg button"));
  var liveSeg = lb.querySelector('.seg button[data-mode="live"]');

  var V = cards.map(function (c) {
    return {
      title: c.getAttribute("data-title"), project: c.getAttribute("data-project"), href: c.getAttribute("data-href"),
      shot: c.getAttribute("data-shot") || "", live: c.hasAttribute("data-live"), tab: c.hasAttribute("data-tab")
    };
  });
  var cur = 0, mode = "shot", lastFocus = null, revealTimer = 0;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  // The key help line: plain strings, and one-item arrays for keys.
  function help(parts) {
    foot.textContent = "";
    parts.forEach(function (p) { foot.appendChild(typeof p === "string" ? document.createTextNode(p) : el("kbd", "", p[0])); });
  }
  function fit() {
    var f = frame.querySelector("iframe");
    if (f) f.style.transform = "scale(" + frame.clientWidth / 1440 + ")";
  }

  function render() {
    var v = V[cur];
    var m = v.live ? mode : "shot";
    proj.className = "chip proj " + v.project;
    proj.textContent = v.project;
    title.textContent = v.title;
    path.textContent = "akathisia.ai" + v.href.split("#")[0];
    open.href = v.href;
    if (v.tab) { open.target = "_blank"; open.rel = "noopener"; open.textContent = "Open in a new tab ↗"; }
    else { open.removeAttribute("target"); open.removeAttribute("rel"); open.textContent = "Open"; }
    segs.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-mode") === m)); });
    liveSeg.disabled = !v.live;
    clearTimeout(revealTimer);
    frame.textContent = "";
    var steps = [["←"], " ", ["→"], " switch · "];
    if (m === "shot") {
      var img = el("img");
      img.src = v.shot;
      img.alt = v.title + " screenshot";
      frame.appendChild(img);
      help(steps.concat(v.live ? [["L"], " live · "] : ["Screenshot only · "], [["Esc"], " close"]));
    } else {
      var ld = el("div", "lb-loading", "Loading the live page…");
      var f = el("iframe", "is-loading");
      f.title = "Live " + v.title;
      frame.appendChild(ld);
      frame.appendChild(f);
      // Show the page on load, or after 2.5 s for pages whose load event comes late.
      var reveal = function () { f.classList.remove("is-loading"); if (ld.parentNode) ld.parentNode.removeChild(ld); };
      f.addEventListener("load", reveal);
      revealTimer = setTimeout(reveal, 2500);
      fit();
      f.src = v.href;
      help(["Live, at 1440×900 scaled to fit · "].concat(steps, [["S"], " screenshot · ", ["Esc"], " close"]));
    }
  }

  function openLb(i, m) {
    lastFocus = document.activeElement;
    cur = i;
    mode = m;
    lb.hidden = false;
    document.documentElement.classList.add("lb-open");
    render();
    closeBtn.focus();
  }
  function closeLb() {
    clearTimeout(revealTimer);
    lb.hidden = true;
    frame.textContent = "";
    document.documentElement.classList.remove("lb-open");
    if (lastFocus) lastFocus.focus();
  }
  function step(d) { cur = (cur + d + V.length) % V.length; render(); }
  function setMode(m) { if (mode !== m) { mode = m; render(); } }

  cards.forEach(function (c, i) {
    var shot = c.querySelector(".shot");
    var hint = c.querySelector(".hint");
    var live = c.querySelector("button[data-live]");
    if (shot && V[i].shot) {
      shot.setAttribute("aria-haspopup", "dialog");
      shot.setAttribute("aria-label", "Enlarge the " + V[i].title + " screenshot");
      if (hint) hint.hidden = false;
      shot.addEventListener("click", function (e) {
        if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        openLb(i, "shot");
      });
    }
    if (live) {
      live.hidden = false;
      live.addEventListener("click", function () { openLb(i, "live"); });
    }
  });

  segs.forEach(function (b) { b.addEventListener("click", function () { setMode(b.getAttribute("data-mode")); }); });
  closeBtn.addEventListener("click", closeLb);
  byId("lb-prev").addEventListener("click", function () { step(-1); });
  byId("lb-next").addEventListener("click", function () { step(1); });
  lb.addEventListener("click", function (e) { if (e.target === lb || e.target === stage) closeLb(); });
  if (window.ResizeObserver) new ResizeObserver(fit).observe(frame);
  else window.addEventListener("resize", fit);

  document.addEventListener("keydown", function (e) {
    if (lb.hidden || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === "Escape") closeLb();
    else if (e.key === "ArrowLeft") step(-1);
    else if (e.key === "ArrowRight") step(1);
    else if (e.key === "l" || e.key === "L") setMode("live");
    else if (e.key === "s" || e.key === "S") setMode("shot");
    else if (e.key === "Tab") {
      // Keep focus inside the window.
      var f = Array.prototype.slice.call(lb.querySelectorAll("a[href], button:not([disabled]), iframe"));
      if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
})();
