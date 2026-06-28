function appendMessage(text, type) {
    const chatBox = document.getElementById("chatBox");

    const div = document.createElement("div");
    div.className = "message " + type;
    div.innerText = text;

    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function updateContext(context) {
    const box = document.getElementById("contextBox");
    box.innerHTML = "";

    if (!context || context.length === 0) {
        box.innerHTML = "<p>No context available</p>";
        return;
    }

    context.forEach((item, index) => {
        const div = document.createElement("div");
        div.className = "context-item";
        div.innerText = JSON.stringify(item, null, 2);
        box.appendChild(div);
    });
}

function sendMessage() {
    const input = document.getElementById("userInput");
    const sessionId = document.getElementById("sessionId").value;

    const message = input.value.trim();
    if (!message) return;

    appendMessage(message, "user");
    input.value = "";

    const xhr = new XMLHttpRequest();
    xhr.open("POST", "http://127.0.0.1:8000/chat", true);
    xhr.setRequestHeader("Content-Type", "application/json");

    xhr.onreadystatechange = function () {
        if (xhr.readyState === 4) {

            if (xhr.status === 200) {
                const res = JSON.parse(xhr.responseText);

                if (res.success) {
                    appendMessage(res.response, "bot");

                    // NOTE: your backend does not return context yet
                    // but this prepares frontend for upgrade
                    updateContext(res.context || []);
                } else {
                    appendMessage("Error: " + res.error, "bot");
                }

            } else {
                appendMessage("Server error", "bot");
            }
        }
    };

    xhr.send(JSON.stringify({
        message: message,
        session_id: sessionId
    }));
}