function toggleChat() {
    const chatDialog = document.getElementById('chatDialog');
    chatDialog.style.display = chatDialog.style.display === 'none' || chatDialog.style.display === ''
        ? 'block' : 'none';
}

function sendMessage() {
    const chatInput = document.getElementById('chatInput');
    const chatMessages = document.querySelector('.chat-dialog-body');

    // Fetch user data from the Django backend
    fetch('/get_user_data/')
        .then(response => response.json())
        .then(data => {
            const userName = data.username;
            const userBalance = data.current_balance;

            if (chatInput.value.trim() !== "") {
                // Add user's message
                const userMessage = document.createElement('p');
                userMessage.textContent = userName + ": " + chatInput.value;
                chatMessages.appendChild(userMessage);

                // Simulate chatbot response after a delay
                setTimeout(() => {
                    const botMessage = document.createElement('p');
                    botMessage.textContent = "Chatbot: " + getBotResponse(userName, userBalance);
                    chatMessages.appendChild(botMessage);

                    // Scroll to the bottom of the chat
                    chatMessages.scrollTop = chatMessages.scrollHeight;
                }, 1000);  // Simulate delay (e.g., 1 second)

                // Clear the input field
                chatInput.value = '';
            }
        })
        .catch(error => console.error('Error fetching user data:', error));
}

// Function to generate dynamic chatbot response based on user's data
function getBotResponse(userName, userBalance) {
    // Personalized response based on user's balance or other info
    if (userBalance >= 10000) {
        return `Hi ${userName}, your balance is healthy! How can I assist you with your banking today?`;
    } else if (userBalance < 10000 && userBalance >= 5000) {
        return `Hi ${userName}, your balance is a bit low. Can I help you with transferring funds or reviewing your account?`;
    } else if (userBalance < 5000) {
        return `Hi ${userName}, your balance is quite low. Would you like assistance with a loan or fixed deposit?`;
    } else {
        return `Hi ${userName}, how can I assist you today?`;
    }
}

// Enable "Enter" key to send message (without adding a new line)
document.getElementById('chatInput').addEventListener('keydown', function(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();  // Prevents a new line from being added on Enter key
        sendMessage();
    }
});
