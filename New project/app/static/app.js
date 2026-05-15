const documentText = document.querySelector("#documentText");
const simplifyBtn = document.querySelector("#simplifyBtn");
const simplifiedText = document.querySelector("#simplifiedText");
const summary = document.querySelector("#summary");
const entities = document.querySelector("#entities");
const fileInput = document.querySelector("#fileInput");
const modeBadge = document.querySelector("#modeBadge");
const chatForm = document.querySelector("#chatForm");
const questionInput = document.querySelector("#questionInput");
const chatLog = document.querySelector("#chatLog");

const chatHistory = [];

async function getJson(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail || "Request failed");
  }
  return response.json();
}

function renderEntities(data) {
  entities.innerHTML = "";
  const labels = {
    dates: "Dates",
    amounts: "Amounts",
    parties: "Parties",
    legal_references: "Legal references",
  };

  Object.entries(labels).forEach(([key, label]) => {
    const card = document.createElement("div");
    card.className = "entity-card";
    const title = document.createElement("strong");
    title.textContent = label;
    card.appendChild(title);

    const values = data[key] || [];
    if (!values.length) {
      const empty = document.createElement("span");
      empty.textContent = "None found";
      card.appendChild(empty);
    } else {
      values.forEach((value) => {
        const chip = document.createElement("span");
        chip.textContent = value;
        card.appendChild(chip);
      });
    }
    entities.appendChild(card);
  });
}

async function simplifyCurrentText() {
  simplifyBtn.disabled = true;
  simplifyBtn.textContent = "Simplifying...";
  try {
    const data = await getJson("/api/simplify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: documentText.value }),
    });
    summary.textContent = data.summary;
    simplifiedText.textContent = data.simplified_text;
    renderEntities(data.extracted_entities);
  } catch (error) {
    simplifiedText.innerHTML = `<span class="notice">${error.message}</span>`;
  } finally {
    simplifyBtn.disabled = false;
    simplifyBtn.textContent = "Simplify document";
  }
}

function addMessage(role, text) {
  const message = document.createElement("div");
  message.className = `message ${role}`;
  message.textContent = text;
  chatLog.appendChild(message);
  chatLog.scrollTop = chatLog.scrollHeight;
}

async function askQuestion(question) {
  addMessage("user", question);
  questionInput.value = "";
  const pending = "Thinking with the document context...";
  addMessage("bot", pending);
  const pendingNode = chatLog.lastElementChild;

  try {
    const data = await getJson("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        document_text: documentText.value,
        chat_history: chatHistory,
      }),
    });
    pendingNode.textContent = data.answer;
    chatHistory.push({ role: "user", content: question });
    chatHistory.push({ role: "assistant", content: data.answer });
  } catch (error) {
    pendingNode.textContent = error.message;
    pendingNode.classList.add("notice");
  }
}

fileInput.addEventListener("change", async () => {
  const file = fileInput.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);
  simplifiedText.textContent = "Reading uploaded document...";

  try {
    const text = await file.text().catch(() => "");
    if (text) documentText.value = text;
    const data = await getJson("/api/upload", {
      method: "POST",
      body: formData,
    });
    summary.textContent = data.summary;
    simplifiedText.textContent = data.simplified_text;
    renderEntities(data.extracted_entities);
  } catch (error) {
    simplifiedText.innerHTML = `<span class="notice">${error.message}</span>`;
  }
});

simplifyBtn.addEventListener("click", simplifyCurrentText);

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = questionInput.value.trim();
  if (question) await askQuestion(question);
});

getJson("/health")
  .then((data) => {
    modeBadge.textContent = data.mode === "lora-llm" ? "LoRA adapter active" : "Local retrieval mode";
  })
  .catch(() => {
    modeBadge.textContent = "Offline";
  });

simplifyCurrentText();
