// 操作手順の動き：ページの切り替え、組、絞り込み、探す、写真、コピー、印刷。外のファイルは読まない
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const pages = $$(".page"), body = document.body, toc = $("#toc ol"), side = $("#side"), view = $("#view"), find = $("#find");
  const store = {
    get: k => { try { return localStorage.getItem("step-guide-" + k); } catch { return null; } },
    set: (k, v) => { try { localStorage.setItem("step-guide-" + k, v); } catch { /* 覚えられないときは、毎回選ぶ */ } }
  };
  const el = (tag, text = "") => { const e = document.createElement(tag); e.textContent = text; return e; };
  const title = p => $("h1", p).textContent;
  let at = null, team = "", role = "";
  document.documentElement.classList.add("js");

  // ---- 組
  const names = new Set($$("#team button").map(b => b.dataset.t));
  const mine = e => !team || !e.dataset.teams || e.dataset.teams.split(" ").includes(team);
  function setTeam(t) {
    team = names.has(t) ? t : ""; body.dataset.team = team; store.set("team", team);
    $$("#team button").forEach(b => b.setAttribute("aria-pressed", b.dataset.t === team));
    $$("[data-teams]").forEach(e => e.classList.toggle("notmine", !mine(e)));
    $$(".assign tr").forEach(r => r.classList.toggle("mine", !!team && r.dataset.team === team));
    $$(".card").forEach(c => { const own = $$("tr[data-team]", c); c.classList.toggle("empty", !!team && own.length > 0 && !own.some(r => r.dataset.team === team)); });
    $$(".other").forEach(p => {   // ほかの組だけが行うページを開いたとき
      const page = p.closest(".page"); p.hidden = mine(page); if (p.hidden) return;
      const to = pages.find(x => x !== page && x.dataset.chapter === page.dataset.chapter && x.dataset.role === page.dataset.role && x.dataset.teams && mine(x));
      p.textContent = `この手順は、組${page.dataset.teams.split(" ").join("、")}が行います。`;
      if (to) { const a = el("a", title(to)); a.href = "#" + to.id; p.append(`組${team}の手順は、`, a, "です。"); }
    });
  }
  $$("#team button").forEach(b => b.onclick = () => { setTeam(b.dataset.t); outline(); });

  // ---- ページ
  const forRole = (e, r = e.dataset.role) => !role || !r || r.split(" ").some(x => x === role || x === "全員");
  function outline() {
    const items = $$(".step", at).map(s => [s.id, $(".n", s).textContent, s.dataset.short]);
    toc.replaceChildren(...(items.length ? items : $$("h2", at).map(h => [h.id, "", h.textContent])).map(([id, n, t]) => {
      const li = el("li"), a = el("a"); a.href = "#" + id; if (n) a.append(el("i", n)); else a.style.gridTemplateColumns = "1fr"; a.append(el("span", t)); li.append(a); return li;
    }));
    spy();
  }
  function turn() {
    const s = pages.filter(p => forRole(p) || p === at), i = s.indexOf(at);
    for (const [q, p] of [["#prev", s[i - 1]], ["#next", s[i + 1]]]) { const a = $(q); a.classList.toggle("off", !p); a.href = p ? "#" + p.id : "#"; $("b", a).textContent = p ? title(p) : ""; }
  }
  function spy() {
    const a = $$("a", toc), top = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) + 40; if (!a.length) return;
    let now = a[0]; for (const x of a) if (document.getElementById(x.hash.slice(1)).getBoundingClientRect().top <= top) now = x;
    if (scrollY > 0 && innerHeight + scrollY >= document.documentElement.scrollHeight - 4) now = a.at(-1);
    a.forEach(x => x.classList.toggle("now", x === now));
  }
  function show() {
    const id = decodeURIComponent(location.hash.slice(1)), e = id ? document.getElementById(id) : null, p = e?.closest(".page") ?? at ?? pages[0];
    if (p !== at) {
      at?.classList.remove("on"); p.classList.add("on"); at = p; document.title = `${title(p)}｜Fabric Planning Workshop 操作手順`;
      $$(".ch li", side).forEach(li => { const on = $("a", li).hash === "#" + p.id; li.classList.toggle("now", on); if (on) { li.closest("details").open = true; $("a", li).setAttribute("aria-current", "page"); } else $("a", li).removeAttribute("aria-current"); });
      outline(); turn(); $("#say").textContent = title(p);
      const li = $(".ch li.now", side), box = $(".list", side); if (li) { const r = li.getBoundingClientRect(), b = box.getBoundingClientRect(); if (r.top < b.top || r.bottom > b.bottom) box.scrollTop += r.top - b.top - b.height / 3; }
    }
    menu(false);
    if (e && e !== p) e.scrollIntoView(); else scrollTo(0, 0);
    spy();
  }
  addEventListener("hashchange", show); addEventListener("scroll", spy, { passive: true });
  document.addEventListener("click", e => { const a = e.target.closest("a[href^='#']"); if (a?.hash && a.hash === location.hash) { e.preventDefault(); show(); } });   // 同じ所をもう一度押したとき

  // ---- 左の一覧
  const filter = $("#filter"), norm = s => s.normalize("NFKC").toLowerCase();
  function narrow() {
    const w = norm(filter.value.trim()); let n = 0;
    $$(".ch", side).forEach(d => {
      const head = norm($("summary", d).textContent).includes(w); let k = 0;
      $$("li", d).forEach(li => { const ok = (!role || li.dataset.role.split(" ").some(x => x === role || x === "全員")) && (head || norm($("a > span", li).textContent).includes(w)); li.hidden = !ok; k += ok; });
      d.hidden = !k; n += k; d.open = w || role ? k > 0 : !!$(".now", d);
    });
    $$(".grp", side).forEach(g => { let e = g.nextElementSibling, any = false; while (e?.matches(".ch")) { any ||= !e.hidden; e = e.nextElementSibling; } g.hidden = !any; });
    $(".list .none").hidden = n > 0;
  }
  filter.oninput = narrow;
  $$(".by button").forEach(b => b.onclick = () => { role = b.dataset.role; $$(".by button").forEach(x => x.setAttribute("aria-pressed", x === b)); narrow(); turn(); });
  function menu(open) { body.classList.toggle("menu", open); $("#menu").setAttribute("aria-expanded", open); }
  $("#menu").onclick = () => menu(!body.classList.contains("menu"));
  addEventListener("click", e => { if (body.classList.contains("menu") && !e.target.closest("#side, #top")) menu(false); });

  // ---- コピー
  async function copy(t) {
    try { await navigator.clipboard.writeText(t); return true; } catch {
      const a = el("textarea", t); a.style.position = "fixed"; a.style.opacity = 0; body.append(a); a.select(); const ok = document.execCommand("copy"); a.remove(); return ok;
    }
  }
  $$("button.chip").forEach(b => b.onclick = async () => {
    const i = $("i", b), ok = await copy(b.dataset.copy); i.textContent = ok ? "コピー済み" : "選んでコピー"; b.classList.toggle("done", ok); $("#say").textContent = ok ? "コピーしました" : "";
    setTimeout(() => { i.textContent = "コピー"; b.classList.remove("done"); }, 1500);
  });

  // ---- 写真。前と次は、ページをまたいで続く
  const shots = $$(".zoom"); let k = 0;
  function photo(i) {
    k = i; const z = shots[i], s = z.closest(".step"), page = z.closest(".page"), im = $(".im", view), own = shots.filter(x => page.contains(x));
    im.style.cssText = z.style.cssText; $("img", im).src = $("img", z).src; $("img", im).alt = $("img", z).alt; $$(".mark", im).forEach(m => m.remove()); $$(".mark", z).forEach(m => im.append(m.cloneNode(true)));
    $(".bar p", view).replaceChildren(el("small", `${title(page)}　${own.indexOf(z) + 1} / ${own.length}`), (s ? $(".n", s).textContent + "　" + plain($(".do", s)) : $("img", z).alt));
    $(".p", view).disabled = i === 0; $(".q", view).disabled = i === shots.length - 1; place();
  }
  function place() {
    const full = view.classList.contains("full"), pic = $(".pic", view), m = $(".mark", view), im = $(".im", view); $(".s", view).textContent = full ? "全体を見る" : "元の大きさ"; pic.scrollTo(0, 0);
    if (full && m) pic.scrollTo(im.offsetLeft + m.offsetLeft + m.offsetWidth / 2 - pic.clientWidth / 2, im.offsetTop + m.offsetTop + m.offsetHeight / 2 - pic.clientHeight / 2);   // 押す所を中央に
  }
  const move = d => { if (shots[k + d]) photo(k + d); }, size = () => { view.classList.toggle("full"); place(); };
  shots.forEach((z, i) => z.onclick = () => { view.classList.remove("full"); view.showModal(); photo(i); });
  $(".p", view).onclick = () => move(-1); $(".q", view).onclick = () => move(1); $(".s", view).onclick = size; $(".im", view).onclick = size; $(".x", view).onclick = () => view.close();
  view.addEventListener("click", e => { if (e.target.matches(".pic")) view.close(); });
  addEventListener("keydown", e => { if (view.open && (e.key === "ArrowRight" || e.key === "ArrowLeft")) { e.preventDefault(); move(e.key === "ArrowRight" ? 1 : -1); } });
  view.addEventListener("close", () => { const s = shots[k].closest(".step"); if (!s) return; const r = s.getBoundingClientRect(); if (s.closest(".page") !== at || r.top > innerHeight || r.bottom < 80) location.hash = s.id; });

  // ---- 探す
  const input = $("#words-in"), list = $("#find ul"), none = $("#find .none"); let on = 0, all = [];
  function plain(e) {   // 画面に出ている文字だけにする
    const c = e.cloneNode(true); $$(".chip i, .tc, .n, .none, .pick, .where, .cap, .pic", c).forEach(x => x.remove());
    $$(".tk", c).forEach(x => x.textContent = $(`[data-t="${team || 0}"]`, x).textContent); if (team) $$(`tr[data-team]:not([data-team="${team}"])`, c).forEach(x => x.remove());
    $$("p, div, td, th, h2, h3, li, small, .tagbox > b, .before > b, .result > b, .line, .chip", c).forEach(x => x.append("　")); return c.textContent.replace(/\s+/g, " ").trim();
  }
  function index() {   // [移動先, ページの題名, 章, 文, 手順の番号]
    return pages.flatMap(p => {
      const t = title(p), c = $(".crumb", p).textContent, s = $$(".step", p);
      if (s.length) return [[p.id, t, c, [".goal", ".before", ".result", ".page > .card", ".tail > .card"].flatMap(q => $$(q, p)).map(plain).join("　"), ""], ...s.map(x => [x.id, t, c, plain($(".b", x)), $(".n", x).textContent])];
      return [[p.id, t, c, $(".goal", p)?.textContent ?? "", ""], ...$$("h2", p).map(h => { let e = h.nextElementSibling, s = h.textContent + "　"; while (e && e.tagName !== "H2") { s += plain(e) + "　"; e = e.nextElementSibling; } return [h.id, t, c, s, ""]; })];
    });
  }
  function search() {
    const w = norm(input.value).split(/\s+/).filter(Boolean), rank = ([, t, , b, n]) => { const x = norm(t), y = norm(b); return !n && w.every(q => x.includes(q)) ? 3 : w.every(q => y.includes(q)) ? 2 : !n && w.every(q => x.includes(q) || y.includes(q)) ? 1 : 0; };
    const hit = w.length ? all.map(x => [rank(x), x]).filter(([r]) => r).sort((a, b) => b[0] - a[0]).slice(0, 40).map(([, x]) => x) : []; on = 0;
    list.replaceChildren(...hit.map(([id, t, c, b, n], i) => {
      const li = el("li"), a = el("a"), p = el("p"), at = w.map(q => norm(b).indexOf(q)).filter(i => i >= 0), from = at.length ? Math.max(0, Math.min(...at) - 24) : 0; let rest = b.slice(from, from + 90);
      a.href = "#" + id; a.onclick = () => find.close(); if (from) p.append("…");
      while (rest) {
        const r = norm(rest), j = w.map(q => [r.indexOf(q), q.length]).filter(([i]) => i >= 0).sort((a, b) => a[0] - b[0])[0];
        if (!j || r.length !== rest.length) { p.append(rest); break; }
        p.append(rest.slice(0, j[0]), el("mark", rest.slice(j[0], j[0] + j[1]))); rest = rest.slice(j[0] + j[1]);
      }
      if (from + 90 < b.length) p.append("…"); a.append(el("small", c), el("b", t + (n ? `　手順${n}` : "")), p); li.append(a); li.classList.toggle("on", !i); return li;
    }));
    none.textContent = w.length && !hit.length ? "見つかりません。言葉を短くすると、見つかることがあります。" : "";
  }
  const ask = () => { all = index(); find.showModal(); input.select(); search(); };
  $("#ask").onclick = ask; $("#find .x").onclick = () => find.close(); input.oninput = search; find.addEventListener("click", e => { if (e.target === find) find.close(); });
  input.onkeydown = e => {
    if (e.key === "Escape" && !e.isComposing) { e.preventDefault(); find.close(); return; }   // 検索の欄のEscは、文字を消すだけなので
    const li = [...list.children], d = { ArrowDown: 1, ArrowUp: -1 }[e.key]; if (e.isComposing || !li.length) return;
    if (d) { e.preventDefault(); li[on].classList.remove("on"); on = (on + d + li.length) % li.length; li[on].classList.add("on"); li[on].scrollIntoView({ block: "nearest" }); }
    else if (e.key === "Enter") { e.preventDefault(); const h = $("a", li[on]).hash; find.close(); if (location.hash === h) show(); else location.hash = h; }
  };
  addEventListener("keydown", e => { if (find.open || view.open || e.target.matches("input")) return; if ((e.key === "/" && !e.ctrlKey && !e.altKey) || (e.key.toLowerCase() === "k" && (e.ctrlKey || e.metaKey))) { e.preventDefault(); ask(); } });

  // ---- 印刷
  $$(".print").forEach(b => b.onclick = () => { body.classList.add("one"); print(); }); addEventListener("afterprint", () => body.classList.remove("one"));

  setTeam(store.get("team") ?? ""); show(); narrow();
})();
