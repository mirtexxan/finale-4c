const noteForm = document.querySelector("#noteForm");
const authorInput = document.querySelector("#author");
const messageInput = document.querySelector("#message");
const notesList = document.querySelector("#notesList");
const exportBtn = document.querySelector("#exportBtn");
const formStatus = document.querySelector("#formStatus");

let cachedNotes = [];
const BLOCK_ICONS = ["🧱", "⛏️", "🪨", "🪵", "💎", "🌿", "🔥", "🧭"];

function hashString(value) {
  let hash = 0;

  for (let index = 0; index < value.length; index += 1) {
    hash = (hash * 31 + value.charCodeAt(index)) >>> 0;
  }

  return hash;
}

async function fetchNotes() {
  const response = await fetch("/api/notes", {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    throw new Error("Impossibile caricare le note");
  }

  return response.json();
}

async function createNote(note) {
  const response = await fetch("/api/notes", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify(note),
  });

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new Error(data.error || "Salvataggio non riuscito");
  }

  return response.json();
}

async function deleteNote(noteId) {
  const response = await fetch(`/api/notes/${noteId}`, {
    method: "DELETE",
    headers: {
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new Error(data.error || "Non riesco a eliminare la nota");
  }
}

function setStatus(message, isError = false) {
  if (!formStatus) return;
  formStatus.textContent = message;
  formStatus.dataset.state = isError ? "error" : "ok";
}

function escapeHtml(value) {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function renderNotes() {
  const notes = cachedNotes;

  if (notes.length === 0) {
    notesList.innerHTML = '<div class="empty">Nessun blocco piazzato. La bacheca aspetta il primo saluto.</div>';
    return;
  }

  notesList.innerHTML = notes
    .map((note) => {
      const iconIndex = hashString(String(note.id || note.created_at || note.author || "0")) % BLOCK_ICONS.length;
      const noteIcon = BLOCK_ICONS[iconIndex];

      return `
      <article class="note">
        <div class="meta">
          <span class="note-author">
            <span class="note-icon" aria-hidden="true">${noteIcon}</span>
            ${escapeHtml(note.author || "Anonimo")}
          </span>
          <span>${escapeHtml(note.created_at)}</span>
        </div>
        <p>${escapeHtml(note.message)}</p>
        <button class="danger note-delete" type="button" data-id="${escapeHtml(String(note.id))}" aria-label="Elimina nota di ${escapeHtml(note.author || "Anonimo")}">
          Elimina nota
        </button>
      </article>
    `;
    })
    .join("");
}

noteForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const author = authorInput.value.trim() || "Anonimo";
  const message = messageInput.value.trim();

  if (!message) {
    messageInput.focus();
    return;
  }

  setStatus("Salvataggio in corso...");

  try {
    const created = await createNote({ author, message });
    cachedNotes.unshift(created);
    noteForm.reset();
    renderNotes();
    setStatus("Blocco piazzato nella bacheca.");
  } catch (error) {
    setStatus(error.message || "Errore di salvataggio", true);
  }
});

notesList.addEventListener("click", async (event) => {
  const target = event.target;
  if (!(target instanceof HTMLButtonElement) || !target.classList.contains("note-delete")) {
    return;
  }

  const noteId = target.dataset.id;
  if (!noteId) return;

  try {
    await deleteNote(noteId);
    cachedNotes = cachedNotes.filter((note) => String(note.id) !== noteId);
    renderNotes();
    setStatus("Nota eliminata.");
  } catch (error) {
    setStatus(error.message || "Errore eliminazione nota", true);
  }
});

exportBtn.addEventListener("click", () => {
  const notes = cachedNotes;
  const text = notes.length
    ? notes.map((note) => `- ${note.created_at} - ${note.author}: ${note.message}`).join("\n")
    : "Nessuna nota salvata.";

  const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "saluti-finali-4ctlc.txt";
  link.click();
  URL.revokeObjectURL(url);
});

async function init() {
  try {
    cachedNotes = await fetchNotes();
    renderNotes();
    setStatus("Bacheca sincronizzata con Vercel Blob.");
  } catch (error) {
    setStatus(`Errore caricamento note: ${error.message || "server non raggiungibile"}`, true);
    notesList.innerHTML = '<div class="empty">La bacheca non risponde. Controlla il server Flask.</div>';
  }
}

init();
