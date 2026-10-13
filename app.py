'''
Author: Bappy Ahmed
Email: entbappy73@gmail.com
Date: 2021-Nov-15
Updated by: Malhar Nikam
'''

import pickle
import streamlit as st
import requests
import pandas as pd
import html

poster_data = pd.read_csv("data/posters.csv")
poster_lookup = dict(zip(poster_data["title"], poster_data["poster"]))

def fetch_poster(movie_title):
    poster_url = poster_lookup.get(movie_title)
    if isinstance(poster_url, str) and poster_url.startswith("https://"):
        return poster_url
    return None

  
def recommend(movie):
    """Recommends 5 similar movies based on the selected movie."""
    try:
        index = movies[movies['title'] == movie].index[0]
    except IndexError:
        st.error("Movie not found in the dataset. Please select another one.")
        return [], [], [], []
        
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
    
    recommended_movie_names = []
    recommended_movie_posters = []
    recommended_movie_years = []
    recommended_movie_ratings = []

    for i in distances[1:6]:
        # fetch the movie details
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movie_posters.append(fetch_poster(movies.iloc[i[0]].title)) 
        recommended_movie_names.append(movies.iloc[i[0]].title)
        recommended_movie_years.append(movies.iloc[i[0]].year)
        recommended_movie_ratings.append(movies.iloc[i[0]].vote_average)

    return recommended_movie_names, recommended_movie_posters, recommended_movie_years, recommended_movie_ratings


# -----------------------------------------------------------------------------
# STREAMLIT CONFIG & MOVIFY THEME (BLACK, CHARCOAL & BOLD RED)
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Movify - Movie Recommender System",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom Movify CSS inspired by Figma layout
# Color Scheme:
# - Background: Black & Dark Charcoal (#080808, #101010)
# - Accent: Bold Red (#E50914, #FF1E27)
# - Surfaces: Charcoal (#161616, #1A1A1A) with subtle red hover borders
# - Text: White (#FFFFFF) & Muted Gray (#A0A0A0, #757575)
movify_css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

/* Main app background and global font */
.stApp {
    background-color: #070707 !important;
    background-image: 
        radial-gradient(circle at 10% 10%, rgba(229, 9, 20, 0.08) 0%, transparent 45%),
        radial-gradient(circle at 90% 85%, rgba(229, 9, 20, 0.05) 0%, transparent 45%),
        linear-gradient(180deg, #101010 0%, #080808 100%) !important;
    color: #F0F0F0 !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
}

/* Header cleanup */
header[data-testid="stHeader"] {
    background: transparent !important;
}

.block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 3rem !important;
    max-width: 1300px !important;
}

/* Movify Navigation Bar */
.movify-navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 14px 24px;
    background: rgba(18, 18, 18, 0.85);
    border: 1px solid #262626;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border-radius: 16px;
    margin-bottom: 24px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5);
}

.movify-brand {
    display: flex;
    align-items: center;
    gap: 12px;
}

.movify-logo-box {
    width: 42px;
    height: 42px;
    border-radius: 10px;
    background: linear-gradient(135deg, rgba(229, 9, 20, 0.25) 0%, rgba(184, 29, 36, 0.1) 100%);
    border: 1.5px solid #E50914;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 0 14px rgba(229, 9, 20, 0.35);
}

.movify-title-text {
    font-size: 24px;
    font-weight: 800;
    letter-spacing: 1.5px;
    color: #FFFFFF;
    line-height: 1;
}

.movify-title-text span {
    color: #E50914;
}

.movify-badge {
    background: rgba(229, 9, 20, 0.15);
    border: 1px solid rgba(229, 9, 20, 0.4);
    color: #FF3B44;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    padding: 3px 8px;
    border-radius: 20px;
    text-transform: uppercase;
    margin-left: 6px;
}

.movify-stats-pills {
    display: flex;
    align-items: center;
    gap: 10px;
}

.movify-pill {
    background: #141414;
    border: 1px solid #262626;
    color: #A0A0A0;
    font-size: 12px;
    font-weight: 500;
    padding: 6px 14px;
    border-radius: 30px;
    display: flex;
    align-items: center;
    gap: 6px;
}

.movify-pill strong {
    color: #EAEAEA;
}

/* Hero Section */
.movify-hero {
    text-align: center;
    padding: 10px 0 26px 0;
}

