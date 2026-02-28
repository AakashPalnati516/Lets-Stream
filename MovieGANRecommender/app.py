from flask import Flask, render_template, request
import requests

app = Flask(__name__)

API_KEY = "4a63731a8bc0d6b01d07ab6b9523baec"


# --------------------------------
# SAFE REQUEST
# --------------------------------
def safe_request(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except:
        return {}


# --------------------------------
# FETCH MOVIES
# --------------------------------
def fetch_movies(endpoint):
    url = f"https://api.themoviedb.org/3/movie/{endpoint}?api_key={API_KEY}"
    data = safe_request(url)
    return data.get("results", [])


# --------------------------------
# SEARCH FUNCTION
# --------------------------------
def search_tmdb(query, category):

    results = []

    # MOVIE SEARCH
    if category == "movie":
        url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={query}"
        data = safe_request(url)
        results = data.get("results", [])

    # ACTOR SEARCH
    elif category == "actor":
        person_url = f"https://api.themoviedb.org/3/search/person?api_key={API_KEY}&query={query}"
        people = safe_request(person_url).get("results", [])

        for person in people:
            if person.get("known_for_department") == "Acting":
                person_id = person["id"]
                credits_url = f"https://api.themoviedb.org/3/person/{person_id}/movie_credits?api_key={API_KEY}"
                credits = safe_request(credits_url)
                results.extend(credits.get("cast", []))

    # DIRECTOR SEARCH
    elif category == "director":
        person_url = f"https://api.themoviedb.org/3/search/person?api_key={API_KEY}&query={query}"
        people = safe_request(person_url).get("results", [])

        for person in people:
            if person.get("known_for_department") == "Directing":
                person_id = person["id"]
                credits_url = f"https://api.themoviedb.org/3/person/{person_id}/movie_credits?api_key={API_KEY}"
                credits = safe_request(credits_url)

                for movie in credits.get("crew", []):
                    if movie.get("job") == "Director":
                        results.append(movie)

    return results


# --------------------------------
# HOME
# --------------------------------
@app.route("/")
def home():
    trending = fetch_movies("popular")
    top_rated = fetch_movies("top_rated")

    hero = trending[0] if trending else None

    return render_template(
        "home.html",
        trending=trending,
        top_rated=top_rated,
        hero=hero
    )


# --------------------------------
# SEARCH ROUTE
# --------------------------------
@app.route("/search")
def search():
    query = request.args.get("query")
    category = request.args.get("category")

    results = search_tmdb(query, category)

    hero = results[0] if results else None

    return render_template(
        "home.html",
        trending=results,
        top_rated=[],
        hero=hero
    )


# --------------------------------
# MOVIE PAGE
# --------------------------------
@app.route("/movie/<int:movie_id>")
def movie_page(movie_id):

    details_url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"
    movie = safe_request(details_url)

    rec_url = f"https://api.themoviedb.org/3/movie/{movie_id}/recommendations?api_key={API_KEY}"
    rec_data = safe_request(rec_url)
    recommendations = rec_data.get("results", [])

    return render_template(
        "movie.html",
        movie=movie,
        recommendations=recommendations
    )


if __name__ == "__main__":
    app.run(debug=True)