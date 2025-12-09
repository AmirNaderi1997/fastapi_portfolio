from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import httpx
import requests

app = FastAPI()

# ---------- NASA APOD CONFIG ----------
NASA_API_URL = "https://api.nasa.gov/planetary/apod"
# Get a free API key from https://api.nasa.gov and put it here:
NASA_API_KEY = 'yJJl7B3AhpfJbldcrtBvnvW9ZdAgHQtw67MK72cL'  # ⬅️ replace with your own key for real usage
# -------------------------------------
FEATURED_PROJECTS = [
    {"title": "Github AI chatbot", "description": "This is simple Ai chatbot which serve on Github", "link": "http://amirnaderi1997.github.io/github-ai-chatbot/"},
    {"title":  "WikiPedia", "description": "This is a search Tool for Wikipedia", "link": "http://amirnaderi1997.github.io/wikipedia"},
    {"title": "Weather prediction", "description": "This is simple Tool to show condition of weather", "link": "http://amirnaderi1997.github.io/weather"},
    {"title": "Movie suggestion", "description": "This is simple Tool to suggest movies which you want to watch", "link": "http://amirnaderi1997.github.io/imdb"},
]

# Mount static files (CSS, JS, images)
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


# ---------- PORTFOLIO DATA ----------
PROFILE = {
    "name": "Amirhossein Naderi",
    "tagline": "Code · Systems · Networks",
    "bio": (
        "I build things that run, scale, and stay alive."
        "My main tools are Python (Django, Flask, web scraping) and modern JavaScript (React, Node.js, and clean front-end work)."
        "I enjoy connecting pieces together—databases, APIs, servers—and making them behave like one coherent system."
        "I also spend a lot of time on the Unix side of the world: automating tasks with Bash, setting up monitoring, and keeping servers healthy."
        "Networking isn’t a mystery to me either; I understand how data travels through layers, packets, and protocols."
        "I’ve explored blockchain development, from understanding how distributed networks operate to writing Solidity smart contracts."
    ),
    "location": "Isfahan/ IRAN",
    "links": {
        "github": "https://github.com/amirnaderi1997",
    },
}

SKILLS = [
    "Python development — Django, Flask, automation & web scraping",
    "JavaScript ecosystem — React, Node.js, clean HTML/CSS/JS",
    "Backend architecture & API design",
    "Unix/Linux system administration — automation with Bash scripting",
    "Networking fundamentals — OSI layers, transport-layer protocols, and application protocols (HTTP/HTTPS/FTP)",
    "Blockchain fundamentals — understanding distributed networks & writing Solidity smart contracts",
]


# -------------------------------------


# ---------- NASA APOD HELPER ----------
async def get_nasa_apod():
    """Fetch NASA Astronomy Picture of the Day as a dict, or None on error."""
    params = {"api_key": NASA_API_KEY}
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(NASA_API_URL, params=params)
            resp.raise_for_status()
            data = resp.json()

        return {
            "title": data.get("title", "Astronomy Picture of the Day"),
            "date": data.get("date"),
            "explanation": data.get("explanation"),
            "url": data.get("url"),
            "media_type": data.get("media_type", "image"),
        }
    except Exception as e:
        print("Error fetching NASA APOD:", e)
        return None
# -------------------------------------


# ---------- CONTENT AGGREGATOR HELPER ----------
async def fetch_content_items():
    """
    Fetch some tech/dev articles from public APIs.
    Returns a list of dicts: {title, url, source, description}
    """
    items = []

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # 1) Dev.to articles tagged 'python'
            devto_resp = await client.get(
                "https://dev.to/api/articles",
                params={"tag": "python", "per_page": 5},
            )
            if devto_resp.status_code == 200:
                for art in devto_resp.json()[:5]:
                    items.append(
                        {
                            "title": art.get("title"),
                            "url": art.get("url"),
                            "source": "dev.to",
                            "description": art.get("description") or "",
                        }
                    )

            # 2) Hacker News via Algolia API (search 'python')
            hn_resp = await client.get(
                "https://hn.algolia.com/api/v1/search",
                params={"query": "python", "hitsPerPage": 5},
            )
            if hn_resp.status_code == 200:
                for hit in hn_resp.json().get("hits", [])[:5]:
                    items.append(
                        {
                            "title": hit.get("title"),
                            "url": hit.get("url")
                            or f"https://news.ycombinator.com/item?id={hit.get('objectID')}",
                            "source": "Hacker News",
                            "description": "",
                        }
                    )

    except Exception as e:
        print("Error fetching content items:", e)

    return items
# -----------------------------------------------


# ---------- ROUTES ----------
@app.get("/", response_class=HTMLResponse, name="home")
async def home(request: Request):
    context = {
        "request": request,
        "profile": PROFILE,
        "skills": SKILLS,
    }
    return templates.TemplateResponse("index.html", context)


@app.get("/projects")
async def projects(request: Request):
    # Get NASA daily picture
    nasa_response = requests.get(NASA_API_URL, params={"api_key": NASA_API_KEY})
    nasa_data = nasa_response.json()

    # Get Content Aggregator Data (example from a random API or static list)
    content_aggregator = [
        {"title": "Breaking News: Latest World Events", "url": "https://www.bbc.com/news/world",
         "description": "Stay updated with the latest world news from BBC."},
        {"title": "Technology News: Latest Innovations", "url": "https://www.cnn.com/business/tech",
         "description": "Read the latest technology news on CNN."},
        {"title": "Science News: New Discoveries", "url": "https://www.nature.com/news",
         "description": "Explore the latest scientific discoveries and research from Nature."},
        {"title": "Health News: The Impact of New Diets", "url": "https://www.webmd.com/diet",
         "description": "Health tips and the latest news on diets from WebMD."},
        {"title": "Economy News: Global Market Trends", "url": "https://www.reuters.com/markets",
         "description": "Stay informed about the global economy and market trends from Reuters."}
    ]

    # Return the projects page with the NASA image and aggregator data
    return templates.TemplateResponse("projects.html", {
        "request": request,
        "nasa_image": nasa_data.get("url"),
        "nasa_title": nasa_data.get("title"),
        "nasa_explanation": nasa_data.get("explanation"),
        "content_aggregator": content_aggregator,
        "featured_projects": FEATURED_PROJECTS,
    })




@app.get("/contact", response_class=HTMLResponse, name="contact")
async def contact(request: Request, sent: bool = False):
    context = {
        "request": request,
        "profile": PROFILE,
        "sent": sent,
    }
    return templates.TemplateResponse("contact.html", context)


@app.post("/contact", response_class=HTMLResponse, name="contact_submit")
async def contact_submit(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    message: str = Form(...),
):
    # Here you would typically send an email or store in a database.
    print("Contact form submitted:")
    print(f"Name: {name}")
    print(f"Email: {email}")
    print(f"Message: {message}")

    url = request.url_for("contact")
    url_with_param = f"{url}?sent=true"
    return RedirectResponse(url=url_with_param, status_code=303)
# -----------------------------


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
