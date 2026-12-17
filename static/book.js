import * as T from "./three.module.min.js";

const cloth = [
  "#641e0e",
  "#101e37",
  "#083e32",
  "#634423",
  "#133d2b",
  null,
  "#0c263e",
];
const sheets = new Map();
async function sheet(art) {
  const id = 1 + Math.floor(art / 6);
  if (!sheets.has(id)) {
    const img = new Image();
    img.src = "/static/art/books" + id + ".webp";
    sheets.set(
      id,
      img.decode().then(() => img),
    );
  }
  return sheets.get(id);
}
function paint(w, h, draw) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  draw(c.getContext("2d"), w, h);
  const map = new T.CanvasTexture(c);
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 4;
  return map;
}
function paper(vertical) {
  return paint(vertical ? 512 : 32, vertical ? 32 : 512, (g, w, h) => {
    g.fillStyle = "#fce9c9";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 512; i++) {
      g.fillStyle = "rgba(80,40,18," + Math.random() * 0.42 + ")";
      if (vertical) g.fillRect(i, 0, 1, h);
      else g.fillRect(0, i, w, 1);
    }
  });
}
function jacket(img, art) {
  return paint(600, 900, (g, w, h) => {
    const sw = img.width / 3,
      sh = img.height / 2;
    g.drawImage(
      img,
      (art % 3) * sw + 2,
      (Math.floor(art / 3) % 2) * sh + 2,
      sw - 4,
      sh - 4,
      0,
      0,
      w,
      h,
    );
    const fold = g.createLinearGradient(0, 0, 42, 0);
    ["#0006", "#fff2", "#0001", "#0005", "#fff3", "#fff0"].forEach((c, i) =>
      fold.addColorStop(i / 5, c),
    );
    g.fillStyle = fold;
    g.fillRect(0, 0, 42, h);
    g.strokeStyle = "#fff4";
    g.lineWidth = 2;
    g.strokeRect(1, 1, w - 2, h - 2);
  });
}
function binding({ title, author, art }, spine) {
  return paint(spine ? 160 : 600, 900, (g, w, h) => {
    g.fillStyle = cloth[art];
    g.fillRect(0, 0, w, h);
    g.fillStyle = g.strokeStyle = "#f8cf84";
    g.textAlign = "center";
    g.textBaseline = "middle";
    if (spine) {
      for (const y of [26, 33, 109, 785, 862, 869]) g.fillRect(0, y, w, 3);
      g.font = "italic 54px Archive";
      g.fillText("F", w / 2, 69);
      g.translate(w / 2, 450);
      g.rotate(Math.PI / 2);
      g.font = "500 54px Archive";
      g.fillText(title.toUpperCase(), 0, 0, 610);
      return;
    }
    for (const pad of [24, 34])
      g.strokeRect(pad, pad, w - 2 * pad, h - 2 * pad);
    g.translate(300, 335);
    for (let i = 0; i < 36; i++) {
      g.rotate(Math.PI / 18);
      g.beginPath();
      g.ellipse(0, -91, 37, 115, 0, 0, 2 * Math.PI);
      g.stroke();
    }
    g.beginPath();
    g.arc(0, 0, 42, 0, 2 * Math.PI);
    g.fill();
    g.font = "500 54px Archive";
    g.fillText(title, 0, 284, 490);
    g.font = "italic 34px Archive";
    g.fillText(author, 0, 345);
    g.font = "500 20px Manrope";
    g.fillText("F O L I O", 0, 465);
  });
}
// Sweep a half ellipse between the two boards, with the title wrapped around it.
function curvedSpine() {
  const points = [],
    uv = [],
    indices = [];
  for (let i = 0; i <= 32; i++) {
    const a = (i * Math.PI) / 32;
    for (const y of [-1.5, 1.5]) {
      points.push(-1 - 0.095 * Math.sin(a), y, -0.225 * Math.cos(a));
      uv.push(i / 32, y > 0 ? 1 : 0);
    }
    const j = 2 * i;
    if (i) indices.push(j - 2, j, j - 1, j - 1, j, j + 1);
  }
  const shape = new T.BufferGeometry();
  shape.setAttribute("position", new T.Float32BufferAttribute(points, 3));
  shape.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
  shape.setIndex(indices);
  shape.computeVertexNormals();
  return shape;
}
export function makeBook(canvas, reduce) {
  const renderer = new T.WebGLRenderer({
    canvas,
    alpha: true,
    antialias: true,
  });
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(30, 1, 0.1, 40),
    book = new T.Group();
  camera.position.z = 8.8;
  scene.add(book, new T.HemisphereLight(0xfffaff, 0xffdec3, 1.82));
  function light(color, power, x, y, z) {
    const lamp = new T.DirectionalLight(color, power);
    lamp.position.set(x, y, z);
    scene.add(lamp);
  }
  light(0xfff8ed, 1.68, -4, 5, 6);
  light(0xffe0bc, 2.6, 3, 3, -4);
  const surface = (map = null) =>
    new T.MeshStandardMaterial({ map, roughness: 0.57 });
  const edges = surface(),
    front = surface(),
    back = surface(),
    wrap = surface();
  const long = surface(paper(true)),
    short = surface(paper(false));
  function mesh(geometry, materials, z = 0) {
    const part = new T.Mesh(geometry, materials);
    part.position.z = z;
    book.add(part);
  }
  mesh(new T.BoxGeometry(1.96, 2.92, 0.37), [
    long,
    edges,
    short,
    short,
    edges,
    edges,
  ]);
  const board = new T.BoxGeometry(2, 3, 0.04);
  mesh(board, [edges, edges, edges, edges, front, edges], 0.205);
  mesh(board, [edges, edges, edges, edges, edges, back], -0.205);
  mesh(curvedSpine(), wrap);
  let yaw = 0.44,
    pitch = -0.09,
    roll = -0.105,
    zoom = 1,
    angle = yaw,
    tilt = pitch,
    bank = roll,
    size = zoom;
  let visible = false,
    frame = 0,
    last = 0,
    version = 0,
    pendingTitle = null,
    resized = true;
  function step(time) {
    frame = 0;
    if (!visible || !front.map) return;
    // Resize and paint in the same frame. Changing the buffer clears its pixels.
    if (resized) {
      const { clientWidth: w, clientHeight: h } = canvas;
      if (!w || !h) return;
      resized = false;
      renderer.setPixelRatio(Math.min(devicePixelRatio, 1.8));
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.position.z = 8.8 * Math.max(1, 0.64 / camera.aspect);
      camera.updateProjectionMatrix();
    }
    const rate = reduce ? 1 : 1 - Math.exp(-Math.min(50, time - last) / 112);
    last = time;
    angle += (yaw - angle) * rate;
    tilt += (pitch - tilt) * rate;
    bank += (roll - bank) * rate;
    size += (zoom - size) * rate;
    const wave = reduce ? 0 : Math.sin(time * 0.0011);
    book.rotation.set(tilt, angle + wave * 0.045, bank, "ZXY");
    book.scale.setScalar(size);
    book.position.y = 0.055 * wave;
    renderer.render(scene, camera);
    if (pendingTitle) {
      canvas.dataset.title = pendingTitle;
      pendingTitle = null;
      canvas.dispatchEvent(new Event("rendered"));
    }
    if (!reduce) wake();
  }
  function wake() {
    if (visible && !frame) frame = requestAnimationFrame(step);
  }
  new ResizeObserver(() => {
    resized = true;
    wake();
  }).observe(canvas);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    wake();
  }).observe(canvas);
  return {
    async change(data, direction) {
      const token = ++version;
      const image = await sheet(data.art);
      if (token !== version) return;
      pendingTitle = data.title;
      edges.color.set(cloth[data.art]);
      for (const [material, map] of [
        [front, jacket(image, data.art)],
        [back, binding(data, false)],
        [wrap, binding(data, true)],
      ]) {
        material.map?.dispose();
        material.map = map;
        material.needsUpdate = true;
      }
      yaw = 0.44;
      pitch = -0.09;
      roll = -0.105;
      zoom = 1;
      angle = yaw - direction * 1.37;
      wake();
    },
    drag(x, y) {
      yaw += x;
      pitch = Math.max(-1.4, Math.min(1.4, pitch + y));
      roll = 0;
      wake();
    },
    focus(on) {
      zoom = on ? 1.24 : 1;
      roll = on ? 0 : -0.105;
      pitch = on ? 0 : -0.09;
      yaw = on ? 0 : 0.44;
      wake();
    },
    flip() {
      yaw = Math.round(yaw / Math.PI) * Math.PI + Math.PI;
      roll = 0;
      pitch = 0;
      wake();
    },
  };
}
