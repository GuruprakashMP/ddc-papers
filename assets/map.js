/* Map page: the database as a tree that opens branch by branch.
 *
 * assets/data/map.json lists the chemistry areas with their paper counts; each area's tree
 * (map-<area>.json: topics, sub-topics or methods, authors, papers) is loaded when the area is
 * first opened. Opening a branch closes its open siblings, so the map stays readable. Papers
 * are shown PAPERS_STEP at a time; a paper opens at the publisher (its DOI). */
(function () {
  "use strict";
  var box = document.getElementById("map");
  if (!box) return;
  var NS = "http://www.w3.org/2000/svg";
  var ROOT = document.body.getAttribute("data-root") || "";
  var PAPERS_STEP = 20;
  var TITLE_MAX = 90;
  var ROW = 40, PAPER_ROW = 28, GAP = 56;
  var COLORS = {
    "Catalysis": "#c2410c", "Synthesis & Reactions": "#b45309", "Drug Discovery": "#be123c",
    "Molecular Properties & Design": "#7c3aed", "Materials": "#0f766e",
    "Energy & Electrochemistry": "#a16207", "Polymers & Soft Matter": "#9d174d",
    "Computational Chemistry": "#1d4ed8", "Spectroscopy & Analysis": "#4d7c0f",
    "Environmental Chemistry": "#15803d", "Chemical Engineering": "#475569",
    "AI Methods & Tools": "#0e7490"
  };
  var PILL_FONT = "600 13px Inter, system-ui, sans-serif";
  var COUNT_FONT = "500 12px Inter, system-ui, sans-serif";

  var measureCtx = document.createElement("canvas").getContext("2d");
  function textWidth(s, font) { measureCtx.font = font; return measureCtx.measureText(s).width; }
  function fmt(n) { return Number(n).toLocaleString("en-US"); }
  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) if (attrs[k] != null) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function cut(s, n) { s = String(s || ""); return s.length > n ? s.slice(0, n - 1).replace(/\s+\S*$/, "") + "…" : s; }

  // ---------------------------------------------------------------- the tree
  var nextId = 0, byId = {};
  function node(kind, name, count, parent, extra) {
    var n = { id: ++nextId, kind: kind, name: name, count: count, parent: parent, children: null,
              open: false, x: 0, y: 0, px: null, py: null, color: parent ? parent.color : "#1e3a6e" };
    for (var k in extra || {}) n[k] = extra[k];
    byId[n.id] = n;
    return n;
  }
  var root = null;

  /* A node of an area file: a topic with sub-topics or methods ("k"), or with papers ("i");
   * either may list authors ("a"). Paper rows are [title, DOI or URL, journal, year]. */
  function row(d, i) {
    var r = d.p[i] || [];
    var link = /^https?:\/\//.test(r[1] || "") ? r[1] : "https://doi.org/" + r[1];
    return [r[0] || "", link, d.j[r[2]] || "", r[3] || ""];
  }
  function build(j, parent, d) {
    return node(j.i ? "group" : "topic", j.n, j.c, parent, {
      spec: j.k || null, authorList: j.a || null, data: d, shown: 0,
      papers: j.i ? j.i.map(function (i) { return row(d, i); }) : null
    });
  }

  function childrenOf(n) {
    if (n.kind === "folder")
      return n.authorList.map(function (a) {
        return node("author", a[0], a[1].length, n, {
          shown: 0, papers: a[1].map(function (i) { return row(n.data, i); }) });
      });
    var kids = [];
    if (n.authorList) kids.push(node("folder", "Authors", n.authorList.length, n,
                                     { authorList: n.authorList, data: n.data }));
    if (n.spec) n.spec.forEach(function (j) { kids.push(build(j, n, n.data)); });
    if (n.papers) {
      n.children = kids;
      kids = kids.concat(paperChildren(n));
    }
    return kids;
  }

  function paperChildren(n) {          // the papers shown so far, then "Show more"
    var had = (n.children || []).filter(function (c) { return c.kind === "paper"; });
    var kids = [];
    n.shown = Math.min(n.papers.length, Math.max(n.shown, PAPERS_STEP));
    for (var i = 0; i < n.shown; i++) {
      var r = n.papers[i];
      kids.push(had[i] || node("paper", r[0], 0, n, { href: r[1], journal: r[2], year: r[3] }));
    }
    if (n.shown < n.papers.length)
      kids.push(node("more", "Show " + Math.min(PAPERS_STEP, n.papers.length - n.shown) + " more", 0, n,
                     { left: n.papers.length - n.shown }));
    return kids;
  }

  // ---------------------------------------------------------------- drawing
  var svg = el("svg", { "class": "map-svg", role: "group", "aria-label": "Map of the database" });
  var view = el("g", {}, svg);
  var linkLayer = el("g", { "class": "map-links" }, view);
  var nodeLayer = el("g", { "class": "map-nodes" }, view);
  var shapes = {};                     // id -> {g, link}
  var cam = { k: 1, x: 40, y: 0 };

  function visible() {
    var out = [];
    (function walk(n, depth) {
      n.depth = depth; out.push(n);
      if (n.open && n.children) n.children.forEach(function (c) { walk(c, depth + 1); });
    })(root, 0);
    return out;
  }

  function pillWidth(n) {
    if (n.w) return n.w;
    var w = textWidth(n.name, PILL_FONT) + 28;
    if (n.count) w += textWidth(fmt(n.count), COUNT_FONT) + 14;
    if (n.kind === "search") w += 16;
    n.w = Math.ceil(w);
    return n.w;
  }

  function layout(list) {
    var colW = [];
    list.forEach(function (n) {
      if (n.kind === "paper") return;
      colW[n.depth] = Math.max(colW[n.depth] || 0, pillWidth(n));
    });
    var colX = [0];
    for (var d = 1; d < colW.length + 1; d++) colX[d] = colX[d - 1] + (colW[d - 1] || 0) + GAP;
    var y = 0;
    (function place(n) {
      n.tx = colX[n.depth] || 0;
      var kids = n.open && n.children ? n.children : [];
      if (!kids.length) {
        var h = n.kind === "paper" || n.kind === "more" ? PAPER_ROW : ROW;
        n.ty = y + h / 2; y += h;
        return;
      }
      kids.forEach(place);
      n.ty = (kids[0].ty + kids[kids.length - 1].ty) / 2;
    })(root);
  }

  function drawNode(n) {
    var g = el("g", { "class": "mn mn-" + n.kind, "data-id": n.id });
    if (n.kind === "paper") {
      var a = el("a", { href: n.href, target: "_blank", rel: "noopener" }, g);
      el("circle", { r: 3.5, cx: 4, cy: 0, fill: n.color }, a);
      var t = el("text", { x: 14, y: 4.5, "class": "mn-title" }, a);
      t.textContent = cut(n.name, box.clientWidth < 600 ? 58 : TITLE_MAX);
      var meta = el("tspan", { "class": "mn-meta", dx: 8 }, t);
      meta.textContent = [n.journal, n.year].filter(Boolean).join(" · ");
      var tip = el("title", {}, a); tip.textContent = n.name;
      return g;
    }
    var w = pillWidth(n);
    g.setAttribute("tabindex", "0");
    g.setAttribute("role", n.kind === "search" ? "link" : "button");
    if (n.kind !== "search" && n.kind !== "more") g.setAttribute("aria-expanded", n.open ? "true" : "false");
    el("rect", { x: 0, y: -14, width: w, height: 28, rx: 14, "class": "mn-pill" }, g);
    el("circle", { cx: 13, cy: 0, r: 4.5, fill: n.color, "class": "mn-dot" }, g);
    var label = el("text", { x: 24, y: 4.5, "class": "mn-label" }, g);
    label.textContent = n.name;
    if (n.count) {
      var c = el("tspan", { "class": "mn-count", dx: 7 }, label);
      c.textContent = fmt(n.count);
    }
    if (n.kind === "search") {
      var arrow = el("tspan", { "class": "mn-count", dx: 6 }, label);
      arrow.textContent = "↗";
    }
    var tip = el("title", {}, g);
    tip.textContent = n.kind === "search" ? "Open these papers in the search"
      : n.kind === "more" ? n.left + " more papers"
      : n.kind === "folder" ? "Authors with at least two papers here (up to 30)"
      : (n.open ? "Close " : "Open ") + n.name;
    return g;
  }

  function linkPath(p, c) {
    var x1 = p.x + pillWidth(p), y1 = p.y, x2 = c.x, y2 = c.y, mx = (x1 + x2) / 2;
    return "M" + x1 + "," + y1 + "C" + mx + "," + y1 + " " + mx + "," + y2 + " " + x2 + "," + y2;
  }

  var anim = null;
  function render(focus) {
    var list = visible();
    layout(list);
    var live = {};
    list.forEach(function (n) {
      live[n.id] = 1;
      var s = shapes[n.id];
      if (!s) {
        s = shapes[n.id] = { g: drawNode(n) };
        nodeLayer.appendChild(s.g);
        if (n.parent) s.link = el("path", { "class": "mn-link", stroke: n.color }, linkLayer);
        var from = n.parent && n.parent.px != null ? n.parent : null;
        n.x = from ? from.px : n.tx; n.y = from ? from.py : n.ty;
        s.g.style.opacity = "0";
      }
      n.sx = n.x; n.sy = n.y;
    });
    Object.keys(shapes).forEach(function (id) {
      if (!live[id]) {
        var s = shapes[id];
        s.g.remove(); if (s.link) s.link.remove();
        delete shapes[id];
      }
    });
    var camFrom = { k: cam.k, x: cam.x, y: cam.y }, camTo = focus ? framing(focus) : camFrom;
    var t0 = performance.now(), dur = 380;
    if (anim) cancelAnimationFrame(anim);
    (function step(now) {
      var t = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - t, 3);
      list.forEach(function (n) {
        n.x = n.sx + (n.tx - n.sx) * e; n.y = n.sy + (n.ty - n.sy) * e;
        var s = shapes[n.id];
        s.g.setAttribute("transform", "translate(" + n.x + "," + n.y + ")");
        if (s.g.style.opacity !== "1") s.g.style.opacity = String(Math.min(1, e * 1.4));
        if (s.link) s.link.setAttribute("d", linkPath(n.parent, n));
      });
      cam.k = camFrom.k + (camTo.k - camFrom.k) * e;
      cam.x = camFrom.x + (camTo.x - camFrom.x) * e;
      cam.y = camFrom.y + (camTo.y - camFrom.y) * e;
      applyCam();
      if (t < 1) anim = requestAnimationFrame(step);
      else { anim = null; list.forEach(function (n) { n.px = n.x; n.py = n.y; }); }
    })(t0);
    path(focus);
  }

  // ---------------------------------------------------------------- camera
  function size() { return { w: box.clientWidth || 800, h: box.clientHeight || 600 }; }
  function applyCam() { view.setAttribute("transform", "translate(" + cam.x + "," + cam.y + ") scale(" + cam.k + ")"); }
  function clampK(k) { return Math.max(0.2, Math.min(2.5, k)); }

  /* The view that shows n and its open children: n at the left (on a wide screen, its parent),
   * the children fitted to the height at a readable zoom; when they do not fit, the first ones. */
  function framing(n) {
    var s = size(), narrow = s.w < 600, kids = n.open && n.children ? n.children : [];
    var papers = kids.length && kids[0].kind === "paper";
    var left = papers || narrow || !n.parent ? n.tx : n.parent.tx;
    var top = n.ty, bottom = n.ty, right = n.tx + pillWidth(n);
    kids.forEach(function (c) {
      top = Math.min(top, c.ty); bottom = Math.max(bottom, c.ty);
      right = Math.max(right, c.tx + (c.kind === "paper" ? 420 : pillWidth(c)));
    });
    var k = Math.min(1, (s.h - 60) / Math.max(1, bottom - top + 40), (s.w - 32) / Math.max(1, right - left + 24));
    k = clampK(Math.max(k, narrow ? 0.75 : 0.5));
    // A phone: when the branch and its children do not fit across, start at the children
    // (the path above the map names the branch); paper titles always start at the left.
    if (narrow && kids.length && (papers || (right - left + 24) * k > s.w - 32)) left = kids[0].tx - 10 / k;
    var mid = (bottom - top + 40) * k <= s.h - 30 ? (top + bottom) / 2 : top - 30 + (s.h / 2) / k;
    return { k: k, x: 16 - left * k, y: s.h / 2 - mid * k };
  }

  function fitAll() {
    var list = visible(), s = size();
    var minX = 0, maxX = 0, minY = Infinity, maxY = -Infinity;
    list.forEach(function (n) {
      minX = Math.min(minX, n.tx); maxX = Math.max(maxX, n.tx + (n.kind === "paper" ? 420 : pillWidth(n)));
      minY = Math.min(minY, n.ty - 16); maxY = Math.max(maxY, n.ty + 16);
    });
    var k = clampK(Math.min(1, (s.w - 40) / (maxX - minX), (s.h - 40) / (maxY - minY)));
    animateCam({ k: k, x: (s.w - (maxX - minX) * k) / 2 - minX * k, y: (s.h - (maxY - minY) * k) / 2 - minY * k });
  }

  function animateCam(to) {
    var from = { k: cam.k, x: cam.x, y: cam.y }, t0 = performance.now();
    (function step(now) {
      var t = Math.min(1, (now - t0) / 300), e = 1 - Math.pow(1 - t, 3);
      cam.k = from.k + (to.k - from.k) * e; cam.x = from.x + (to.x - from.x) * e; cam.y = from.y + (to.y - from.y) * e;
      applyCam();
      if (t < 1) requestAnimationFrame(step);
    })(t0);
  }

  function zoomAt(f, cx, cy) {
    var k = clampK(cam.k * f);
    cam.x = cx - (cx - cam.x) * (k / cam.k); cam.y = cy - (cy - cam.y) * (k / cam.k); cam.k = k;
    applyCam();
  }

  // ---------------------------------------------------------------- actions
  function closeTree(n) { n.open = false; (n.children || []).forEach(closeTree); }

  function toggle(n) {
    if (n.kind === "search") { location.href = n.href; return; }
    if (n.kind === "more") {
      var p = n.parent;
      p.shown += PAPERS_STEP;
      p.children = p.children.filter(function (c) { return c.kind !== "paper" && c.kind !== "more"; })
        .concat(paperChildren(p));
      render(null);
      return;
    }
    if (n.open) { closeTree(n); render(n.parent || n); return; }
    if (n.parent) n.parent.children.forEach(function (s) { if (s !== n) closeTree(s); });
    if (n.file && !n.children) {
      if (n.loading) return;
      n.loading = true;
      getJSON(n.file, n.v).then(function (d) {
        n.loading = false;
        n.children = (d.k || []).map(function (j) { return build(j, n, d); });
        n.open = true; render(n);
      }, function () {
        n.loading = false;
        message("This part of the map could not be loaded. Please reload the page.");
      });
      return;
    }
    if (!n.children) n.children = childrenOf(n);
    n.open = true;
    render(n);
  }

  function path(focus) {
    var bar = document.getElementById("map-path");
    if (!bar) return;
    var chain = [], n = focus;
    while (n) { chain.unshift(n); n = n.parent; }
    if (!focus) return;
    bar.textContent = "";
    chain.forEach(function (c, i) {
      if (i) bar.appendChild(document.createTextNode(" › "));
      var b = document.createElement("button");
      b.type = "button"; b.className = "map-crumb"; b.textContent = c.name;
      b.addEventListener("click", function () {
        (c.children || []).forEach(closeTree);
        if (!c.open && c.children) c.open = true;
        render(c);
      });
      bar.appendChild(b);
    });
  }

  function message(text) {
    var p = box.querySelector(".map-msg") || document.createElement("p");
    p.className = "map-msg"; p.textContent = text;
    box.appendChild(p);
  }

  function getJSON(file, v) {
    return fetch(ROOT + "assets/data/" + file + (v ? "?v=" + v : "")).then(function (r) {
      if (!r.ok) throw new Error(file + " " + r.status);
      return r.json();
    });
  }

  // ---------------------------------------------------------------- input
  var drag = null, pointers = {}, pinch = null, moved = false;
  svg.addEventListener("pointerdown", function (e) {
    pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
    var ids = Object.keys(pointers);
    if (ids.length === 2) {
      var a = pointers[ids[0]], b = pointers[ids[1]];
      pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), k: cam.k };
      drag = null;
    } else {
      drag = { x: e.clientX, y: e.clientY, cx: cam.x, cy: cam.y };
      moved = false;
    }
  });
  svg.addEventListener("pointermove", function (e) {
    if (!pointers[e.pointerId]) return;
    pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
    var ids = Object.keys(pointers);
    if (pinch && ids.length === 2) {
      var a = pointers[ids[0]], b = pointers[ids[1]], r = svg.getBoundingClientRect();
      var d = Math.hypot(a.x - b.x, a.y - b.y);
      zoomAt((pinch.k * d / pinch.d) / cam.k, (a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top);
      moved = true;
      return;
    }
    if (!drag) return;
    var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!moved && Math.abs(dx) + Math.abs(dy) < 6) return;
    if (!moved) { moved = true; try { svg.setPointerCapture(e.pointerId); } catch (err) { /* ignore */ } }
    cam.x = drag.cx + dx; cam.y = drag.cy + dy;
    applyCam();
  });
  function up(e) {
    delete pointers[e.pointerId];
    if (Object.keys(pointers).length < 2) pinch = null;
    if (!Object.keys(pointers).length) drag = null;
  }
  svg.addEventListener("pointerup", up);
  svg.addEventListener("pointercancel", up);
  svg.addEventListener("wheel", function (e) {
    e.preventDefault();
    var r = svg.getBoundingClientRect();
    zoomAt(Math.exp(-e.deltaY * (e.deltaMode === 1 ? 0.05 : 0.0018)), e.clientX - r.left, e.clientY - r.top);
  }, { passive: false });

  function nodeOf(target) {
    var g = target.closest ? target.closest(".mn") : null;
    return g ? byId[g.getAttribute("data-id")] || null : null;
  }
  svg.addEventListener("click", function (e) {
    if (moved) { e.preventDefault(); moved = false; return; }
    var n = nodeOf(e.target);
    if (!n || n.kind === "paper") return;    // a paper is a real link
    toggle(n);
  });
  svg.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    var n = nodeOf(e.target);
    if (!n || n.kind === "paper") return;
    e.preventDefault();
    toggle(n);
  });

  var bar = document.getElementById("map-bar");
  if (bar) bar.addEventListener("click", function (e) {
    var b = e.target.closest ? e.target.closest("[data-map]") : null;
    if (!b) return;
    var s = size(), what = b.getAttribute("data-map");
    if (what === "in") zoomAt(1.25, s.w / 2, s.h / 2);
    else if (what === "out") zoomAt(0.8, s.w / 2, s.h / 2);
    else if (what === "fit") fitAll();
    else if (what === "close") { (root.children || []).forEach(closeTree); render(root); }
  });

  // ---------------------------------------------------------------- start
  var fontsReady = document.fonts && document.fonts.ready ? document.fonts.ready.catch(function () {}) : Promise.resolve();
  Promise.all([getJSON("map.json"), fontsReady]).then(function (both) {
    var m = both[0];
    root = node("root", "All papers", m.total, null);
    root.children = (m.areas || []).map(function (a) {
      var n = node("area", a.n, a.c, root, { file: a.f || "", v: a.v || "" });
      n.color = COLORS[a.n] || "#1e3a6e";
      return n;
    });
    root.open = true;
    box.textContent = "";
    box.appendChild(svg);
    render(root);
  }).catch(function () {
    box.textContent = "";
    message("The map could not be loaded. Please reload the page.");
  });
})();
