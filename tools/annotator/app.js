let ORDER = [];
let REQUIRED = [];
let LABELS = {};

const canvas = document.getElementById("canvas");
const wrap = document.getElementById("canvas-wrap");
const ctx = canvas.getContext("2d");
const guide = document.getElementById("guide");
const status = document.getElementById("status");
const result = document.getElementById("result");
const fileInput = document.getElementById("file");
const importJsonInput = document.getElementById("import-json");
const specSelect = document.getElementById("spec-select");
const speciesSelect = document.getElementById("species");
const loadSpecBtn = document.getElementById("load-spec");
const exportJsonBtn = document.getElementById("export-json");
const undoBtn = document.getElementById("undo");
const resetBtn = document.getElementById("reset");
const doneBtn = document.getElementById("done");
const applyLeBtn = document.getElementById("apply-le");

let img = null;
let landmarks = [];
let naturalW = 0;
let naturalH = 0;
let hover = null;
let sourceFileName = "reference.png";
let importedImageSize = null;
let activeSpecName = null;
let currentSpecies = "cow";

function requiredDone() {
  const names = new Set(landmarks.map((p) => p.name));
  return REQUIRED.every((n) => names.has(n));
}

function nextName() {
  const names = new Set(landmarks.map((p) => p.name));
  return ORDER.find((n) => !names.has(n)) || null;
}

function canRender() {
  return requiredDone() && (img || importedImageSize);
}

function updateChrome() {
  if (window.PigSculpt && window.PigSculpt.isActive()) {
    resetBtn.disabled = false;
    exportJsonBtn.disabled = false;
    doneBtn.disabled = false;
    applyLeBtn.disabled = false;
    undoBtn.disabled = true;
    loadSpecBtn.disabled = true;
    return;
  }
  const next = nextName();
  const sp = speciesSelect.options[speciesSelect.selectedIndex];
  const spLabel = sp ? sp.textContent : currentSpecies;
  if (!img && landmarks.length === 0) {
    guide.textContent = `当前：${spLabel} — 载入参考图，或导入 JSON`;
  } else if (!img && landmarks.length > 0) {
    guide.textContent = `当前：${spLabel} — 已导入标定，可直接出图`;
  } else if (next) {
    guide.textContent = `当前：${spLabel} — 请点击：` + (LABELS[next] || next);
  } else {
    guide.textContent = `当前：${spLabel} — 点齐了，可出图 / 保存到 learnEnglish`;
  }
  undoBtn.disabled = landmarks.length === 0;
  resetBtn.disabled = landmarks.length === 0;
  exportJsonBtn.disabled = landmarks.length === 0;
  doneBtn.disabled = !canRender();
  applyLeBtn.disabled = !canRender();
  loadSpecBtn.disabled = !specSelect.value;
}

async function loadSpeciesProfile(id, { clearPoints = true } = {}) {
  const res = await fetch("/api/species/" + encodeURIComponent(id));
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || res.statusText);
  currentSpecies = id;
  speciesSelect.value = id;
  ORDER = data.order || [];
  REQUIRED = data.required || [];
  LABELS = data.labels || {};
  if (clearPoints) {
    landmarks = [];
    hover = null;
    activeSpecName = null;
    result.removeAttribute("src");
  }
  updateChrome();
  redraw();
  status.textContent = `物种：${data.label}（${ORDER.length} 个引导点）`;
}

/** Bitmap size == CSS size (1:1). Clicks use canvas.width/rect.width scale. */
function layoutCanvas() {
  const w = Math.max(200, Math.floor(wrap.clientWidth));
  const h = Math.max(200, Math.floor(Math.min(window.innerHeight * 0.65, w)));
  canvas.width = w;
  canvas.height = h;
  canvas.style.width = w + "px";
  canvas.style.height = h + "px";
  redraw();
}

function fit() {
  if (!img) return { scale: 1, ox: 0, oy: 0, dw: 0, dh: 0 };
  const scale = Math.min(canvas.width / naturalW, canvas.height / naturalH);
  const dw = naturalW * scale;
  const dh = naturalH * scale;
  return {
    scale,
    ox: (canvas.width - dw) / 2,
    oy: (canvas.height - dh) / 2,
    dw,
    dh,
  };
}

