/* Look up a drug or remedy. On the home page the list stays hidden until something is typed,
   and shows at most 12 matches, names that start with the text first. On /reports/ the whole
   A to Z list shows and is filtered. Enter opens the first match.
   Without JavaScript the box stays hidden: the home page links to /reports/, which lists everything. */
(function () {
  "use strict";

  var box = document.getElementById("find");
  var input = document.getElementById("find-q");
  var list = document.getElementById("find-list");
  var status = document.getElementById("find-status");
  if (!box || !input || !list || !status) return;

  var all = box.getAttribute("data-mode") === "all";
  var items = Array.prototype.slice.call(list.querySelectorAll("li"));
  var original = items.slice();
  var LIMIT = 12;
  var timer = null;

  function apply() {
    var q = input.value.toLowerCase().replace(/\s+/g, " ").trim();
    var terms = q ? q.split(" ") : [];
    var starts = [], contains = [];
    original.forEach(function (li) {
      var k = li.getAttribute("data-k") || "";
      if (!terms.length) return;
      if (!terms.every(function (t) { return k.indexOf(t) !== -1; })) return;
      if (k.indexOf(q) === 0 || (" " + k).indexOf(" " + terms[0]) === 0) starts.push(li); else contains.push(li);
    });
    var hits = starts.concat(contains);
    if (!terms.length) {
      original.forEach(function (li) { li.hidden = !all; list.appendChild(li); });
      list.hidden = !all;
      status.textContent = "";
      return;
    }
    if (!all) hits = hits.slice(0, LIMIT);
    original.forEach(function (li) { li.hidden = true; });
    hits.forEach(function (li) { li.hidden = false; list.appendChild(li); });
    list.hidden = hits.length === 0;
    status.textContent = hits.length ? "" : "No entry with that name. Brand names are not listed: try the generic name.";
  }

  input.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(apply, 80);
  });
  input.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && input.value) { input.value = ""; apply(); }
    if (e.key === "Enter") {
      apply();
      var a = list.hidden ? null : list.querySelector("li:not([hidden]) a");
      if (a && input.value.trim()) window.location.assign(a.getAttribute("href"));
    }
  });

  box.hidden = false;
  apply();
})();
