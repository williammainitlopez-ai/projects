/* Social media video edits: load YouTube/Vimeo players only when clicked (fast page, no tracking
   until play) and let only one video play at a time. Without JS the links open the video. */
(function () {
  "use strict";
  document.querySelectorAll(".v-facade").forEach(function (a) {
    a.addEventListener("click", function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.button === 1) return;
      e.preventDefault();
      var f = document.createElement("iframe");
      f.src = a.dataset.embed;
      f.title = a.dataset.title + " (video player)";
      f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      f.allowFullscreen = true;
      a.replaceWith(f);
      f.focus();
    });
  });
  var videos = document.querySelectorAll(".video-card video");
  videos.forEach(function (v) {
    v.addEventListener("play", function () {
      videos.forEach(function (o) { if (o !== v) o.pause(); });
    });
  });
})();