.movify-hero h1 {
    font-size: 34px;
    font-weight: 800;
    color: #FFFFFF;
    margin: 0 0 8px 0;
    letter-spacing: -0.5px;
}

.movify-hero h1 .gradient-text {
    background: linear-gradient(90deg, #E50914 0%, #FF2E36 50%, #FF5A60 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.movify-hero p {
    font-size: 15px;
    color: #8E8E8E;
    margin: 0 auto;
    max-width: 650px;
}

/* Search Card Container */
.search-card-container {
    background: #141414;
    border: 1px solid #242424;
    border-radius: 16px;
    padding: 22px 24px;
    margin-bottom: 24px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
}

.search-title {
    font-size: 16px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 8px;
}

.search-subtitle {
    font-size: 13px;
    color: #888888;
    margin-bottom: 16px;
}

/* Streamlit Selectbox Customization */
div[data-baseweb="select"] {
    background-color: #181818 !important;
    border: 1.5px solid #2D2D2D !important;
    border-radius: 12px !important;
    color: #FFFFFF !important;
    transition: all 0.2s ease !important;
}

div[data-baseweb="select"]:hover, div[data-baseweb="select"]:focus-within {
    border-color: #E50914 !important;
    box-shadow: 0 0 14px rgba(229, 9, 20, 0.35) !important;
}

div[data-baseweb="select"] * {
    color: #FFFFFF !important;
    font-family: inherit !important;
}

div[data-baseweb="popover"] {
    background-color: #1A1A1A !important;
    border: 1px solid #333333 !important;
    border-radius: 12px !important;
    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.7) !important;
}

div[data-baseweb="popover"] ul {
    background-color: #1A1A1A !important;
}

div[data-baseweb="popover"] li {
    color: #E5E5E5 !important;
    transition: background-color 0.15s ease !important;
}

div[data-baseweb="popover"] li:hover {
    background-color: rgba(229, 9, 20, 0.2) !important;
    color: #FFFFFF !important;
}

/* Action Button (Bold Red) */
div.stButton > button {
    background: linear-gradient(135deg, #E50914 0%, #B81D24 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    font-size: 15px !important;
    border: 1px solid #FF1E27 !important;
    border-radius: 12px !important;
    padding: 13px 26px !important;
    letter-spacing: 0.5px !important;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 4px 18px rgba(229, 9, 20, 0.35) !important;
    width: 100% !important;
    cursor: pointer !important;
}

div.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(229, 9, 20, 0.55) !important;
    background: linear-gradient(135deg, #FF1E27 0%, #E50914 100%) !important;
    border-color: #FF4D55 !important;
    color: #FFFFFF !important;
}

div.stButton > button:active {
    transform: translateY(0px) !important;
}

/* Quick Pick Section */
.quick-picks-label {
    font-size: 12px;
    font-weight: 600;
    color: #888888;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 8px;
    margin-top: 14px;
}

/* Selected Movie Spotlight Card */
.spotlight-card {
    background: linear-gradient(135deg, #1A1A1A 0%, #121212 100%);
    border: 1px solid #331A1C;
    border-left: 4px solid #E50914;
    border-radius: 14px;
    padding: 16px 22px;
    margin-bottom: 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
}

.spotlight-info {
    display: flex;
    align-items: center;
    gap: 16px;
}

.spotlight-icon {
    width: 44px;
    height: 44px;
    border-radius: 10px;
    background: rgba(229, 9, 20, 0.15);
    border: 1px solid rgba(229, 9, 20, 0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
}

.spotlight-title {
    font-size: 18px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 2px;
}

.spotlight-meta {
    font-size: 13px;
    color: #9E9E9E;
}

.spotlight-meta strong {
    color: #E0E0E0;
}

.spotlight-status {
    background: rgba(229, 9, 20, 0.12);
    border: 1px solid rgba(229, 9, 20, 0.3);
    color: #FF4D55;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.5px;
    transition: all 0.3s ease;
}

.spotlight-status.completed {
    background: rgba(34, 197, 94, 0.12) !important;
    border: 1px solid rgba(34, 197, 94, 0.35) !important;
    color: #4ADE80 !important;
}

.spotlight-status.error {
    background: rgba(239, 68, 68, 0.12) !important;
    border: 1px solid rgba(239, 68, 68, 0.35) !important;
    color: #F87171 !important;
}

/* Recommendations Section Header */
.section-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
    padding-bottom: 10px;
    border-bottom: 1px solid #242424;
}

.section-title {
    font-size: 20px;
    font-weight: 700;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    gap: 10px;
}

.section-indicator {
    width: 4px;
    height: 20px;
    background: #E50914;
    border-radius: 2px;
    box-shadow: 0 0 10px #E50914;
}

/* Streamlit Native Image Styling for Poster Grid */
div[data-testid="stImage"] {
    margin-bottom: 0px !important;
    overflow: hidden !important;
    border-radius: 12px 12px 0 0 !important;
}

div[data-testid="stImage"] img {
    border-radius: 12px 12px 0 0 !important;
    width: 100% !important;
    height: 310px !important;
    object-fit: cover !important;
    border: 1.5px solid #262626 !important;
    border-bottom: none !important;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.5) !important;
    transition: transform 0.35s ease, border-color 0.35s ease !important;
    display: block !important;
}

div[data-testid="stImage"]:hover img {
    transform: scale(1.03) !important;
    border-color: #E50914 !important;
    box-shadow: 0 12px 28px rgba(229, 9, 20, 0.35) !important;
}

/* Movie Card Components (Charcoal with Subtle Red Hover) */
.movie-card {
    background: #161616;
    border: 1.5px solid #262626;
    border-radius: 14px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    height: 100%;
    transition: all 0.28s cubic-bezier(0.25, 0.8, 0.25, 1);
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.5);
    position: relative;
    margin-bottom: 15px;
}

