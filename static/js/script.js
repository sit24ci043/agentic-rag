
const chatArea = document.getElementById("chatArea");
const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const pdfInput = document.getElementById("pdfInput");
const uploadStatus = document.getElementById("uploadStatus");
const welcomeScreen = document.getElementById("welcomeScreen");
const newChatBtn = document.getElementById("newChatBtn");


// Display a chat message
function addMessage(content, sender, source = null) {
    const message = document.createElement("div");
    message.className = `message ${sender}`;

    const messageContent = document.createElement("div");
    messageContent.className = "message-content";

    messageContent.textContent = content;

    message.appendChild(messageContent);

    if (source) {
        const sourceLabel = document.createElement("span");
        sourceLabel.className = "source-label";

        const sourceNames = {
            private_kb: "Private Knowledge Base · Pinecone",
            web_search: "Web Search · Tavily",
            direct: "Direct AI Response",
            insufficient_evidence: "Insufficient Evidence"
        };

        sourceLabel.textContent =
            sourceNames[source] || source;

        messageContent.appendChild(
            document.createElement("br")
        );

        messageContent.appendChild(sourceLabel);
    }

    chatArea.appendChild(message);
    chatArea.scrollTop = chatArea.scrollHeight;

    return message;
}


// Show welcome screen only when there are no messages
function removeWelcomeScreen() {
    const welcome = document.getElementById("welcomeScreen");

    if (welcome) {
        welcome.remove();
    }
}


// Send question to backend
async function sendQuestion(question) {
    const cleanQuestion = question.trim();

    if (!cleanQuestion || sendBtn.disabled) {
        return;
    }

    removeWelcomeScreen();

    addMessage(cleanQuestion, "user");

    questionInput.value = "";
    questionInput.style.height = "auto";

    sendBtn.disabled = true;
    sendBtn.textContent = "Thinking...";

    const loadingMessage = addMessage(
        "Analyzing your question and retrieving relevant information...",
        "assistant"
    );

    try {
        const response = await fetch("/api/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: cleanQuestion
            })
        });

        const data = await response.json();

        loadingMessage.remove();

        if (!response.ok) {
            throw new Error(
                data.detail || "Unable to process your question."
            );
        }

        addMessage(
            data.answer,
            "assistant",
            data.source
        );

    } catch (error) {
        loadingMessage.remove();

        addMessage(
            `Error: ${error.message}`,
            "assistant"
        );

    } finally {
        sendBtn.disabled = false;
        sendBtn.textContent = "Send";
        questionInput.focus();
    }
}


// Send button
sendBtn.addEventListener("click", () => {
    sendQuestion(questionInput.value);
});


// Enter to send, Shift + Enter for a new line
questionInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendQuestion(questionInput.value);
    }
});


// Auto-resize text area
questionInput.addEventListener("input", () => {
    questionInput.style.height = "auto";

    questionInput.style.height =
        Math.min(questionInput.scrollHeight, 120) + "px";
});


// Suggested questions
document.querySelectorAll(".suggestion-card").forEach((button) => {
    button.addEventListener("click", () => {
        const question = button.dataset.question;
        sendQuestion(question);
    });
});


// Upload PDF
pdfInput.addEventListener("change", async () => {
    const file = pdfInput.files[0];

    if (!file) {
        return;
    }

    removeWelcomeScreen();

    if (file.type !== "application/pdf") {
        uploadStatus.textContent = "Please select a PDF file.";
        pdfInput.value = "";
        return;
    }

    uploadStatus.textContent = "Uploading and processing PDF...";

    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await fetch("/api/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "PDF upload failed."
            );
        }

        uploadStatus.textContent =
            `${data.filename} uploaded successfully · ` +
            `${data.chunks} chunks added`;

        addMessage(
            `Your document "${data.filename}" has been successfully processed and added to the knowledge base. ${data.chunks} text chunks were stored in Pinecone.`,
            "assistant",
            "private_kb"
        );

    } catch (error) {
        uploadStatus.textContent =
            `Upload failed: ${error.message}`;

    } finally {
        pdfInput.value = "";
    }
});


// Start a new conversation
newChatBtn.addEventListener("click", () => {
    chatArea.innerHTML = "";

    const welcome = document.createElement("div");
    welcome.className = "welcome-screen";
    welcome.id = "welcomeScreen";

    welcome.innerHTML = `
        <div class="welcome-icon">✦</div>
        <h2>How can I help you today?</h2>
        <p>Ask questions about IT support, technical documentation,
        troubleshooting and enterprise knowledge.</p>
    `;

    chatArea.appendChild(welcome);

    uploadStatus.textContent =
        "Upload documents to your knowledge base";

    questionInput.value = "";
    questionInput.focus();
});
