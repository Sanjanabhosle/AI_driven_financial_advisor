const conversationList = document.getElementById('conversation-list');
const responseDiv = document.getElementById('response');
const queryInput = document.getElementById('query');
let currentConversation = null;
const toggleConversationList = document.getElementById('toggle-conversation-list');
const sidebar = document.getElementById('sidebar');
const chatContainer = document.getElementById('chat-container');

// Load existing conversations from local storage
function loadConversations() {
    console.log("Loading conversations from local storage...");
    const conversations = JSON.parse(localStorage.getItem('conversations')) || {};
    conversationList.innerHTML = '';
    for (const name in conversations) {
        const li = document.createElement('li');
        li.textContent = name;
        li.onclick = () => loadConversation(name);
        
        const deleteButton = document.createElement('span');
        deleteButton.textContent = '🗑️';
        deleteButton.className = 'delete-button';
        deleteButton.onclick = (e) => {
            e.stopPropagation(); // Prevent loading the conversation
            deleteConversation(name);
        };

        li.appendChild(deleteButton);
        conversationList.appendChild(li);
    }
    console.log("Conversations loaded:", conversations);
}

// Save a new conversation
function saveConversation(name, conversation) {
    console.log(`Saving conversation: ${name}`);
    const conversations = JSON.parse(localStorage.getItem('conversations')) || {};
    conversations[name] = conversation;
    localStorage.setItem('conversations', JSON.stringify(conversations));
    loadConversations();
}

// Load a specific conversation
function loadConversation(name) {
    console.log(`Loading conversation: ${name}`);
    const conversations = JSON.parse(localStorage.getItem('conversations')) || {};
    const conversation = conversations[name] || [];
    currentConversation = name;

    responseDiv.innerHTML = ''; // Clear the previous responses
    conversation.forEach(msg => {
        const msgDiv = document.createElement('div');
        msgDiv.innerText = msg;
        responseDiv.appendChild(msgDiv);
    });
    
    responseDiv.scrollTop = responseDiv.scrollHeight; // Scroll to the bottom
    console.log("Current conversation loaded:", conversation);
}

// Delete a conversation
function deleteConversation(name) {
    console.log(`Deleting conversation: ${name}`);
    const conversations = JSON.parse(localStorage.getItem('conversations')) || {};
    delete conversations[name];
    localStorage.setItem('conversations', JSON.stringify(conversations));
    loadConversations();
}

// Handle new conversation creation
document.getElementById('new-conversation').onclick = function() {
    const name = document.getElementById('conversation-name').value.trim();
    if (name) {
        console.log(`Creating new conversation: ${name}`);
        saveConversation(name, []);
        document.getElementById('conversation-name').value = '';
    } else {
        alert("Please enter a valid conversation name.");
    }
};

// Handle submitting a query
document.getElementById('submit').onclick = function() {
    const query = queryInput.value.trim();
    if (!query) {
        alert("Please enter a question.");
        return;
    }

    console.log(`Submitting query: ${query}`);

    fetch('/ask', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ query })
    })
    .then(response => {
        console.log("Response received from server:", response);
        return response.json();
    })
    .then(data => {
        console.log("Response data:", data);
        
        // If there is no current conversation, create one with the query
        if (!currentConversation) {
            const newConversationName = `Conversation: ${query.slice(0, 20)}`; // Limit name length to 20 characters
            saveConversation(newConversationName, []); // Create the conversation
            currentConversation = newConversationName; // Set current conversation to the new one
        }

        const conversations = JSON.parse(localStorage.getItem('conversations')) || {};
        if (!conversations[currentConversation]) {
            conversations[currentConversation] = [];
        }
        
        // Add the new advice to the conversation
        conversations[currentConversation].push(data.advice);
        localStorage.setItem('conversations', JSON.stringify(conversations));

        // Display the new response
        const newResponse = document.createElement('div');
        newResponse.innerText = data.advice;
        responseDiv.appendChild(newResponse);
        responseDiv.scrollTop = responseDiv.scrollHeight; // Scroll to the bottom
        console.log("New response added to conversation:", data.advice);

        queryInput.value = ''; // Clear the input field
    })
    .catch(error => {
        console.error('Error:', error);
    });
};

// Load conversations on page load
loadConversations();

// Theme toggle button
const toggleThemeButton = document.getElementById('toggle-theme');
toggleThemeButton.addEventListener('click', () => {
    document.body.classList.toggle('dark');
    document.body.classList.toggle('light');
});

// Update the toggle functionality for the sidebar
function toggleSidebar() {
    sidebar.classList.toggle('hidden');
    document.body.classList.toggle('sidebar-hidden');

    const icon = toggleConversationList.querySelector('i');
    
    if (sidebar.classList.contains('hidden')) {
        icon.classList.remove('fa-bars');
        icon.classList.add('fa-times');
        chatContainer.style.marginLeft = '0';
        chatContainer.style.width = '100%';
    } else {
        icon.classList.remove('fa-times');
        icon.classList.add('fa-bars');
        chatContainer.style.marginLeft = '300px';
        chatContainer.style.width = 'calc(100% - 300px)';
    }
}

toggleConversationList.addEventListener('click', toggleSidebar);

// Handle resize events
function handleResize() {
    if (window.innerWidth <= 768) {
        sidebar.classList.add('hidden');
        document.body.classList.add('sidebar-hidden');
        chatContainer.style.marginLeft = '0';
        chatContainer.style.width = '100%';
    } else if (!sidebar.classList.contains('hidden')) {
        document.body.classList.remove('sidebar-hidden');
        chatContainer.style.marginLeft = '300px';
        chatContainer.style.width = 'calc(100% - 300px)';
    }
}

// Call handleResize on page load and window resize
window.addEventListener('load', () => {
    handleResize();
    loadConversations();
});
window.addEventListener('resize', handleResize);