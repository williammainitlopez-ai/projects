/* Portfolio motion, built on GSAP + ScrollTrigger.
 *
 * Accessibility rules this file follows (WCAG 2.2 AA):
 *  - Nothing runs if the visitor prefers reduced motion (html.anim is never set).
 *  - Without JavaScript, or if GSAP fails to load, all content stays visible.
 *  - Every animation plays once or follows the visitor's own scroll/pointer; nothing loops on its own.
 *  - Content reached by keyboard is revealed instantly.
 */
(function () {
  "use strict";
  var root = document.documentElement;
  if (!root.classList.contains("anim")) return;
  if (!window.gsap || !window.ScrollTrigger) { root.classList.remove("anim"); return; }

  gsap.registerPlugin(ScrollTrigger);
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  var ease = "power3.out";

  /* If the visitor switches on reduced motion mid-visit, stop everything and show all content. */
  var rm = window.matchMedia("(prefers-reduced-motion: reduce)");
  function killAll() {
    ScrollTrigger.getAll().forEach(function (t) { t.kill(); });
    gsap.globalTimeline.clear();
    gsap.set(".reveal, .hero-text > *, .hero-photo, .ch, .count, .work, .hero-chart, .hero-chart *", { clearProps: "all" });
    root.classList.remove("anim");
  }
  if (rm.addEventListener) rm.addEventListener("change", function (e) { if (e.matches) killAll(); });

  /* ---------- Hero intro ---------- */
  var intro = gsap.timeline({ defaults: { ease: ease } });
  intro
    .fromTo(".hero .status", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .6 })
    .fromTo(".hero h1 .ch",
      { opacity: 0, yPercent: 110, rotate: 8 },
      { opacity: 1, yPercent: 0, rotate: 0, duration: .8, stagger: .035 }, "-=.3")
    .fromTo(".hero .role, .hero .tagline", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: .7, stagger: .12 }, "-=.5")
    .fromTo(".hero .actions", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .6 }, "-=.4")
    .fromTo(".hero-photo",
      { opacity: 0, scale: .88, rotate: -4, y: 30 },
      { opacity: 1, scale: 1, rotate: 0, y: 0, duration: 1.1, ease: "elastic.out(1, 0.75)" }, .35)
    .fromTo(".hero .facts", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .6 }, "-=.7")
    .add(countUp, "-=.5")
    .add(drawChart(), "-=1.1");

  /* Growth chart: bars rise, the trend line draws, the arrow and dot pop in. Plays once;
     hovering the chart replays it. */
  function drawChart() {
    var t = gsap.timeline();
    var chart = document.querySelector(".hero-chart");
    if (!chart) return t;
    var trend = chart.querySelector(".trend");
    var len = trend.getTotalLength();
    t.fromTo(chart, { opacity: 0, y: 30, scale: .9 }, { opacity: 1, y: 0, scale: 1, duration: .6, ease: "back.out(1.6)" })
     .fromTo(chart.querySelectorAll(".bars rect"), { scaleY: 0 }, { scaleY: 1, duration: .7, ease: "power3.out", stagger: .09 }, "-=.2")
     .fromTo(trend, { strokeDasharray: len, strokeDashoffset: len }, { strokeDashoffset: 0, duration: 1.1, ease: "power2.inOut" }, "-=.6")
     .fromTo(chart.querySelector(".arrow"), { opacity: 0, x: -8, y: 8 }, { opacity: 1, x: 0, y: 0, duration: .4, ease: "back.out(3)" }, "-=.2")
     .fromTo(chart.querySelector(".pulse-dot"), { scale: 0 }, { scale: 1, duration: .5, ease: "elastic.out(1, .4)" }, "-=.3");
    if (finePointer) chart.addEventListener("pointerenter", function () { if (!t.isActive()) t.restart(true); });
    return t;
  }

  /* Count the stats up from zero. Screen readers already have the final value. */
  function countUp() {
    document.querySelectorAll(".count").forEach(function (el, i) {
      var to = parseInt(el.getAttribute("data-to"), 10) || 0;
      var suffix = el.getAttribute("data-suffix") || "";
      var obj = { v: 0 };
      gsap.to(obj, {
        v: to, duration: 1.6 + i * .15, ease: "power2.out",
        onUpdate: function () { el.textContent = Math.round(obj.v) + suffix; }
      });
    });
  }

  /* Hero photo drifts slower than the page as you scroll (parallax). */
  gsap.to(".hero-photo img", {
    yPercent: 10, ease: "none",
    scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true }
  });
  gsap.to(".hero-text", {
    y: -60, opacity: .35, ease: "none",
    scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true }
  });

  /* ---------- Scroll progress bar ---------- */
  gsap.to(".progress", {
    scaleX: 1, ease: "none",
    scrollTrigger: { start: 0, end: "max", scrub: .3 }
  });

  /* ---------- Section headings: rise in and draw the accent line ---------- */
  gsap.utils.toArray("section h2.reveal").forEach(function (h) {
    gsap.timeline({ scrollTrigger: { trigger: h, start: "top 88%", once: true } })
      .fromTo(h, { opacity: 0, y: 40, clipPath: "inset(0 0 100% 0)" },
                 { opacity: 1, y: 0, clipPath: "inset(0 0 0% 0)", duration: .9, ease: ease })
      .fromTo(h, { "--line": 0 }, { "--line": 1, duration: .6, ease: "power2.inOut" }, "-=.4");
  });

  /* ---------- Everything else marked .reveal: batched, staggered entrances ---------- */
  var rest = gsap.utils.toArray(".reveal").filter(function (el) { return !el.matches("h2"); });
  gsap.set(rest, { opacity: 0, y: 48 });
  ScrollTrigger.batch(rest, {
    start: "top 90%",
    once: true,
    onEnter: function (batch) {
      gsap.to(batch, {
        opacity: 1, y: 0, duration: .9, ease: ease, stagger: .1, overwrite: true,
        clearProps: "transform"
      });
    }
  });

  /* Skill chips pop in one after another. */
  gsap.utils.toArray(".chips").forEach(function (list) {
    gsap.from(list.children, {
      scale: .6, opacity: 0, duration: .45, ease: "back.out(2)", stagger: .03,
      scrollTrigger: { trigger: list, start: "top 90%", once: true }
    });
  });

  /* Experience timeline line draws as you scroll through it. */
  var tl = document.querySelector(".timeline");
  if (tl) {
    gsap.fromTo(tl, { "--draw": 0 }, {
      "--draw": 1, ease: "none",
      scrollTrigger: { trigger: tl, start: "top 75%", end: "bottom 60%", scrub: .5 }
    });
  }

  /* Keyboard users: anything that receives focus is shown immediately. */
  document.addEventListener("focusin", function (ev) {
    var el = ev.target.closest && ev.target.closest(".reveal");
    if (el) gsap.set(el, { opacity: 1, y: 0, clearProps: "transform" });
  });

  /* ---------- Pointer-only effects (skipped on touch screens) ---------- */
  if (finePointer) {
    /* Soft light follows the cursor around the hero. */
    var hero = document.querySelector(".hero");
    var glow = document.querySelector(".hero-glow");
    if (hero && glow) {
      var gx = gsap.quickTo(glow, "x", { duration: .8, ease: "power3" });
      var gy = gsap.quickTo(glow, "y", { duration: .8, ease: "power3" });
      hero.addEventListener("pointerenter", function () { gsap.to(glow, { opacity: 1, duration: .5 }); });
      hero.addEventListener("pointerleave", function () { gsap.to(glow, { opacity: 0, duration: .5 }); });
      hero.addEventListener("pointermove", function (e) {
        var r = hero.getBoundingClientRect();
        gx(e.clientX - r.left); gy(e.clientY - r.top);
      });
    }

    /* Photo tilts toward the cursor. */
    var photo = document.querySelector(".hero-photo");
    if (photo) {
      gsap.set(photo, { transformPerspective: 900 });
      var rx = gsap.quickTo(photo, "rotationX", { duration: .6, ease: "power3" });
      var ry = gsap.quickTo(photo, "rotationY", { duration: .6, ease: "power3" });
      photo.addEventListener("pointermove", function (e) {
        var r = photo.getBoundingClientRect();
        ry(((e.clientX - r.left) / r.width - .5) * 14);
        rx(-((e.clientY - r.top) / r.height - .5) * 14);
      });
      photo.addEventListener("pointerleave", function () { rx(0); ry(0); });
    }

    /* Work cards tilt in 3D and lift under the cursor. */
    document.querySelectorAll(".work").forEach(function (card) {
      gsap.set(card, { transformPerspective: 1000 });
      var cx = gsap.quickTo(card, "rotationX", { duration: .5, ease: "power3" });
      var cy = gsap.quickTo(card, "rotationY", { duration: .5, ease: "power3" });
      card.addEventListener("pointerenter", function () { gsap.to(card, { y: -8, duration: .4, ease: ease }); });
      card.addEventListener("pointermove", function (e) {
        var r = card.getBoundingClientRect();
        cy(((e.clientX - r.left) / r.width - .5) * 10);
        cx(-((e.clientY - r.top) / r.height - .5) * 10);
      });
      card.addEventListener("pointerleave", function () {
        cx(0); cy(0); gsap.to(card, { y: 0, duration: .5, ease: ease });
      });
    });

    /* Magnetic buttons: they lean toward the cursor, then spring back. */
    document.querySelectorAll(".btn, .logo").forEach(function (btn) {
      var mx = gsap.quickTo(btn, "x", { duration: .4, ease: "power3" });
      var my = gsap.quickTo(btn, "y", { duration: .4, ease: "power3" });
      btn.addEventListener("pointermove", function (e) {
        var r = btn.getBoundingClientRect();
        mx((e.clientX - r.left - r.width / 2) * .3);
        my((e.clientY - r.top - r.height / 2) * .4);
      });
      btn.addEventListener("pointerleave", function () {
        gsap.to(btn, { x: 0, y: 0, duration: .7, ease: "elastic.out(1, 0.4)" });
      });
    });
  }

  /* Recalculate positions once images have loaded. */
  window.addEventListener("load", function () { ScrollTrigger.refresh(); });
})();
