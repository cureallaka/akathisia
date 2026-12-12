/* What people tried: filter the list by kind of treatment and by name.
   Without JavaScript every row stays visible and the controls stay hidden. */
(function () {
  "use strict";

  var box = document.getElementById("tfilter");
  var input = document.getElementById("tsearch");
  var status = document.getElementById("tstatus");
  if (!box || !input || !status) return;

  var rows = Array.prototype.slice.call(document.querySelectorAll("li.trow"));
  var chips = Array.prototype.slice.call(box.querySelectorAll("button[data-kind]"));
  var kind = "";
  var timer = null;

  function apply() {
    var terms = input.value.toLowerCase().split(/\s+/).filter(Boolean);
    var shown = 0;
    rows.forEach(function (row) {
      var k = row.getAttribute("data-k") || "";
      var ok = (!kind || row.getAttribute("data-kind") === kind) &&
        terms.every(function (t) { return k.indexOf(t) !== -1; });
      row.hidden = !ok;
      if (ok) shown++;
    });
    if (shown === rows.length) status.textContent = "";
    else if (shown === 0) status.textContent = "No matches.";
    else status.textContent = "Showing " + shown + " of " + rows.length + ".";
  }

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      kind = chip.getAttribute("data-kind") || "";
      chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
      apply();
    });
  });
  input.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(apply, 120);
  });
  input.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && input.value) { input.value = ""; apply(); }
  });

  box.hidden = false;
})();