function eventToCanvas(ev) {
  const rect = canvas.getBoundingClientRect();
  const x = ((ev.clientX - rect.left) / rect.width) * canvas.width;
  const y = ((ev.clientY - rect.top) / rect.height) * canvas.height;
  return { x, y };
}

function canvasToImage(cx, cy) {
  const { scale, ox, oy } = fit();
  return { x: (cx - ox) / scale, y: (cy - oy) / scale };
}

function eventToImage(ev) {
  const c = eventToCanvas(ev);
  return canvasToImage(c.x, c.y);
}

function drawMark(sx, sy, label, color) {
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(sx, sy, 6, 0, Math.PI * 2);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(sx - 12, sy);
  ctx.lineTo(sx + 12, sy);
  ctx.moveTo(sx, sy - 12);
  ctx.lineTo(sx, sy + 12);
  ctx.stroke();
  if (label) {
    ctx.font = "12px sans-serif";
    ctx.fillText(label, sx + 14, sy - 8);
  }
}

function redraw() {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#111";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  if (!img) {
    if (landmarks.length) {
      ctx.fillStyle = "#9a958c";
      ctx.font = "14px sans-serif";
      ctx.fillText("已导入 " + landmarks.length + " 个点 — 载入参考图可对照显示", 16, 28);
    }
    return;
  }

  const { scale, ox, oy, dw, dh } = fit();
  ctx.drawImage(img, ox, oy, dw, dh);

  ctx.strokeStyle = "#444";
  ctx.lineWidth = 1;
  ctx.strokeRect(ox + 0.5, oy + 0.5, dw - 1, dh - 1);

  landmarks.forEach((p, i) => {
    const sx = ox + p.x * scale;
    const sy = oy + p.y * scale;
    drawMark(sx, sy, `${i + 1}.${LABELS[p.name] || p.name}`, "#e8a87c");
  });

  if (hover) {
    const sx = ox + hover.x * scale;
    const sy = oy + hover.y * scale;
    drawMark(sx, sy, "", "#7ec8e3");
  }
}

function landmarksFromPxMap(pxMap) {
  const out = [];
  for (const name of ORDER) {
    const v = pxMap[name];
    if (!v || v.length < 2) continue;
    out.push({ name, x: Number(v[0]), y: Number(v[1]) });
  }
  return out;
}

function applyImportedLandmarks(pxMap, meta = {}) {
  const pts = landmarksFromPxMap(pxMap);
  const need = REQUIRED.length || ORDER.length;
  const have = new Set(pts.map((p) => p.name));
  const missing = REQUIRED.filter((n) => !have.has(n));
  if (!pts.length || missing.length) {
    const hint = missing.length
      ? `缺：${missing.slice(0, 6).join(", ")}${missing.length > 6 ? "…" : ""}`
      : "landmarks_px 为空";
    throw new Error(
      `JSON 点不全（当前物种 ${currentSpecies} 需要 ${need} 个点，读到 ${pts.length}）。${hint}`
    );
  }
  landmarks = pts;
  if (meta.image_size && meta.image_size.length === 2) {
    importedImageSize = [Number(meta.image_size[0]), Number(meta.image_size[1])];
    if (!img) {
      naturalW = importedImageSize[0];
      naturalH = importedImageSize[1];
    }
  }
  if (meta.source) sourceFileName = meta.source;
  if (meta.spec_name) activeSpecName = meta.spec_name;
  hover = null;
  updateChrome();
  redraw();
}

