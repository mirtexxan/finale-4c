const uploaderInput = document.querySelector("#uploader");
const captionInput = document.querySelector("#caption");
const webcamPreview = document.querySelector("#webcamPreview");
const webcamCanvas = document.querySelector("#webcamCanvas");
const cameraSelect = document.querySelector("#cameraSelect");
const startWebcamBtn = document.querySelector("#startWebcamBtn");
const captureWebcamBtn = document.querySelector("#captureWebcamBtn");
const uploadWebcamBtn = document.querySelector("#uploadWebcamBtn");
const webcamStatus = document.querySelector("#webcamStatus");

const photoModal = document.querySelector("#photoModal");
const photoModalImage = document.querySelector("#photoModalImage");
const closePhotoModalBtn = document.querySelector("#closePhotoModalBtn");
const galleryPhotos = document.querySelectorAll(".gallery-photo");

let stream = null;
let hasSnapshot = false;

function setWebcamStatus(message, isError = false) {
  if (!webcamStatus) return;
  webcamStatus.textContent = message;
  webcamStatus.dataset.state = isError ? "error" : "ok";
}

function stopCurrentStream() {
  if (!stream) return;
  stream.getTracks().forEach((track) => track.stop());
  stream = null;
}

function getSelectedCameraId() {
  if (!cameraSelect || !cameraSelect.value) return null;
  return cameraSelect.value;
}

function renderCameraOptions(devices) {
  if (!cameraSelect) return;

  const previousValue = cameraSelect.value;
  cameraSelect.innerHTML = "";

  if (devices.length === 0) {
    const option = document.createElement("option");
    option.value = "";
    option.textContent = "Nessuna camera trovata";
    cameraSelect.appendChild(option);
    cameraSelect.disabled = true;
    return;
  }

  devices.forEach((device, index) => {
    const option = document.createElement("option");
    option.value = device.deviceId;
    option.textContent = device.label || `Camera ${index + 1}`;
    cameraSelect.appendChild(option);
  });

  if (previousValue && devices.some((device) => device.deviceId === previousValue)) {
    cameraSelect.value = previousValue;
  }

  cameraSelect.disabled = devices.length === 0;
}

function initCameraSelectPlaceholder() {
  if (!cameraSelect) return;
  cameraSelect.innerHTML = "";
  const option = document.createElement("option");
  option.value = "";
  option.textContent = "Avvia webcam per vedere le camere";
  cameraSelect.appendChild(option);
  cameraSelect.disabled = true;
}

async function listCameras() {
  if (!(navigator.mediaDevices && navigator.mediaDevices.enumerateDevices)) {
    return [];
  }

  const devices = await navigator.mediaDevices.enumerateDevices();
  const videoInputs = devices.filter((device) => device.kind === "videoinput");
  renderCameraOptions(videoInputs);
  return videoInputs;
}

async function startWebcam() {
  if (!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia)) {
    setWebcamStatus("Webcam non supportata da questo browser.", true);
    return;
  }

  try {
    stopCurrentStream();

    const selectedCameraId = getSelectedCameraId();
    stream = await navigator.mediaDevices.getUserMedia({
      video: selectedCameraId ? { deviceId: { exact: selectedCameraId } } : true,
      audio: false,
    });

    webcamPreview.srcObject = stream;
    const cameras = await listCameras();

    if (cameras.length === 0) {
      setWebcamStatus("Webcam attiva ma nessun dispositivo selezionabile trovato.", true);
      return;
    }

    const track = stream.getVideoTracks()[0];
    const currentDeviceId = track?.getSettings?.().deviceId;
    if (currentDeviceId && cameraSelect) {
      cameraSelect.value = currentDeviceId;
    }

    setWebcamStatus("Webcam attiva. Premi Scatta quando vuoi.");
  } catch (error) {
    const errName = error && error.name ? error.name : "Errore";
    const errMsg = error && error.message ? error.message : "accesso non disponibile";
    setWebcamStatus(`Webcam non avviata (${errName}): ${errMsg}`, true);
  }
}

function captureSnapshot() {
  if (!stream || !webcamPreview.videoWidth || !webcamPreview.videoHeight) {
    setWebcamStatus("Avvia prima la webcam.", true);
    return;
  }

  webcamCanvas.width = webcamPreview.videoWidth;
  webcamCanvas.height = webcamPreview.videoHeight;

  const ctx = webcamCanvas.getContext("2d");
  if (!ctx) {
    setWebcamStatus("Errore interno canvas.", true);
    return;
  }

  ctx.drawImage(webcamPreview, 0, 0, webcamCanvas.width, webcamCanvas.height);
  hasSnapshot = true;
  webcamCanvas.classList.remove("hidden-canvas");
  setWebcamStatus("Snapshot pronto. Premi Carica scatto.");
}

function canvasToBlob(canvas) {
  return new Promise((resolve) => {
    canvas.toBlob((blob) => resolve(blob), "image/jpeg", 0.92);
  });
}

async function uploadSnapshot() {
  if (!hasSnapshot) {
    setWebcamStatus("Fai prima uno scatto.", true);
    return;
  }

  const blob = await canvasToBlob(webcamCanvas);
  if (!blob) {
    setWebcamStatus("Impossibile generare l'immagine.", true);
    return;
  }

  const uploader = uploaderInput?.value.trim() || "Anonimo";
  const caption = captionInput?.value.trim() || "Snapshot webcam";

  const formData = new FormData();
  formData.append("uploader", uploader);
  formData.append("caption", caption);
  formData.append("photo", blob, `webcam-${Date.now()}.jpg`);

  setWebcamStatus("Upload snapshot in corso...");

  try {
    const response = await fetch("/gallery/upload", {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error();
    }

    window.location.href = "/gallery?status=uploaded";
  } catch {
    setWebcamStatus("Errore durante upload dello snapshot.", true);
  }
}

function openPhotoModal(src, alt) {
  if (!photoModal || !photoModalImage) return;
  photoModalImage.src = src;
  photoModalImage.alt = alt || "Anteprima fullscreen";
  photoModal.classList.add("open");
  photoModal.setAttribute("aria-hidden", "false");
}

function closePhotoModal() {
  if (!photoModal || !photoModalImage) return;
  photoModal.classList.remove("open");
  photoModal.setAttribute("aria-hidden", "true");
  photoModalImage.src = "";
}

galleryPhotos.forEach((img) => {
  img.addEventListener("click", () => openPhotoModal(img.src, img.alt));
});

closePhotoModalBtn?.addEventListener("click", closePhotoModal);

photoModal?.addEventListener("click", (event) => {
  if (event.target === photoModal) {
    closePhotoModal();
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    closePhotoModal();
  }
});

cameraSelect?.addEventListener("change", startWebcam);
startWebcamBtn?.addEventListener("click", startWebcam);
captureWebcamBtn?.addEventListener("click", captureSnapshot);
uploadWebcamBtn?.addEventListener("click", uploadSnapshot);

initCameraSelectPlaceholder();

window.addEventListener("beforeunload", () => {
  stopCurrentStream();
});
