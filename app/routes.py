from flask import Blueprint, current_app, jsonify, render_template

main = Blueprint("main", __name__)

# Presentation-only sample data for Day 1.
# Day 2 will move this into a repeatable seed/catalogue module.
FEATURED_MOVIES = [
    {
        "title": "The Last Horizon",
        "year": 2025,
        "genre": "SCI-FI · ADVENTURE",
        "rating": "8.7",
        "tag": "EDITOR'S PICK",
        "art": "poster-horizon",
    },
    {
        "title": "Velvet Shadows",
        "year": 2024,
        "genre": "THRILLER · MYSTERY",
        "rating": "8.3",
        "tag": "TRENDING",
        "art": "poster-velvet",
    },
    {
        "title": "Neon District",
        "year": 2025,
        "genre": "ACTION · CRIME",
        "rating": "8.1",
        "tag": "NEW ARRIVAL",
        "art": "poster-neon",
    },
    {
        "title": "A Quiet Tomorrow",
        "year": 2023,
        "genre": "DRAMA · ROMANCE",
        "rating": "7.9",
        "tag": "HIDDEN GEM",
        "art": "poster-tomorrow",
    },
]


@main.get("/")
def home():
    return render_template(
        "index.html",
        movies=FEATURED_MOVIES,
        app_env=current_app.config.get("APP_ENV", "development"),
    )


@main.get("/health")
def health():
    """Lightweight health endpoint for local checks and later orchestration."""
    return jsonify(
        status="ok",
        application="reelradar",
        environment=current_app.config.get("APP_ENV", "development"),
    ), 200