function exportLandmarksJson() {
  const payload = {
    schema: "face_landmarks/v1",
    source: sourceFileName,
    species: currentSpecies,
    image_size: img ? [naturalW, naturalH] : importedImageSize,
    landmarks_px: Object.fromEntries(landmarks.map((p) => [p.name, [p.x, p.y]])),
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  const stem = (sourceFileName || "landmarks").replace(/\.[^.]+$/, "");
  a.href = URL.createObjectURL(blob);
  a.download = `${stem}_landmarks.json`;
  a.click();
  URL.revokeObjectURL(a.href);
}

async function refreshSpecList() {
  try {
    const res = await fetch("/api/specs");
    const data = await res.json();
    const cur = specSelect.value;
    specSelect.innerHTML = '<option value="">— 已存标定 —</option>';
    for (const s of data.specs || []) {
      if (!s.has_landmarks) continue;
      const opt = document.createElement("option");
      opt.value = s.name;
      opt.textContent = `${s.name} · ${s.source || "?"}`;
      specSelect.appendChild(opt);
    }
    if (cur) specSelect.value = cur;
    updateChrome();
  } catch (err) {
    status.textContent = "无法列出已存标定：" + err.message;
  }
}

async function loadSpecByName(name) {
  const res = await fetch("/api/specs/" + encodeURIComponent(name));
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || res.statusText);
  // Always align species first — pig has 9 points, cow 13; wrong ORDER rejects valid JSON.
  const sp = data.species || "cow";
  await loadSpeciesProfile(sp, { clearPoints: false });
  const px = data.landmarks_px || (data.spec && data.spec.landmarks_px) || {};
  if (!px || !Object.keys(px).length) {
    throw new Error(`${name} 没有 landmarks_px，请重新点标定并出图一次`);
  }
  applyImportedLandmarks(px, {
    image_size: data.image_size,
    source: data.source || name,
    spec_name: name,
  });
  status.textContent = `已载入 ${data.path}（${sp} · ${landmarks.length}/${REQUIRED.length} 点）`;
}

fileInput.addEventListener("change", () => {
  const f = fileInput.files && fileInput.files[0];
  if (!f) return;
  const url = URL.createObjectURL(f);
  const image = new Image();
  image.onload = () => {
    img = image;
    naturalW = image.naturalWidth;
    naturalH = image.naturalHeight;
    importedImageSize = [naturalW, naturalH];
    // Keep existing landmarks if importing image after JSON (for overlay).
    if (!landmarks.length) {
      hover = null;
      result.removeAttribute("src");
    }
    sourceFileName = f.name;
    if (!landmarks.length) activeSpecName = null;
    status.textContent = `${f.name} (${naturalW}×${naturalH})` + (landmarks.length ? ` · 保留 ${landmarks.length} 个已导入点` : "");
    updateChrome();
    layoutCanvas();
  };
  image.src = url;
});

importJsonInput.addEventListener("change", async () => {
  const f = importJsonInput.files && importJsonInput.files[0];
  if (!f) return;
  try {
    const text = await f.text();
    const data = JSON.parse(text);
    const px = data.landmarks_px || data.landmarks || (data.spec && data.spec.landmarks_px);
    if (!px || !Object.keys(px).length) throw new Error("文件里没有 landmarks_px");
    const sp = data.species || currentSpecies;
    await loadSpeciesProfile(sp, { clearPoints: false });
    applyImportedLandmarks(px, {
      image_size: data.image_size,
      source: data.source || f.name,
      spec_name: f.name.endsWith(".json") ? f.name : null,
    });
    status.textContent = `已导入 ${f.name}（${sp} · ${landmarks.length}/${REQUIRED.length} 点）`;
  } catch (err) {
    status.textContent = "导入失败：" + err.message;
  }
  importJsonInput.value = "";
});

speciesSelect.addEventListener("change", async () => {
  try {
    const id = speciesSelect.value;
    if (id === "pig" && window.PigSculpt) {
      await window.PigSculpt.enter();
      return;
    }
    if (window.PigSculpt && window.PigSculpt.isActive()) window.PigSculpt.exit();
    await loadSpeciesProfile(id, { clearPoints: true });
  } catch (err) {
    status.textContent = "切换物种失败：" + err.message;
  }
});

specSelect.addEventListener("change", updateChrome);

loadSpecBtn.addEventListener("click", async () => {
  if (!specSelect.value) return;
  try {
    await loadSpecByName(specSelect.value);
  } catch (err) {
    status.textContent = "载入失败：" + err.message;
  }
});

