notes = []

let lockUI = () => null
let unlockUI = () => null
let renderCards = () => null

async function sendNotesCommand(query) {

    const res = await fetch("/tool/notes", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query }),
    });
    const data = await res.json();


    return data?.notes

}





const send = async (input) => {
    try {
        lockUI()
        console.log(notes)
        notes = await sendNotesCommand(`user command: ${input}\nnotes in ui: ${JSON.stringify(notes.map(({id, title})=>({id, title})))}`)

    } catch (error) {
        console.log(error)
    } finally {
        unlockUI()
        renderCards(notes)
    }
}

document.addEventListener("DOMContentLoaded", async () => {

    const notesGrid = document.getElementById('notes-grid');
    const agentInput = document.getElementById('agent-input');
    const sendBtn = document.getElementById('send-btn');

    // Send on Enter key
    agentInput.addEventListener('keydown', e => {
        if (e.key === 'Enter') {
            const text = agentInput.value.trim();
            if (!text) return;
            send(text)
        }
    });

    // Send on button click
    sendBtn.addEventListener('click', () => {
        const text = agentInput.value.trim();
        if (!text) return;
        send(text)
    });

    lockUI = () => {

        // Lock input
        agentInput.disabled = true;
        sendBtn.disabled = true;

    }

    unlockUI = () => {
        agentInput.disabled = false;
        sendBtn.disabled = false;
        agentInput.value = '';
        agentInput.focus();
    }


    // Render cards
    renderCards = (notes) => {
        notesGrid.innerHTML = ''; // clear old cards
        notes.slice(0, 5).forEach(note => {
            const card = document.createElement('div');
            card.className = 'bg-white shadow-md rounded p-4 flex flex-col';
            card.innerHTML = `
                <h2 class="font-bold text-lg mb-2">${note.title}</h2>
                <p class="text-gray-700">${note.content}</p>
             `;
            notesGrid.appendChild(card);
        });
    }

    await send("get me all notes")

});



console.log("ASDASDAS")

