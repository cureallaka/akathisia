/* Research page: one filter box over the lists the build wrote.
   Without this file every list is simply shown in full. */
(function () {
  "use strict";

  var box = document.getElementById("filter-box");
  var input = document.getElementById("filter");
  var status = document.getElementById("filter-status");
  if (!box || !input || !status) return;

  var items = Array.prototype.slice.call(document.querySelectorAll("li[data-k]"));
  var sections = Array.prototype.slice.call(document.querySelectorAll(".rlist-section"));
  var timer = 0;

  function apply() {
    var terms = input.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    var shown = 0;
    items.forEach(function (li) {
      var key = li.getAttribute("data-k") || "";
      var ok = terms.every(function (t) { return key.indexOf(t) !== -1; });
      li.hidden = !ok;
      if (ok) shown++;
    });
    sections.forEach(function (s) {
      s.hidden = !s.querySelector("li[data-k]:not([hidden])");
    });
    status.textContent = !terms.length ? "" : shown === 0 ? "No matches." : shown === 1 ? "1 match." : shown + " matches.";
  }

  box.hidden = false;
  input.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(apply, 120);
  });
  input.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && input.value) { input.value = ""; apply(); }
  });
})();
