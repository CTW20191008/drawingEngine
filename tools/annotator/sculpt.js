/** Pig part-sculpt mode: drag face_front handles, live server render. */
(function () {
  const MAIN = 750;
  const FIT = 0.48;
  const INSET = 0.12;
  const OPT_Y = 0.02;

  const canvas = document.getElementById("canvas");
  const ctx = canvas.getContext("2d");
  const wrap = document.getElementById("canvas-wrap");
  const result = document.getElementById("result");
  const guide = document.getElementById("guide");
  const status = document.getElementById("status");
  const paneTitle = document.querySelector(".pane h2");

  let active = false;
  let spec = null;
  let previewImg = null;
  let drag = null; // { id, ox, oy }
  let renderTimer = null;
  let rendering = false;
  let pending = false;

  const HANDLES = [
    { id: "head_bottom", label: "头底(扁度)", color: "#7ec8e3" },
    { id: "muzzle_c", label: "鼻心", color: "#e8a87c" },
    { id: "muzzle_r", label: "鼻右", color: "#e8a87c" },
    { id: "eye_l", label: "左眼", color: "#f0e68c" },
    { id: "eye_r", label: "右眼", color: "#f0e68c" },
    { id: "eye_size", label: "眼大小", color: "#dda0dd" },
    { id: "ear_l_base", label: "左耳根", color: "#f08080" },
    { id: "ear_l_tip", label: "左耳尖", color: "#cd5c5c" },
    { id: "ear_r_base", label: "右耳根", color: "#f08080" },
    { id: "ear_r_tip", label: "右耳尖", color: "#cd5c5c" },
  ];

  function faceMap(nx, ny) {
    const box = { x: MAIN * 0.1, y: MAIN * 0.1, w: MAIN * 0.8, h: MAIN * 0.8 };
    const minx = box.x + box.w * INSET;
    const miny = box.y + box.h * INSET;
    const maxx = box.x + box.w * (1 - INSET);
    const maxy = box.y + box.h * (1 - INSET);
    const cx = (minx + maxx) / 2;
    const cy = (miny + maxy) / 2 - box.h * OPT_Y;
    const half = Math.min(cx - minx, maxx - cx, cy - miny, maxy - cy);
    return [cx + nx * FIT * half, cy + ny * FIT * half];
  }

  function faceUnmap(px, py) {
    const box = { x: MAIN * 0.1, y: MAIN * 0.1, w: MAIN * 0.8, h: MAIN * 0.8 };
    const minx = box.x + box.w * INSET;
    const miny = box.y + box.h * INSET;
    const maxx = box.x + box.w * (1 - INSET);
    const maxy = box.y + box.h * (1 - INSET);
    const cx = (minx + maxx) / 2;
    const cy = (miny + maxy) / 2 - box.h * OPT_Y;
    const half = Math.min(cx - minx, maxx - cx, cy - miny, maxy - cy);
    const s = FIT * half;
    return [(px - cx) / s, (py - cy) / s];
  }

  function handleNorm(id) {
    const h = spec.head;
    const m = spec.muzzle;
    const el = spec.eyes[0];
    const er = spec.eyes[1];
    const eL = spec.ears[0];
    const eR = spec.ears[1];
    switch (id) {
      case "head_bottom":
        return [0, h.ry];
      case "muzzle_c":
        return [m.cx, m.cy];
      case "muzzle_r":
        return [m.cx + m.rx, m.cy];
      case "eye_l":
        return [el.cx, el.cy];
      case "eye_r":
        return [er.cx, er.cy];
      case "eye_size":
        return [el.cx + el.rx, el.cy - el.ry];
      case "ear_l_base":
        return eL.base;
      case "ear_l_tip":
        return eL.tip;
      case "ear_r_base":
        return eR.base;
      case "ear_r_tip":
        return eR.tip;
      default:
        return [0, 0];
    }
  }

  function applyHandle(id, nx, ny) {
    const h = spec.head;
    const m = spec.muzzle;
    const el = spec.eyes[0];
    const er = spec.eyes[1];
    switch (id) {
      case "head_bottom":
        h.ry = Math.max(0.5, Math.min(1.1, Math.abs(ny)));
        break;
      case "muzzle_c":
        m.cx = Math.max(-0.25, Math.min(0.25, nx));
        m.cy = Math.max(0.05, Math.min(h.ry * 0.7, ny));
        break;
      case "muzzle_r":
        m.rx = Math.max(0.28, Math.min(0.85, Math.abs(nx - m.cx)));
        m.ry = Math.max(0.2, Math.min(m.rx * 0.85, m.ry));
        break;
      case "eye_l":
        el.cx = Math.max(-0.7, Math.min(-0.1, nx));
        el.cy = Math.max(-h.ry * 0.55, Math.min(h.ry * 0.2, ny));
        break;
      case "eye_r":
        er.cx = Math.max(0.1, Math.min(0.7, nx));
        er.cy = Math.max(-h.ry * 0.55, Math.min(h.ry * 0.2, ny));
        break;
      case "eye_size": {
        const rx = Math.max(0.06, Math.min(0.22, Math.abs(nx - el.cx)));
        const ry = Math.max(rx, Math.min(0.3, Math.abs(el.cy - ny)));
        el.rx = er.rx = rx;
        el.ry = er.ry = ry;
        el.r = er.r = rx;
        break;
      }
      case "ear_l_base":
        spec.ears[0].base = [Math.max(-1.4, Math.min(-0.15, nx)), Math.max(-1.2, Math.min(0.2, ny))];
        break;
      case "ear_l_tip":
        spec.ears[0].tip = [Math.max(-1.7, Math.min(-0.4, nx)), Math.max(-0.4, Math.min(1.2, ny))];
        break;
      case "ear_r_base":
        spec.ears[1].base = [Math.max(0.15, Math.min(1.4, nx)), Math.max(-1.2, Math.min(0.2, ny))];
        break;
      case "ear_r_tip":
        spec.ears[1].tip = [Math.max(0.4, Math.min(1.7, nx)), Math.max(-0.4, Math.min(1.2, ny))];
        break;
    }
  }

  function layout() {
    const w = Math.max(200, Math.floor(wrap.clientWidth));
    const h = Math.max(200, Math.floor(Math.min(window.innerHeight * 0.65, w)));
    canvas.width = w;
    canvas.height = h;
    canvas.style.width = w + "px";
    canvas.style.height = h + "px";
    redraw();
  }

  function imgFit() {
    if (!previewImg) return null;
    const iw = previewImg.naturalWidth || MAIN;
    const ih = previewImg.naturalHeight || MAIN;
    const s = Math.min(canvas.width / iw, canvas.height / ih);
    const dw = iw * s;
    const dh = ih * s;
    const ox = (canvas.width - dw) / 2;
    const oy = (canvas.height - dh) / 2;
    return { s, ox, oy, iw, ih };
  }

  function normToCanvas(nx, ny) {
    const [px, py] = faceMap(nx, ny);
    const fit = imgFit();
    if (!fit) return [canvas.width / 2, canvas.height / 2];
    return [fit.ox + (px / fit.iw) * (fit.iw * fit.s), fit.oy + (py / fit.ih) * (fit.ih * fit.s)];
  }

  function canvasToNorm(sx, sy) {
    const fit = imgFit();
    if (!fit) return [0, 0];
    const px = ((sx - fit.ox) / fit.s);
    const py = ((sy - fit.oy) / fit.s);
    return faceUnmap(px, py);
  }

  function redraw() {
    if (!active) return;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#111";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    const fit = imgFit();
    if (previewImg && fit) {
      ctx.drawImage(previewImg, fit.ox, fit.oy, fit.iw * fit.s, fit.ih * fit.s);
    }
    // Ear guide lines
    for (const side of [0, 1]) {
      const ear = spec.ears[side];
      const [x0, y0] = normToCanvas(ear.base[0], ear.base[1]);
      const [x1, y1] = normToCanvas(ear.tip[0], ear.tip[1]);
      ctx.strokeStyle = "rgba(240,128,128,0.85)";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.lineTo(x1, y1);
      ctx.stroke();
    }
    for (const h of HANDLES) {
      const [nx, ny] = handleNorm(h.id);
      const [sx, sy] = normToCanvas(nx, ny);
      ctx.beginPath();
      ctx.fillStyle = h.color;
      ctx.arc(sx, sy, 7, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#111";
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.fillStyle = "#fff";
      ctx.font = "11px sans-serif";
      ctx.fillText(h.label, sx + 10, sy - 8);
    }
  }

  async function renderSpec({ save = false, apply = false } = {}) {
    if (rendering) {
      pending = true;
      return;
    }
    rendering = true;
    try {
      const url = apply ? "/api/sculpt/apply" : "/api/sculpt/render";
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          spec,
          save: save || apply,
          overwrite_name: "pig_sculpt.json",
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || res.statusText);
      spec = data.spec;
      const img = new Image();
      await new Promise((resolve, reject) => {
        img.onload = resolve;
        img.onerror = reject;
        img.src = "data:image/png;base64," + data.png_b64;
      });
      previewImg = img;
      result.src = img.src;
      redraw();
      if (apply && data.applied) {
        status.textContent = `已写入猪 → ${data.applied.main_rel}`;
      } else if (save && data.spec_path) {
        status.textContent = `已保存 ${data.spec_path}`;
      } else {
        status.textContent = "拖拽色点捏形 · 耳根/耳尖 / 眼 / 鼻 / 头底";
      }
    } catch (err) {
      status.textContent = "渲染失败：" + err.message;
    } finally {
      rendering = false;
      if (pending) {
        pending = false;
        scheduleRender(false);
      }
    }
  }

  function scheduleRender(save) {
    clearTimeout(renderTimer);
    renderTimer = setTimeout(() => renderSpec({ save: !!save }), 80);
  }

  function hitHandle(sx, sy) {
    let best = null;
    let bestD = 14;
    for (const h of HANDLES) {
      const [nx, ny] = handleNorm(h.id);
      const [hx, hy] = normToCanvas(nx, ny);
      const d = Math.hypot(sx - hx, sy - hy);
      if (d < bestD) {
        bestD = d;
        best = h.id;
      }
    }
    return best;
  }

  function canvasPos(ev) {
    const r = canvas.getBoundingClientRect();
    return [
      ((ev.clientX - r.left) / r.width) * canvas.width,
      ((ev.clientY - r.top) / r.height) * canvas.height,
    ];
  }

  function onDown(ev) {
    if (!active) return;
    const [sx, sy] = canvasPos(ev);
    const id = hitHandle(sx, sy);
    if (!id) return;
    ev.preventDefault();
    drag = { id };
    canvas.setPointerCapture?.(ev.pointerId);
  }

  function onMove(ev) {
    if (!active || !drag) return;
    const [sx, sy] = canvasPos(ev);
    const [nx, ny] = canvasToNorm(sx, sy);
    applyHandle(drag.id, nx, ny);
    redraw();
    scheduleRender(false);
  }

  function onUp() {
    if (!active || !drag) return;
    drag = null;
    scheduleRender(true);
  }

  async function enter() {
    active = true;
    canvas.style.cursor = "grab";
    if (paneTitle) paneTitle.textContent = "部件捏造 · 拖色点";
    guide.textContent = "猪 · 拖耳根/耳尖、眼、鼻、头底 — 所见即所得";
    document.getElementById("file").closest("label").style.display = "none";
    document.getElementById("import-json").closest("label").style.display = "none";
    document.getElementById("undo").style.display = "none";
    document.getElementById("reset").textContent = "恢复默认";
    document.getElementById("done").textContent = "保存 JSON";
    document.getElementById("done").disabled = false;
    document.getElementById("apply-le").disabled = false;
    document.getElementById("export-json").disabled = false;
    document.getElementById("load-spec").disabled = true;
    document.getElementById("spec-select").disabled = true;

    const res = await fetch("/api/sculpt/default?species=pig");
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    spec = data.spec;
    layout();
    await renderSpec({ save: true });
  }

  function exit() {
    active = false;
    drag = null;
    previewImg = null;
    canvas.style.cursor = "crosshair";
    document.getElementById("file").closest("label").style.display = "";
    document.getElementById("import-json").closest("label").style.display = "";
    document.getElementById("undo").style.display = "";
    document.getElementById("reset").textContent = "清空点";
    document.getElementById("done").textContent = "完成并出图";
    document.getElementById("spec-select").disabled = false;
    if (paneTitle) paneTitle.textContent = "参考 · 点击标定";
  }

  async function resetDefault() {
    if (!active) return;
    const res = await fetch("/api/sculpt/default?species=pig");
    const data = await res.json();
    spec = data.spec;
    await renderSpec({ save: true });
  }

  async function saveJson() {
    if (!active) return;
    await renderSpec({ save: true });
  }

  async function applyLe() {
    if (!active) return;
    await renderSpec({ apply: true });
  }

  function exportJson() {
    if (!active || !spec) return;
    const blob = new Blob([JSON.stringify(spec, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "pig_sculpt.json";
    a.click();
    URL.revokeObjectURL(a.href);
    status.textContent = "已导出 pig_sculpt.json";
  }

  canvas.addEventListener("pointerdown", onDown);
  canvas.addEventListener("pointermove", onMove);
  canvas.addEventListener("pointerup", onUp);
  canvas.addEventListener("pointercancel", onUp);
  window.addEventListener("resize", () => {
    if (active) layout();
  });

  window.PigSculpt = {
    isActive: () => active,
    enter,
    exit,
    resetDefault,
    saveJson,
    applyLe,
    exportJson,
  };
})();
