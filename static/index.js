const streamTrack = document.querySelector("#messageStreamTrack");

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

    streamTrack.innerHTML = `${items}${items}`;
  } catch {
    streamTrack.innerHTML = '<span class="stream-item">Messaggi temporaneamente non disponibili.</span>';
  }
}

loadRandomMessages();

window.addEventListener("scroll", updateStreamMetaVisibility, { passive: true });
window.addEventListener("resize", updateStreamMetaVisibility);
updateStreamMetaVisibility();
