from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
from pathlib import Path

# Add local imports path
sys.path.append(str(Path(__file__).parent))

try:
    from agricultural_advisor_bot import AgriculturalAdvisorBot
except ImportError as e:
    print(f"Error importing bot: {e}")

app = Flask(__name__)
CORS(app)

# Global bot instance
bot = None

@app.route('/api/start-bot', methods=['POST'])
def start_bot():
    global bot
    try:
        bot = AgriculturalAdvisorBot()
        bot.user_city = "Kanpur"
        bot.user_crop = "Wheat"
        bot.user_language = "English"
        bot.is_initialized = True
        return jsonify({"success": True, "message": "Bot started successfully"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/chat', methods=['POST'])
def chat():
    global bot
    try:
        if not bot:
            return jsonify({"success": False, "error": "Bot not initialized"})
        
        data = request.json
        query = data.get('message', '')
        
        response = bot.process_query(query)
        
        # Handle setup fallback
        if "Setup Required" in response or "complete the initial setup" in response:
            query_lower = query.lower()
            cities = ["mumbai", "delhi", "kanpur", "lucknow", "pune", "indore"]
            crops = ["wheat", "rice", "maize", "sugarcane", "cotton"]
            for city in cities:
                if city in query_lower:
                    bot.user_city = city.title()
            for crop in crops:
                if crop in query_lower:
                    bot.user_crop = crop.title()
            bot.is_initialized = True
            response = bot.process_query(query)
        
        return jsonify({"success": True, "response": response})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)