.movie-card:hover {
    transform: translateY(-8px);
    border-color: #E50914;
    box-shadow: 0 16px 32px rgba(229, 9, 20, 0.28), 0 0 14px rgba(229, 9, 20, 0.15);
}

.poster-wrapper {
    position: relative;
    width: 100%;
    height: 310px;
    background: #0D0D0D;
    overflow: hidden;
    border-radius: 12px 12px 0 0;
}

.poster-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    transition: transform 0.4s ease;
}

.movie-card:hover .poster-img {
    transform: scale(1.05);
}

/* Safe Fallback for Missing Posters */
.poster-fallback {
    width: 100%;
    height: 310px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: linear-gradient(145deg, #131313 0%, #1D1D1D 100%);
    padding: 20px;
    text-align: center;
    border: 1.5px solid #262626;
    border-bottom: none;
    border-radius: 12px 12px 0 0;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.5);
}

.fallback-icon {
    font-size: 42px;
    margin-bottom: 8px;
    opacity: 0.85;
    filter: drop-shadow(0 2px 8px rgba(229, 9, 20, 0.3));
}

.fallback-text {
    font-size: 11px;
    font-weight: 700;
    color: #7A7A7A;
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* Floating Rating Badge */
.rating-badge {
    position: absolute;
    top: 10px;
    right: 10px;
    background: rgba(12, 12, 12, 0.9);
    border: 1px solid #FFB800;
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    color: #FFB800;
    font-weight: 700;
    font-size: 12px;
    padding: 3px 8px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    gap: 4px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.6);
    z-index: 2;
}

.card-content {
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #161616;
    border: 1.5px solid #262626;
    border-top: none;
    border-radius: 0 0 12px 12px;
    margin-bottom: 16px;
    min-height: 95px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.5);
}

.movie-title {
    font-size: 14px;
    font-weight: 700;
    color: #FFFFFF;
    margin: 0 0 10px 0;
    line-height: 1.35;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    min-height: 38px;
}

.card-meta-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: auto;
    padding-top: 10px;
    border-top: 1px solid #242424;
}

.year-tag {
    font-size: 12px;
    color: #8E8E8E;
    background: rgba(255, 255, 255, 0.05);
    padding: 3px 8px;
    border-radius: 6px;
    font-weight: 500;
}

.match-tag {
    font-size: 11px;
    color: #FF4D55;
    font-weight: 600;
    letter-spacing: 0.3px;
    display: flex;
    align-items: center;
    gap: 3px;
}

/* Footer Section */
.movify-footer {
    text-align: center;
    padding: 36px 0 16px 0;
    margin-top: 40px;
    border-top: 1px solid #222222;
    color: #6E6E6E;
    font-size: 13px;
}

.footer-tags {
    display: flex;
    justify-content: center;
    gap: 12px;
    margin-bottom: 12px;
    flex-wrap: wrap;
}

