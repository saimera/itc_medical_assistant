const SOURCE_PATTERN = /\s\*Source:\s\*https?:\/\/\S+/gi;

const form = document.querySelector("#chat-form");
const input = document.querySelector("#question");
const submitButton = form.querySelector("button");
const chatArea = document.querySelector(".chat-area");
const welcome = document.querySelector("#welcome");
const messages = document.querySelector("#messages");
let loading = false;

function addMessage(role, text, sources = []) {
  const message = document.createElement("div");
  message.className = `message ${role === "user" ? "message-user" : "message-assistant"}`;
  message.textContent = text;

  if (sources.length > 0) {
    const sourceList = document.createElement("div");
    sourceList.className = "sources";
    sourceList.append("Sources:");

    for (const source of sources) {
      const link = document.createElement("a");
      link.href = source.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = source.title;
      sourceList.append(link);
    }

    message.append(sourceList);
  }

  welcome.hidden = true;
  messages.hidden = false;
  chatArea.classList.add("chat-started");
  messages.append(message);
  messages.scrollTop = messages.scrollHeight;
  return message;
}

function updateSubmitButton() {
  submitButton.disabled = loading || !input.value.trim();
}

input.addEventListener("input", updateSubmitButton);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question || loading) return;

  addMessage("user", question);
  input.value = "";
  loading = true;
  updateSubmitButton();
  const loadingMessage = addMessage("assistant", "Searching the profile…");

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });

    if (!response.ok) throw new Error(`Request failed: ${response.status}`);

    const data = await response.json();
    const answer = (data.answer || "No answer returned.")
      .replace(SOURCE_PATTERN, "")
      .trim();
    loadingMessage.remove();
    addMessage("assistant", answer, data.sources || []);
  } catch (error) {
    console.error("Error fetching response:", error);
    loadingMessage.textContent =
      "Could not get a response. Check that the backend is running.";
  } finally {
    loading = false;
    updateSubmitButton();
    input.focus();
  }
});
