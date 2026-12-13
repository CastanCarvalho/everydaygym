// Every page: remembers the language picked with the flags, so the Portuguese home stops sending
// visitors with a browser in another language to en/.
document.querySelectorAll(".lang a[hreflang]").forEach((a) =>
  a.addEventListener("click", () => { try { localStorage.setItem("everydaygym-lang", a.hreflang.slice(0, 2)); } catch (e) {} }));
