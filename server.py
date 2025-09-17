from flask import Flask, jsonify, request
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

CLIENT_ID = "h9q2m2qfs1l5j0l6bfidpq758xjnby"
OAUTH_TOKEN = "y8r21lyqcup9uqv0cazk9js0ubkb6o"

GAME_NAMES = ["Slots", "Casino", "Poker", "Roulette", "Blackjack"]

def get_game_ids_by_names(game_names):
    url = "https://api.twitch.tv/helix/games"
    headers = {"Client-ID": CLIENT_ID, "Authorization": f"Bearer {OAUTH_TOKEN}"}
    game_ids = []
    for name in game_names:
        params = {"name": name}
        try:
            response = requests.get(url, headers=headers, params=params, timeout=5)
            response.raise_for_status()
            data = response.json().get("data", [])
            if data:
                game_ids.append(data[0]["id"])
        except Exception as e:
            print(f"Помилка отримання game_id для {name}: {e}")
    return game_ids

def get_streams_by_games(game_ids, language=None, first=100, max_total=500):
    url = "https://api.twitch.tv/helix/streams"
    headers = {"Client-ID": CLIENT_ID, "Authorization": f"Bearer {OAUTH_TOKEN}"}
    all_streams = []
    for game_id in game_ids:
        cursor = None
        while len(all_streams) < max_total:
            params = {
                "game_id": game_id,
                "first": min(first, max_total - len(all_streams))
            }
            if language:
                params["language"] = language
            if cursor:
                params["after"] = cursor
            try:
                response = requests.get(url, headers=headers, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()
                streams = data.get("data", [])
                all_streams.extend(streams)
                cursor = data.get("pagination", {}).get("cursor")
                if not cursor or not streams:
                    break
            except Exception as e:
                return {"error": str(e)}
    return {"data": all_streams}

GAME_IDS = get_game_ids_by_names(GAME_NAMES)
print("Використовуються game_id:", GAME_IDS)

@app.route("/streams")
def streams():
    lang = request.args.get("lang")
    data = get_streams_by_games(GAME_IDS, language=lang, first=100, max_total=500)
    return jsonify(data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
