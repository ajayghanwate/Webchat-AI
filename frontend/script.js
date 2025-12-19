const API_BASE = "http://localhost:8000";

const urlInput = document.getElementById('url-input');
const buildBtn = document.getElementById('build-btn');
const statusMsg = document.getElementById('status-msg');
const chatSection = document.getElementById('chat-section');
const chatHistory = document.getElementById('chat-history');
const chatInput = document.getElementById('chat-input');
const sendBtn = document.getElementById('send-btn');

// Helpher to add message to chat
function addMessage(role, text) {
    const div = document.createElement('div');
    div.className = `message ${role}-message`;
    div.textContent = text;
    chatHistory.appendChild(div);
    chatHistory.scrollTop = chatHistory.scrollHeight; // Auto-scroll
}

// 1. Build Chatbot (Crawl Website)
buildBtn.addEventListener('click', async () => {
    const url = urlInput.value.trim();
    if (!url) return;

    // Reset UI
    statusMsg.textContent = "Crawling website and building index... (This may take a moment)";
    statusMsg.style.color = "#666";
    buildBtn.disabled = true;
    chatSection.classList.add('hidden');

    try {
        const response = await fetch(`${API_BASE}/crawl`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: url })
        });

        const data = await response.json();

        if (response.ok) {
            statusMsg.textContent = "Success! Chatbot is ready.";
            statusMsg.style.color = "green";

            // Enable Chat Interface
            chatSection.classList.remove('hidden');
            chatInput.disabled = false;
            sendBtn.disabled = false;
            chatInput.focus();
        } else {
            throw new Error(data.detail || "Failed to build chatbot.");
        }
    } catch (error) {
        statusMsg.textContent = `Error: ${error.message}`;
        statusMsg.style.color = "red";
    } finally {
        buildBtn.disabled = false;
    }
});

// 2. Chat Interaction
async function sendMessage() {
    const question = chatInput.value.trim();
    if (!question) return;

    // Add User Message
    addMessage('user', question);
    chatInput.value = '';
    chatInput.disabled = true;
    sendBtn.disabled = true;

    try {
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                question: question,
                chat_history: [] // We can implement history tracking here if needed, but for now we keep it simple
            })
        });

        const data = await response.json();

        if (response.ok) {
            addMessage('bot', data.answer);
        } else {
            addMessage('bot', "Sorry, I encountered an error answering that.");
        }
    } catch (error) {
        addMessage('bot', "Error: Could not reach the server.");
    } finally {
        chatInput.disabled = false;
        sendBtn.disabled = false;
        chatInput.focus();
    }
}

sendBtn.addEventListener('click', sendMessage);
chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});
