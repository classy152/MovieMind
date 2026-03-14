import streamlit as st
import pickle
import requests
import os

# ---------------- POSTER FUNCTION ----------------
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=edf55ad0cb73a2bcb4701899148cf8c9&language=en-US"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        poster_path = data.get('poster_path')
        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path
        else:
            return "https://via.placeholder.com/500x750?text=No+Poster"
    except requests.exceptions.RequestException:
        return "https://via.placeholder.com/500x750?text=No+Poster"


# ---------------- SAFE DOWNLOAD FROM GOOGLE DRIVE ----------------
def download_file_from_google_drive(file_id, output):
    if os.path.exists(output):
        return

    import requests
    os.makedirs(os.path.dirname(output), exist_ok=True)

    URL = "https://drive.google.com/uc?export=download"
    session = requests.Session()
    response = session.get(URL, params={'id': file_id}, stream=True)

    with open(output, "wb") as f:
        for chunk in response.iter_content(32768):
            if chunk:
                f.write(chunk)


# ---------------- DOWNLOAD ONLY similarity.pkl ----------------
download_file_from_google_drive(
    "1wy4MkGxKn7nRln0Bj-3ikd4eTW2L0ijh",   # similarity.pkl Drive ID
    "artifacts/similarity.pkl"
)

# ---------------- LOAD FILES ----------------
movies = pickle.load(open("artifacts/movies_list.pkl", "rb"))
similarity = pickle.load(open("artifacts/similarity.pkl", "rb"))


# ---------------- RECOMMEND FUNCTION ----------------
def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distance = sorted(
        list(enumerate(similarity[index])),
        reverse=True,
        key=lambda x: x[1]
    )

    recommended_movies_name = []
    recommended_movies_poster = []

    for i in distance[1:6]:
        movie_id = movies.iloc[i[0]]['movie_id']
        poster = fetch_poster(movie_id)
        recommended_movies_name.append(movies.iloc[i[0]].title)
        recommended_movies_poster.append(poster)

    return recommended_movies_name, recommended_movies_poster


# ---------------- STREAMLIT UI ----------------
st.header("🎬 Movies Recommendation System Using Machine Learning")

movie_list = movies['title'].values
select_movie = st.selectbox(
    "Type or select a movie to get recommendation",
    movie_list
)

if st.button("Show recommendation"):
    names, posters = recommend(select_movie)

    col1, col2, col3, col4, col5 = st.columns(5)

    cols = [col1, col2, col3, col4, col5]

    for i in range(5):
        with cols[i]:
            st.text(names[i])
            st.image(posters[i])
