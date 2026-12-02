/* Virtuvian: a small, always-visible way back to the home page, for pages outside the shared menu. */
(function(){
  if (document.getElementById("vh-home")) return;
  var css = "#vh-home{position:fixed;z-index:2147482000;top:max(12px,env(safe-area-inset-top));left:max(12px,env(safe-area-inset-left));display:inline-flex;align-items:center;gap:8px;height:42px;padding:0 16px;border:1px solid rgba(216,180,106,.55);border-radius:999px;background:rgba(12,14,26,.82);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);color:#d8b46a;font:600 14px/1 'Cinzel','Cormorant Garamond',Georgia,serif;letter-spacing:.08em;text-decoration:none;box-shadow:0 10px 30px rgba(0,0,0,.35);transition:background .25s,color .25s}#vh-home:hover,#vh-home:focus-visible{background:#d8b46a;color:#14100a;outline:none}#vh-home svg{width:16px;height:16px}@media print{#vh-home{display:none}}";
  var s = document.createElement("style"); s.textContent = css; document.head.appendChild(s);
  var a = document.createElement("a"); a.id = "vh-home"; a.href = "/"; a.setAttribute("aria-label", "Back to the home page of virtuvian.eu");
  a.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5h13V10"/><path d="M10 19.5v-5h4v5"/></svg>HOME';
  document.body.appendChild(a);
})();
