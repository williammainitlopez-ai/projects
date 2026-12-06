/* Interface behaviour that works with or without motion: mobile menu and active nav link. */
(function () {
  "use strict";
  var btn = document.querySelector(".menu-btn");
  var menu = document.getElementById("site-menu");
  var label = btn && btn.querySelector(".menu-label");

  function setOpen(open, returnFocus) {
    btn.setAttribute("aria-expanded", String(open));
    document.documentElement.classList.toggle("menu-open", open);
    if (label) label.textContent = open ? "Close" : "Menu";
    if (!open && returnFocus) btn.focus();
  }

  if (btn && menu) {
    btn.addEventListener("click", function () {
      setOpen(btn.getAttribute("aria-expanded") !== "true", false);
    });
    menu.addEventListener("click", function (e) {
      if (e.target.closest("a")) setOpen(false, false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && btn.getAttribute("aria-expanded") === "true") setOpen(false, true);
    });
    document.addEventListener("click", function (e) {
      if (btn.getAttribute("aria-expanded") === "true" && !e.target.closest(".nav")) setOpen(false, false);
    });
    window.matchMedia("(min-width: 761px)").addEventListener("change", function (m) {
      if (m.matches) setOpen(false, false);
    });
  }

  /* Highlight the menu link for the section on screen. */
  if ("IntersectionObserver" in window) {
    var links = {};
    document.querySelectorAll('#site-menu a[href^="#"]').forEach(function (a) {
      links[a.getAttribute("href").slice(1)] = a;
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var a = links[en.target.id];
        if (!a) return;
        if (en.isIntersecting) {
          Object.keys(links).forEach(function (k) { links[k].removeAttribute("aria-current"); });
          a.setAttribute("aria-current", "location");
        }
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    Object.keys(links).forEach(function (id) {
      var sec = document.getElementById(id);
      if (sec) io.observe(sec);
    });
  }
})();