.footer-tag {
    background: #141414;
    border: 1px solid #262626;
    color: #8A8A8A;
    font-size: 11px;
    padding: 3px 10px;
    border-radius: 12px;
}
</style>
"""
st.markdown(movify_css, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# LOAD MODEL DATA ARTIFACTS
# -----------------------------------------------------------------------------
try:
    movies_dict = pickle.load(open('artifacts/movie_dict.pkl', 'rb'))
    movies = pd.DataFrame(movies_dict)
    similarity = pickle.load(open('artifacts/similarity.pkl', 'rb'))
except FileNotFoundError:
    st.error("Model files not found. Please run the data processing notebook first.")
    st.stop()


# -----------------------------------------------------------------------------
# APP HEADER & NAVIGATION (MOVIFY BRANDED)
# -----------------------------------------------------------------------------
header_html = """
<div class="movify-navbar">
    <div class="movify-brand">
        <div class="movify-logo-box">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M4 6L8 16L12 8L16 16L20 6" stroke="#E50914" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
                <path d="M12 12V20" stroke="#E50914" stroke-width="2.6" stroke-linecap="round"/>
            </svg>
        </div>
        <div>
            <span class="movify-title-text">MOVI<span>FY</span></span>
            <span class="movify-badge">AI Recommender</span>
        </div>
    </div>
    <div class="movify-stats-pills">
        <div class="movify-pill">🎬 <strong>4,800+</strong> Movies Indexed</div>
        <div class="movify-pill">⚡ <strong>Cosine Similarity</strong> Engine</div>
        <div class="movify-pill">🍿 <strong>TMDB</strong> Metadata</div>
    </div>
</div>

<div class="movify-hero">
    <h1>Find Your Next <span class="gradient-text">Favorite Movie</span></h1>
    <p>Select any title to explore 5 machine learning recommendations matching plot, themes, and crew.</p>
</div>
"""
st.markdown(header_html, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# MOVIE SEARCH & SELECTION COMPONENT
# -----------------------------------------------------------------------------
movie_list = movies['title'].values

# Track selected movie in session state for quick shortcuts
if 'selected_movie' not in st.session_state:
    st.session_state.selected_movie = "Avatar"

st.markdown("""
<div class="search-card-container">
    <div class="search-title">🔍 Movie Discovery Console</div>
    <div class="search-subtitle">Search or pick a title from the catalog to find similar recommendations:</div>
