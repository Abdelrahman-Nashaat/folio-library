lucide.createIcons();
const select = (s) => document.querySelector(s);
const arabic = document.documentElement.lang === "ar";
document.querySelectorAll("[data-qr]").forEach(button => {
  button.addEventListener("click", async () => {
    const id = button.dataset.qr;
    const image = document.querySelector('img[alt="' + id + '"]');
    try {
      await image.decode();
      const canvas = document.createElement("canvas");
      // 21 modules plus four quiet modules on each edge.
      canvas.width = canvas.height = 29 * 16;
      const ctx = canvas.getContext("2d");
      ctx.fillStyle = "white";
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
      const link = document.createElement("a");
      link.download = "Folio-" + id + ".png";
      link.href = canvas.toDataURL("image/png");
      link.click();
    } catch {
      alert(arabic ? "تعذر تحميل الرمز" : "Unable to load the QR code.");
    }
  });
});
const labelFilter = select("#label-filter");
if (labelFilter) {
  const labels = document.querySelectorAll("[data-copy]");
  function updateSheet() {
    const term = labelFilter.value.toLowerCase().trim();
    let count = 0;
    let ready = true;
    for (const label of labels) {
      label.hidden = /^c\d+$/.test(term)
        ? label.dataset.copy.toLowerCase() !== term
        : !label.querySelector("strong").textContent.toLowerCase().includes(term);
      if (!label.hidden) {
        count++;
        if (!label.querySelector("img").naturalWidth) ready = false;
      }
    }
    select("#label-count").textContent = count + " / " + labels.length;
    select("#print-labels").disabled = !ready || !count;
  }
  labelFilter.addEventListener("input", updateSheet);
  window.addEventListener("load", updateSheet);
  updateSheet();
}
const searchLoans = select("#loan-search");
if (searchLoans) {
  const status = select("#loan-status");
  const loans = document.querySelectorAll(".loan");
  function filterLoans() {
    const term = searchLoans.value.toLowerCase().trim();
    let visible = 0;
    for (const row of loans) {
      const match = /^c\d+$/.test(term)
        ? row.dataset.copy.toLowerCase() === term
        : row.textContent.toLowerCase().includes(term);
      row.hidden = (status.value && status.value !== row.dataset.status) || !match;
      if (!row.hidden) visible++;
    }
    select("#loan-count").textContent = visible + " / " + loans.length;
    select("#no-loans").hidden = visible > 0;
  }
  searchLoans.addEventListener("input", filterLoans);
  status.addEventListener("change", filterLoans);
  filterLoans();
}
setTimeout(() => select(".toast")?.remove(), 6500);
const video = select("video");
function decode(source, width, height) {
  if (!width || !height) return false;
  const canvas = document.createElement("canvas");
  const scale = Math.min(1, 1100 / Math.max(width, height));
  canvas.width = width * scale;
  canvas.height = height * scale;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "white";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(source, 0, 0, canvas.width, canvas.height);
  const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height);
  const code = jsQR(pixels.data, pixels.width, pixels.height)?.data;
  if (!/^[MC][0-9]+$/.test(code)) return false;
  const input = select(
    code.startsWith("M") ? "input[name=member]" : "input[name=copy]",
  );
  input.value = code;
  input.dispatchEvent(new Event("input", {bubbles:true}));
  select("#status").textContent = "✓ " + code;
  return true;
}
function stopCamera() {
  video.srcObject?.getTracks().forEach((track) => track.stop());
  video.srcObject = null;
  video.hidden = true;
}
async function scan() {
  if (video.srcObject) return stopCamera();
  try {
    video.srcObject = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "environment" },
    });
    video.hidden = false;
    await video.play();
    const frame = () => {
      if (!video.srcObject) return;
      if (decode(video, video.videoWidth, video.videoHeight)) stopCamera();
      else setTimeout(frame, 180);
    };
    frame();
  } catch {
    stopCamera();
    select("#status").textContent = arabic
      ? "استخدم صورة أو أدخل الرقم"
      : "Use a QR image or enter the ID.";
  }
}
select("#upload")?.addEventListener("change", async (e) => {
  try {
    const img = await createImageBitmap(e.target.files[0]);
    if (!decode(img, img.width, img.height)) throw Error();
    stopCamera();
  } catch {
    select("#status").textContent = arabic
      ? "لم يتم التعرف على الرمز"
      : "No Folio code detected.";
  }
  e.target.value = "";
});
