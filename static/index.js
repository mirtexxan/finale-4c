const streamTrack = document.querySelector("#messageStreamTrack");
const homeGalleryStrip = document.querySelector("#homeGalleryStrip");
const homeGalleryTrack = document.querySelector("#homeGalleryTrack");
const STREAM_GAP_ITEM = '<span class="stream-item stream-gap" aria-hidden="true"></span>';
const PHOTO_GAP_ITEM = '<span class="home-gallery-item home-gallery-gap" aria-hidden="true"></span>';

function updateStreamMetaVisibility() {
  const threshold = 24;
  const scrollPosition = window.scrollY + window.innerHeight;
  const pageHeight = document.documentElement.scrollHeight;
  const atPageEnd = scrollPosition >= pageHeight - threshold;

  document.body.classList.toggle("at-page-end", atPageEnd);
}

function escapeHtml(value) {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function escapeAttribute(value) {
  return escapeHtml(value).replaceAll("`", "&#096;");
}

async function loadRandomMessages() {
  if (!streamTrack) return;

  try {
    const response = await fetch("/api/notes/random?limit=10", {
      headers: { Accept: "application/json" },
    });

    if (!response.ok) {
      throw new Error("Errore nel caricamento");
    }

    const notes = await response.json();
    if (!Array.isArray(notes) || notes.length === 0) {
      streamTrack.innerHTML = '<span class="stream-item">Nessun messaggio in bacheca.</span>';
      return;
    }

    const items = notes
      .map((note) => `<span class="stream-item">🧱 ${escapeHtml(note.author || "Anonimo")}: ${escapeHtml(note.message || "")}</span>`)
      .join("");

    // Add empty slots between loops so short feeds do not restart immediately.
    const gapSlots = notes.length <= 3 ? STREAM_GAP_ITEM.repeat(4) : STREAM_GAP_ITEM.repeat(2);

    streamTrack.innerHTML = `${items}${gapSlots}${items}${gapSlots}`;
  } catch {
    streamTrack.innerHTML = '<span class="stream-item">Messaggi temporaneamente non disponibili.</span>';
  }
}

async function loadGalleryStrip() {
  if (!homeGalleryStrip || !homeGalleryTrack) return;

  try {
    const response = await fetch("/api/photos/random?limit=10", {
      headers: { Accept: "application/json" },
    });

    if (!response.ok) {
      throw new Error("Errore nel caricamento");
    }

    const photos = await response.json();
    if (!Array.isArray(photos) || photos.length === 0) {
      homeGalleryStrip.hidden = true;
      return;
    }

    const items = photos
      .filter((photo) => photo && photo.image_url)
      .map((photo) => {
        const caption = (photo.caption || "Foto della classe").trim();
        const uploader = (photo.uploader || "Anonimo").trim();
        const alt = `${caption} - ${uploader}`;
        return `<a class="home-gallery-item" href="/gallery" title="Apri galleria"><img src="${escapeAttribute(photo.image_url)}" alt="${escapeAttribute(alt)}" loading="lazy" /><span>${escapeHtml(caption)}</span></a>`;
      })
      .join("");

    if (!items) {
      homeGalleryStrip.hidden = true;
      return;
    }

    const gapSlots = photos.length <= 4 ? PHOTO_GAP_ITEM.repeat(4) : PHOTO_GAP_ITEM.repeat(2);
    homeGalleryTrack.innerHTML = `${items}${gapSlots}${items}${gapSlots}`;
  } catch {
    homeGalleryStrip.hidden = true;
  }
}

loadRandomMessages();
loadGalleryStrip();

window.addEventListener("scroll", updateStreamMetaVisibility, { passive: true });
window.addEventListener("resize", updateStreamMetaVisibility);
updateStreamMetaVisibility();