exportJsonBtn.addEventListener("click", () => {
  if (window.PigSculpt && window.PigSculpt.isActive()) {
    window.PigSculpt.exportJson();
    return;
  }
  exportLandmarksJson();
  status.textContent = "已导出 landmarks JSON";
});

canvas.addEventListener("pointermove", (ev) => {
  if (window.PigSculpt && window.PigSculpt.isActive()) return;
  if (!img) return;
  const p = eventToImage(ev);
  if (p.x < 0 || p.y < 0 || p.x > naturalW || p.y > naturalH) {
    hover = null;
  } else {
    hover = p;
  }
  redraw();
});

canvas.addEventListener("pointerleave", () => {
  if (window.PigSculpt && window.PigSculpt.isActive()) return;
  hover = null;
  redraw();
});

canvas.addEventListener("pointerdown", (ev) => {
  if (window.PigSculpt && window.PigSculpt.isActive()) return;
  if (!img) return;
  const next = nextName();
  if (!next) return;
  ev.preventDefault();
  const p = eventToImage(ev);
  if (p.x < 0 || p.y < 0 || p.x > naturalW || p.y > naturalH) {
    status.textContent = "请点在图片灰框内";
    return;
  }
  landmarks.push({ name: next, x: p.x, y: p.y });
  status.textContent = `已标 ${landmarks.length}: ${LABELS[next]} @ (${Math.round(p.x)}, ${Math.round(p.y)})`;
  updateChrome();
  redraw();
});

undoBtn.addEventListener("click", () => {
  if (window.PigSculpt && window.PigSculpt.isActive()) return;
  landmarks.pop();
  updateChrome();
  redraw();
});

resetBtn.addEventListener("click", () => {
  if (window.PigSculpt && window.PigSculpt.isActive()) {
    window.PigSculpt.resetDefault();
    return;
  }
  landmarks = [];
  updateChrome();
  redraw();
});

function buildRenderBody() {
  const body = {
    species: currentSpecies,
    source_name: sourceFileName,
    landmarks: Object.fromEntries(landmarks.map((p) => [p.name, [p.x, p.y]])),
  };
  if (activeSpecName) body.overwrite_name = activeSpecName;
  if (img) {
    const c = document.createElement("canvas");
    c.width = naturalW;
    c.height = naturalH;
    c.getContext("2d").drawImage(img, 0, 0);
    body.image_b64 = c.toDataURL("image/png");
  } else if (importedImageSize) {
    body.image_size = importedImageSize;
  }
  return body;
}

async function postRender(path, busyText) {
  if (!canRender()) return null;
  doneBtn.disabled = true;
  applyLeBtn.disabled = true;
  status.textContent = busyText;
  try {
    const res = await fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(buildRenderBody()),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    result.src = "data:image/png;base64," + data.png_b64;
    if (data.spec_path) activeSpecName = data.spec_path.split("/").pop();
    await refreshSpecList();
    return data;
  } catch (err) {
    status.textContent = "失败：" + err.message;
    return null;
  } finally {
    updateChrome();
  }
}

doneBtn.addEventListener("click", async () => {
  if (window.PigSculpt && window.PigSculpt.isActive()) {
    await window.PigSculpt.saveJson();
    return;
  }
  const data = await postRender("/api/render", "渲染中…");
  if (data) status.textContent = `已保存 ${data.spec_path} · ${data.png_path}`;
});

applyLeBtn.addEventListener("click", async () => {
  if (window.PigSculpt && window.PigSculpt.isActive()) {
    await window.PigSculpt.applyLe();
    return;
  }
  const data = await postRender("/api/apply", "写入 learnEnglish…");
  if (data && data.applied) {
    const bits = [data.applied.main_rel];
    if (data.applied.cover_rel) bits.push(data.applied.cover_rel);
    status.textContent = `已写入 ${data.applied.species} → ${bits.join(" · ")}`;
  }
});

window.addEventListener("resize", () => {
  if (window.PigSculpt && window.PigSculpt.isActive()) return;
  layoutCanvas();
});

layoutCanvas();
loadSpeciesProfile("cow", { clearPoints: true })
  .then(() => refreshSpecList())
  .catch((err) => {
    status.textContent = "初始化失败：" + err.message;
  });