</div>
""", unsafe_allow_html=True)

search_col, btn_col = st.columns([3.8, 1.2])

with search_col:
    try:
        current_index = list(movie_list).index(st.session_state.selected_movie)
    except (ValueError, IndexError):
        current_index = 0

    selected_movie = st.selectbox(
        "Choose a movie title",
        options=movie_list,
        index=current_index,
        label_visibility="collapsed",
        key="movie_dropdown"
    )

with btn_col:
    recommend_button = st.button('✨ Show Recommendations', key="btn_recommend")

# Quick selection chips
st.markdown('<div class="quick-picks-label">⚡ Popular Quick Picks to Try:</div>', unsafe_allow_html=True)
chip_cols = st.columns(5)
quick_picks = ["Avatar", "The Dark Knight", "Inception", "Interstellar", "Titanic"]

for col, qp in zip(chip_cols, quick_picks):
    with col:
        if st.button(f"🎬 {qp}", key=f"chip_{qp}"):
            st.session_state.selected_movie = qp
            st.rerun()

# Update session state if dropdown selection changes or button is clicked
if selected_movie != st.session_state.selected_movie:
    st.session_state.selected_movie = selected_movie

if recommend_button:
    st.session_state.selected_movie = selected_movie


# -----------------------------------------------------------------------------
# SELECTED MOVIE SPOTLIGHT & RECOMMENDATIONS
# -----------------------------------------------------------------------------
target_movie = st.session_state.selected_movie
selected_row = movies[movies['title'] == target_movie]
selected_year = "N/A"
selected_rating = "N/A"
if not selected_row.empty:
    yr = selected_row.iloc[0].get('year')
    if pd.notna(yr):
        selected_year = str(int(yr))
    rtg = selected_row.iloc[0].get('vote_average')
    if pd.notna(rtg):
        selected_rating = f"{rtg:.1f}"

# Dynamic spotlight placeholder to manage analyzing vs completed state
spotlight_placeholder = st.empty()

def render_spotlight(movie_title, year, rating, status_text, status_class=""):
    cls_attr = f"spotlight-status {status_class}".strip()
    return (
        f'<div class="spotlight-card">\n'
        f'    <div class="spotlight-info">\n'
        f'        <div class="spotlight-icon">🎯</div>\n'
        f'        <div>\n'
        f'            <div class="spotlight-title">{html.escape(movie_title)}</div>\n'
        f'            <div class="spotlight-meta">Release Year: <strong>{year}</strong> &nbsp;•&nbsp; Rating: <strong>⭐ {rating} / 10</strong></div>\n'
        f'        </div>\n'
        f'    </div>\n'
        f'    <div class="{cls_attr}">{status_text}</div>\n'
        f'</div>\n'
        f'<div class="section-header">\n'
        f'    <div class="section-title">\n'
        f'        <div class="section-indicator"></div>\n'
        f'        Recommended Movies For You\n'
        f'    </div>\n'
        f'    <div style="font-size: 13px; color: #888888;">Top 5 Nearest Neighbors</div>\n'
        f'</div>'
    )

# Initially show analyzing state
spotlight_placeholder.markdown(
    render_spotlight(target_movie, selected_year, selected_rating, "● Analyzing Content Similarity", ""),
    unsafe_allow_html=True
)

# Run recommendation engine using the preserved recommend() function
recommended_movie_names, recommended_movie_posters, recommended_movie_years, recommended_movie_ratings = [], [], [], []
try:
    with st.spinner("Analyzing recommendations..."):
        recommended_movie_names, recommended_movie_posters, recommended_movie_years, recommended_movie_ratings = recommend(target_movie)

    if recommended_movie_names:
        # Complete the analyzing state
        spotlight_placeholder.markdown(
            render_spotlight(target_movie, selected_year, selected_rating, "● Analysis Complete", "completed"),
            unsafe_allow_html=True
        )
    else:
        spotlight_placeholder.markdown(
            render_spotlight(target_movie, selected_year, selected_rating, "● Movie Not Found", "error"),
            unsafe_allow_html=True
        )
except Exception as e:
    spotlight_placeholder.markdown(
        render_spotlight(target_movie, selected_year, selected_rating, "● Analysis Error", "error"),
        unsafe_allow_html=True
    )
    st.error(f"Error finding recommendations: {e}")

# Render 5 Recommendation Cards
if recommended_movie_names:
    cols = st.columns(5)

    for i, col in enumerate(cols):
        with col:
            name = recommended_movie_names[i]
            poster = recommended_movie_posters[i]
            year = recommended_movie_years[i]
            rating = recommended_movie_ratings[i]

            year_str = f"{int(year)}" if pd.notna(year) else "N/A"
            rating_str = f"{rating:.1f}" if pd.notna(rating) else "N/A"
            escaped_name = html.escape(name)

            # Use Streamlit's st.image() to display valid poster image URLs
            if poster:
                st.image(poster, use_container_width=True)
            else:
                st.markdown(
                    '<div class="poster-fallback"><div class="fallback-icon">🎬</div><div class="fallback-text">Poster Unavailable</div></div>',
                    unsafe_allow_html=True
                )

            # Render movie card details beneath the poster
            card_info_html = (
                f'<div class="card-content">\n'
                f'    <div class="movie-title" title="{escaped_name}">{escaped_name}</div>\n'
                f'    <div class="card-meta-row">\n'
                f'        <span class="year-tag">📅 {year_str}</span>\n'
                f'        <span class="match-tag">⭐ {rating_str} / 10</span>\n'
                f'    </div>\n'
                f'</div>'
            )
            st.markdown(card_info_html, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# PROJECT FOOTER
# -----------------------------------------------------------------------------
footer_html = """
<div class="movify-footer">
    <div class="footer-tags">
        <span class="footer-tag">Python 3.10+</span>
        <span class="footer-tag">Streamlit UI</span>
        <span class="footer-tag">Scikit-Learn Cosine Similarity</span>
        <span class="footer-tag">TMDB 5000 Movies Dataset</span>
        <span class="footer-tag">Movify Design Reference</span>
    </div>
    <div>Movify Movie Recommender System • College Project Demonstration</div>
</div>
"""
st.markdown(footer_html, unsafe_allow_html=True)


