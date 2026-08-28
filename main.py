from fastapi import FastAPI

app = FastAPI(
    title="Gameora API",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "app": "Gameora",
        "status": "online",
        "version": "1.0.0"
    }


@app.get("/api/games")
def get_games():
    return {
        "games": [
            {
                "id": 1,
                "name": "Free Fire",
                "active": True
            },
            {
                "id": 2,
                "name": "PUBG Mobile",
                "active": True
            },
            {
                "id": 3,
                "name": "Roblox",
                "active": True
            },
            {
                "id": 4,
                "name": "Fortnite",
                "active": True
            }
        ]
    }
