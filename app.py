import os
import pandas as pd
import openai
from flask import Flask, jsonify, request

# Skapa Flask-applikationen
app = Flask(__name__)

# Läs in spelardata från CSV-filen
try:
    df = pd.read_csv('backend/data/players_raw.csv')
except FileNotFoundError:
    df = pd.DataFrame()

# Konfigurera OpenAI API-nyckel
# Notera: Förutsätter att OPENAI_API_KEY är satt som en miljövariabel
openai.api_key = os.getenv("OPENAI_API_KEY")

# API-endpoint för att hämta all spelardata
@app.route('/api/players', methods=['GET'])
def get_players():
    if not df.empty:
        # Konvertera DataFrame till en lista med dictionaries
        players_data = df.to_dict(orient='records')
        return jsonify(players_data)
    else:
        # Returnera ett felmeddelande om datan inte kunde läsas in
        return jsonify({"error": "Player data could not be loaded."}), 500

# API-endpoint för att ladda ner spelardata som en CSV-fil
@app.route('/api/download_csv', methods=['GET'])
def download_csv():
    if not df.empty:
        # Skapa en CSV-sträng från DataFrame
        csv_data = df.to_csv(index=False)

        # Skicka CSV-datan som en fil för nedladdning
        return csv_data, 200, {
            'Content-Type': 'text/csv',
            'Content-Disposition': 'attachment; filename=players.csv'
        }
    else:
        # Returnera ett felmeddelande om datan inte är tillgänglig
        return jsonify({"error": "Player data could not be loaded."}), 500

# API-endpoint för att ställa frågor till AI-modellen
@app.route('/api/ask', methods=['POST'])
def ask_ai():
    if not openai.api_key:
        return jsonify({"error": "OpenAI API key is not configured."}), 500

    data = request.get_json()
    question = data.get('question')

    if not question:
        return jsonify({"error": "No question provided."}), 400

    try:
        # Skapa en kontext med spelardata för att ge AI:n bättre information
        # Vi använder en mindre del av datan för att hålla nere kostnaden
        player_data_sample = df.head().to_string()

        prompt = f"""
        You are an expert Fantasy Premier League analyst. Based on the following data sample and your general knowledge, answer the user's question.

        Data Sample:
        {player_data_sample}

        Question: {question}
        """

        response = openai.Completion.create(
            engine="text-davinci-003",
            prompt=prompt,
            max_tokens=150
        )

        answer = response.choices[0].text.strip()
        return jsonify({"answer": answer})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# En enkel test-route för att se om backend fungerar
@app.route('/test', methods=['GET'])
def test():
    return "Hello World! Backend fungerar korrekt"

# Kör applikationen (endast för lokal utveckling, inte i produktionsmiljö)
if __name__ == '__main__':
    app.run(debug=True)
