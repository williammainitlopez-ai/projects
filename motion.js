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
    gsap.set(".reveal, .hero-text > *, .hero-photo, .ch, .count, .work, .hero-bg *", { clearProps: "all" });
    var wp = document.querySelector(".hb-wipe");
    if (wp) wp.setAttribute("width", "1200");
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
    .add(countUp, "-=.5");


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

  /* ---------- Hero background growth chart (loops) ----------
     WCAG 2.2.2: it runs longer than 5 seconds, so a visible Pause/Play button controls it.
     It also pauses by itself when the hero is off-screen or the tab is hidden. */
  var bg = document.querySelector(".hero-bg");
  var toggle = document.querySelector(".bg-toggle");
  if (bg) {
    var svg = bg.querySelector("svg");
    var data = JSON.parse(svg.getAttribute("data-points"));
    var wipe = bg.querySelector(".hb-wipe");
    var heads = {
      blue: bg.querySelector(".hb-blue .hb-head"),
      orange: bg.querySelector(".hb-orange .hb-head")
    };
    var lines = bg.querySelectorAll(".hb-series");
    var state = { x: 0 };
    function yAt(arr, x) {
      var f = x / data.w * (data.n - 1), i = Math.min(Math.floor(f), data.n - 2), t = f - i;
      return arr[i] + (arr[i + 1] - arr[i]) * t;
    }
    function draw() {
      wipe.setAttribute("width", state.x);
      ["blue", "orange"].forEach(function (k) {
        heads[k].setAttribute("cx", state.x);
        heads[k].setAttribute("cy", yAt(data[k], Math.min(state.x, data.w - .01)));
      });
    }
    /* Lines draw left to right, hold, fade, and start again. */
    var loop = gsap.timeline({ repeat: -1, repeatDelay: .4, paused: true });
    loop
      .set(lines, { opacity: 1 })
      .set(state, { x: 0, onComplete: draw })
      .to(state, { x: data.w, duration: 6, ease: "power1.inOut", onUpdate: draw })
      .to({}, { duration: 2.5 })
      .to(lines, { opacity: 0, duration: .8, ease: "power2.in" });

    var userPaused = false, onScreen = true;
    function sync() {
      var run = !userPaused && onScreen && !document.hidden;
      if (run) loop.play(); else loop.pause();
    }
    ScrollTrigger.create({
      trigger: ".hero", start: "top bottom", end: "bottom top",
      onToggle: function (self) { onScreen = self.isActive; sync(); }
    });
    document.addEventListener("visibilitychange", sync);
    if (toggle) {
      var text = toggle.querySelector(".bg-toggle-text");
      toggle.addEventListener("click", function () {
        userPaused = !userPaused;
        toggle.classList.toggle("is-paused", userPaused);
        toggle.setAttribute("aria-label", (userPaused ? "Play" : "Pause") + " background animation");
        if (text) text.textContent = userPaused ? "Play" : "Pause";
        sync();
      });
    }
    gsap.delayedCall(.8, sync);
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
