document.addEventListener('DOMContentLoaded', () => {
    const downloadButton = document.getElementById('download-button');
    const askButton = document.getElementById('ask-button');
    const questionInput = document.getElementById('question-input');
    const answerOutput = document.getElementById('answer-output');

    // Funktion för att hämta spelardata från backend
    async function fetchPlayerData() {
        try {
            // Använd en relativ sökväg för API-anropet
            const response = await fetch('/api/players');

            // Kontrollera om anropet lyckades
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const players = await response.json();

            // Visa ett meddelande med antalet spelare som har laddats
            answerOutput.textContent = `${players.length} players loaded successfully. Ready to analyze.`;

            return players;
        } catch (error) {
            // Visa ett felmeddelande om något går fel
            answerOutput.textContent = 'Failed to load player data. Please try again later.';
            console.error('Error fetching player data:', error);
        }
    }

    // Hämta spelardata när sidan laddas
    fetchPlayerData();

    // Event listener för "Fråga AI"-knappen
    askButton.addEventListener('click', async () => {
        const question = questionInput.value.trim();
        if (question) {
            answerOutput.textContent = 'Asking the AI...';
            try {
                const response = await fetch('/api/ask', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ question: question })
                });

                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
                }

                const data = await response.json();
                answerOutput.textContent = data.answer;

            } catch (error) {
                answerOutput.textContent = `Error: ${error.message}`;
                console.error('Error asking AI:', error);
            }
        } else {
            answerOutput.textContent = 'Please enter a question.';
        }
    });

    // Event listener för nedladdningsknappen
    downloadButton.addEventListener('click', () => {
        // Använd en relativ sökväg för att ladda ner filen
        window.location.href = '/api/download_csv';
    });
});
