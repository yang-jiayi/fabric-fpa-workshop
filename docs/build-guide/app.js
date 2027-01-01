// 構築手順書の動き：画面の切り替え、目次、コピー、写真の拡大。外のファイルは読まない
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const slides = $$(".slide"), ids = slides.map(s => s.id), stage = $("#stage"), toc = $("#toc"), lb = $("#lb");
  const main = slides.filter(s => s.dataset.part === "main").length;
  let at = -1;

  const fit = () => {
    const k = Math.min(innerWidth / 1920, innerHeight / 1080);
    stage.style.transform = `translate(${(innerWidth - 1920 * k) / 2}px, ${(innerHeight - 1080 * k) / 2}px) scale(${k})`;
  };
  addEventListener("resize", fit); fit();

  // Yu Gothic UIのないPCでは、文字の幅が変わる。図の文字は、決めた幅に収める。見出しや本文があふれた画面だけ、文字を少し小さくする
  const guard = () => slides.filter(s => !s.classList.contains("cover")).forEach(s => {
    const b = $(".body", s), on = s.classList.contains("on"); s.classList.add("on");
    for (const t of $$("text[data-w]", s)) if (t.getComputedTextLength() > t.dataset.w * 1.02) { t.setAttribute("textLength", t.dataset.w); t.setAttribute("lengthAdjust", "spacingAndGlyphs"); }
    const h = $("header", s); for (let z = 42; h.scrollWidth > h.clientWidth + 1 && z > 30;) $("h2", h).style.fontSize = `${z -= 2}px`;
    for (let k = +s.style.getPropertyValue("--k") || 1; b.scrollHeight > b.clientHeight + 2 && k > .7;) s.style.setProperty("--k", (k -= .03).toFixed(2));
    s.classList.toggle("on", on);
  });
  document.fonts.ready.then(guard);

  const name = s => `${s.dataset.step ? s.dataset.step + "　" : ""}${$("h1, h2", s)?.textContent.trim() ?? ""}`;
  const label = i => i < main ? `${i + 1} / ${main}` : `付録 ${i - main + 1} / ${slides.length - main}`;
  function show(i) {
    i = Math.max(0, Math.min(slides.length - 1, i));
    if (i === at) return;
    slides[at]?.classList.remove("on"); slides[i].classList.add("on"); at = i;
    const s = slides[i], ch = s.dataset.chapter;
    $("#page").textContent = label(i); $("#prev").disabled = i === 0; $("#next").disabled = i === slides.length - 1;
    $$("#where a").forEach(a => {
      const own = slides.filter(x => x.dataset.chapter === a.dataset.chapter), k = own.indexOf(s), done = slides.indexOf(own.at(-1)) < i;
      a.classList.toggle("now", a.dataset.chapter === ch); a.toggleAttribute("aria-current", a.dataset.chapter === ch);
      $("b", a).style.width = k >= 0 ? `${(k + 1) / own.length * 100}%` : done ? "100%" : "0";
    });
    $$("#toc a").forEach(a => a.classList.toggle("now", a.hash === "#" + s.id));
    $("#say").textContent = `${label(i)} ${name(s)}`;
    document.title = `${name(s)}｜構築手順`;
  }
  const go = i => { i = Math.max(0, Math.min(slides.length - 1, i)); if (i !== at) { show(i); location.hash = ids[i]; } };   // 先に画面を進める。hashchange を待つと、続けて速く押した分が消える
  const fromHash = () => { const i = ids.indexOf(decodeURIComponent(location.hash.slice(1))); show(i < 0 ? Math.max(at, 0) : i); };
  let moved = 0;
  addEventListener("hashchange", () => { moved++; fromHash(); }); fromHash();

  addEventListener("keydown", e => {
    if (e.ctrlKey || e.metaKey || e.altKey || lb.open) return;
    const typing = e.target.matches("input"), button = e.target.matches("button, a");
    if (toc.open) { if (e.key.toLowerCase() === "m" && !typing) { e.preventDefault(); toc.close(); } return; }
    if (typing) return;
    const k = e.key;
    if (k === "ArrowRight" || k === "ArrowDown" || k === "PageDown" || (k === " " && !e.shiftKey && !button)) { e.preventDefault(); go(at + 1); }
    else if (k === "ArrowLeft" || k === "ArrowUp" || k === "PageUp" || (k === " " && e.shiftKey && !button)) { e.preventDefault(); go(at - 1); }
    else if (k === "Home") { e.preventDefault(); go(0); }
    else if (k === "End") { e.preventDefault(); go(main - 1); }
    else if (k.toLowerCase() === "m") { e.preventDefault(); openToc(); }
  });
  $("#prev").onclick = () => go(at - 1); $("#next").onclick = () => go(at + 1);

  // 目次
  const find = $("#find"), kinds = $$("#toc [data-kind]");
  let kind = "all";
  const filter = () => {
    const w = find.value.trim().toLowerCase(); let n = 0;
    $$("#toc section").forEach(s => {
      let k = 0;
      $$("a", s).forEach(a => { const ok = (kind === "all" || a.dataset.kind === kind) && a.textContent.toLowerCase().includes(w); a.hidden = !ok; a.style.display = ok ? "" : "none"; k += ok; });
      s.hidden = !k; n += k;
    });
    $("#toc .none").hidden = n > 0;
  };
  kinds.forEach(b => b.onclick = () => { kind = b.dataset.kind; kinds.forEach(x => x.setAttribute("aria-pressed", x === b)); filter(); });
  find.oninput = filter;
  const openToc = () => { toc.showModal(); $("#toc a.now")?.scrollIntoView({ block: "center" }); };
  $("#open-toc").onclick = openToc; $("#toc .x").onclick = () => toc.close();
  toc.addEventListener("click", e => { if (e.target === toc || e.target.closest("a")) toc.close(); });

  // コピー
  async function copy(t) {
    try { await navigator.clipboard.writeText(t); return true; } catch {
      const a = document.createElement("textarea"); a.value = t; a.style.position = "fixed"; a.style.opacity = 0; document.body.append(a); a.select();
      const ok = document.execCommand("copy"); a.remove(); return ok;
    }
  }
  $$(".copy").forEach(b => b.onclick = async () => {
    const ok = await copy(b.parentElement.querySelector("pre").textContent); b.textContent = ok ? "コピーしました" : "選んでコピー";
    setTimeout(() => b.textContent = "コピー", 1600);
  });

  // 写真を大きくする
  $$(".zoom").forEach(b => b.onclick = () => {
    const i = $("img", b); $(".pic", lb).replaceChildren(...$(".pic", b).cloneNode(true).childNodes); $(".cap", lb).textContent = b.parentElement.querySelector("figcaption")?.textContent ?? i.alt.split("。")[0];
    lb.classList.remove("full"); lb.showModal();
  });
  const size = () => lb.classList.toggle("full");
  $("#lb-size").onclick = size; $("#lb-x").onclick = () => lb.close();
  lb.addEventListener("click", e => { if (e.target.matches("img")) size(); else if (e.target.matches(".all")) lb.close(); });

  // 付録を直接開いたときは、戻る先がないので、その付録を使う本編の画面に移る
  $$(".back").forEach(b => b.onclick = () => moved ? history.back() : location.hash = $(".head-side a", slides[at])?.hash || ids[0]);
})();
