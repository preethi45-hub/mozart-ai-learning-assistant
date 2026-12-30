
const userInput = document.getElementById("userInput");
const sendButton = document.getElementById("sendButton");
const chatMessages = document.getElementById("chatMessages");

// ======================================
// MERMAID CONFIGURATION
// ======================================

if (typeof mermaid !== "undefined") {
    mermaid.initialize({
        startOnLoad: false,
        theme: "base",
        securityLevel: "strict",
        fontFamily: "Arial, sans-serif",

        themeVariables: {
            background: "#FFFFFF",
            primaryColor: "#EAF2FF",
            primaryTextColor: "#17365D",
            primaryBorderColor: "#3975B9",
            lineColor: "#64748B",
            secondaryColor: "#F1EAFE",
            tertiaryColor: "#E4F5EA",
            fontSize: "15px",
            edgeLabelBackground: "#FFFFFF"
        },

        flowchart: {
            useMaxWidth: true,
            htmlLabels: true,
            curve: "basis",
            nodeSpacing: 55,
            rankSpacing: 75,
            padding: 20
        }
    });
}

// ======================================
// DISPLAY MESSAGES
// ======================================

function addMessage(message, sender) {

    const messageDiv = document.createElement("div");

    messageDiv.classList.add(
        sender === "user" ? "user-message" : "bot-message"
    );

    messageDiv.textContent = message;

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageDiv;
}

// ======================================
// RENDER MARKDOWN AND MERMAID
// ======================================

async function renderBotAnswer(messageDiv, answer) {

    const mermaidBlocks = [];

    // Extract Mermaid code blocks
    const processedAnswer = answer.replace(
        /```mermaid\s*([\s\S]*?)```/gi,
        function(match, diagram) {

            const placeholder =
                `MERMAID_PLACEHOLDER_${mermaidBlocks.length}`;

            mermaidBlocks.push(diagram.trim());

            return `\n\n${placeholder}\n\n`;
        }
    );

    // Render Markdown safely
    if (
        typeof marked !== "undefined" &&
        typeof DOMPurify !== "undefined"
    ) {

        messageDiv.innerHTML = DOMPurify.sanitize(
            marked.parse(processedAnswer)
        );

    } else {

        messageDiv.textContent = processedAnswer;
        return;
    }

    // Replace placeholders with diagram containers
    const paragraphs = messageDiv.querySelectorAll("p");

    paragraphs.forEach(paragraph => {

        const match = paragraph.textContent.trim().match(
            /^MERMAID_PLACEHOLDER_(\d+)$/
        );

        if (!match) return;

        const index = Number(match[1]);

        if (mermaidBlocks[index] === undefined) return;

        const wrapper = document.createElement("div");
        wrapper.className = "mermaid-wrapper";

        const diagram = document.createElement("div");
        diagram.className = "mermaid";
        diagram.textContent = mermaidBlocks[index];

        wrapper.appendChild(diagram);
        paragraph.replaceWith(wrapper);
    });

    // Render diagrams
    if (
        typeof mermaid !== "undefined" &&
        mermaidBlocks.length > 0
    ) {

        try {

            await mermaid.run({
                nodes: messageDiv.querySelectorAll(".mermaid")
            });

        } catch (error) {

            console.error("Mermaid rendering error:", error);

            messageDiv.querySelectorAll(".mermaid").forEach(element => {
                element.textContent =
                    "Unable to display this workflow diagram. Please try again.";
            });
        }
    }

    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// ======================================
// SEND MESSAGE TO BACKEND
// ======================================

async function sendMessage() {

    const message = userInput.value.trim();

    if (message === "" || sendButton.disabled) {
        return;
    }

    addMessage(message, "user");

    userInput.value = "";
    sendButton.disabled = true;

    const loadingMessage = addMessage(
        "Mozart AI is preparing your answer...",
        "bot"
    );

    try {

        const response = await fetch(
            "http://127.0.0.1:8001/chat",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    question: message
                })
            }
        );

        if (!response.ok) {
            throw new Error("Backend request failed.");
        }

        const data = await response.json();

        const answer = data.answer ||
            "I couldn't generate an answer.";

        await renderBotAnswer(loadingMessage, answer);

    } catch (error) {

        console.error("Chat error:", error);

        loadingMessage.textContent =
            "Unable to connect to Mozart AI. Please check whether the backend is running.";

    } finally {

        sendButton.disabled = false;
        userInput.focus();
    }
}

// ======================================
// EVENT LISTENERS
// ======================================

sendButton.addEventListener("click", sendMessage);

userInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        sendMessage();
    }

});

