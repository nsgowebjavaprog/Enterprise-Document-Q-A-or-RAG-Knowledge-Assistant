const API_BASE = "http://localhost:8000/api";

const fileInput = document.getElementById("fileInput");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");
const docList = document.getElementById("docList");
const chatWindow = document.getElementById("chatWindow");
const questionInput = document.getElementById("questionInput");
const askBtn = document.getElementById("askBtn");

async function loadDocuments() {
  const res = await fetch(`${API_BASE}/documents`);
  const docs = await res.json();
  docList.innerHTML = "";
  docs.forEach((d) => {
    const li = document.createElement("li");
    li.textContent = `${d.filename} — ${d.num_chunks} chunks`;
    docList.appendChild(li);
  });
}

uploadBtn.addEventListener("click", async () => {
  if (!fileInput.files.length) {
    uploadStatus.textContent = "Choose a file first.";
    return;
  }
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  uploadStatus.textContent = "Uploading & indexing...";
  try {
    const res = await fetch(`${API_BASE}/upload`, { method: "POST", body: formData });
    if (!res.ok) throw new Error((await res.json()).detail || "Upload failed");
    uploadStatus.textContent = "Done ✅";
    fileInput.value = "";
    loadDocuments();
  } catch (err) {
    uploadStatus.textContent = `Error: ${err.message}`;
  }
});

function addMessage(role, content, sources = []) {
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  const sourcesHtml =
    sources.length > 0
      ? `<div class="sources">Sources: ${sources.map((s) => s.source).join(", ")}</div>`
      : "";
  div.innerHTML = `<div class="role">${role === "user" ? "You" : "Assistant"}</div>
                    <div class="content">${content}</div>${sourcesHtml}`;
  chatWindow.appendChild(div);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function askQuestion() {
  const question = questionInput.value.trim();
  if (!question) return;

  addMessage("user", question);
  questionInput.value = "";

  try {
    const res = await fetch(`${API_BASE}/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await res.json();
    addMessage("bot", data.answer, data.sources);
  } catch (err) {
    addMessage("bot", `Error: ${err.message}`);
  }
}

askBtn.addEventListener("click", askQuestion);
questionInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") askQuestion();
});

loadDocuments();
