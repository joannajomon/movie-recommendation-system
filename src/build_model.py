"""
Model Building Pipeline for Movie Recommender System.
Constructs improved content-based movie recommendation model with:
1. Contiguous index alignment (preventing index mismatch and IndexError for tail movies)
2. Cleaned and weighted feature tags (genres x4, keywords x3, director x1, cast x1, overview x1)
3. Noise keyword filtering (removing duringcreditsstinger, 3d, etc.)
4. Proper stopword removal applied BEFORE stemming to prevent stemmed pronoun leakage
   ('hi' <- 'his', 'ha' <- 'has' are stop words that survive stemming without pre-filtering)
5. Sublinear TF-IDF vectorization with cosine similarity for genre/keyword-dominated matching
"""

import ast
import os
import pickle
import re
import pandas as pd
from nltk.stem import PorterStemmer
from sklearn.feature_extraction import text as sklearn_text
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Meta-tags and noisy keywords that pollute similarity across unrelated movies
GENERIC_KEYWORDS = {
    'duringcreditsstinger', 'aftercreditsstinger', 'duringcreditssting', 'aftercreditssting',
    '3d', 'sequel', 'based on novel', 'woman director', 'independent film'
}


def convert(text_val):
    """Extract name list from TMDB JSON string column."""
    try:
        return [i['name'] for i in ast.literal_eval(text_val)]
    except (ValueError, SyntaxError):
        return []


def convert_cast(text_val, limit=3):
    """Extract top N cast names from TMDB JSON string column."""
    try:
        return [i['name'] for i in ast.literal_eval(text_val)[:limit]]
    except (ValueError, SyntaxError):
        return []


def fetch_director(text_val):
    """Extract director name from TMDB crew JSON string column."""
    try:
        for i in ast.literal_eval(text_val):
            if i.get('job') == 'Director':
                return [i['name']]
    except (ValueError, SyntaxError):
        pass
    return []


def clean_entities(lst, is_keyword=False):
    """Lowercase and collapse spaces in entity names so multi-word names become single tokens.

    E.g. 'Science Fiction' -> 'sciencefiction', 'Tom Hanks' -> 'tomhanks'.
    Generic/noisy keywords are optionally filtered.
    """
    res = []
    for item in lst:
        cleaned = item.lower().strip()
        if is_keyword and cleaned in GENERIC_KEYWORDS:
            continue
        res.append(cleaned.replace(" ", ""))
    return res


def clean_overview_text(overview_str, stemmer):
    """Tokenize, filter stopwords, and stem overview words.

    Stopwords are removed BEFORE stemming to prevent pronouns like 'his'
    (a stop word) from producing 'hi' after stemming. Without pre-filtering,
    'hi' accumulates across 4000+ films as the #1 most-frequent feature,
    creating spurious similarity between completely unrelated movies.
    """
    if not isinstance(overview_str, str):
        return []
    # Extract alpha tokens of length >= 3
    words = re.findall(r'\b[a-zA-Z]{3,}\b', overview_str.lower())
    # Remove sklearn English stop words before stemming
    words = [w for w in words if w not in sklearn_text.ENGLISH_STOP_WORDS]
    return [stemmer.stem(w) for w in words]


def build_tags(row, g_w=4, k_w=3, d_w=1, c_w=1, o_w=1):
    """Construct weighted tag string from all feature sources.

    Weights (empirically validated across 18 representative test titles):
      - Genres    x4 : highest priority so films cluster tightly by genre
      - Keywords  x3 : plot themes and descriptors for content matching
      - Director  x1 : light signal; avoids director monopolising similarity
      - Cast      x1 : light signal; shared actors should not override genre
      - Overview  x1 : raw narrative context after stopword removal and stemming
    """
    g = " ".join(row['genres_clean'] * g_w)
    k = " ".join(row['keywords_clean'] * k_w)
    d = " ".join(row['crew_clean'] * d_w)
    c = " ".join(row['cast_clean'] * c_w)
    o = " ".join(row['overview_clean'] * o_w)
    return f"{g} {k} {d} {c} {o}".strip()


def train_and_save_model(
    movies_path='data/tmdb_5000_movies.csv',
    credits_path='data/tmdb_5000_credits.csv',
    artifacts_dir='artifacts'
):
    """Build the improved recommendation model and persist artifacts.

    Artifacts saved:
      - movie_dict.pkl : dict representation of new_df
                         (columns: movie_id, title, tags, year, vote_average)
      - similarity.pkl : (N x N) float64 cosine-similarity matrix
                         aligned to new_df row order (0-based contiguous)
    """
    print("Loading raw datasets...")
    movies_raw = pd.read_csv(movies_path)
    credits_raw = pd.read_csv(credits_path)

    print("Merging datasets on title...")
    movies = movies_raw.merge(credits_raw, on='title')
    movies = movies[['movie_id', 'title', 'overview', 'genres', 'keywords',
                     'cast', 'crew', 'release_date', 'vote_average']]

    print("Handling missing data and extracting release year...")
    movies.dropna(subset=['overview', 'release_date', 'genres', 'keywords', 'cast', 'crew'],
                  inplace=True)
    movies['year'] = pd.to_datetime(movies['release_date'], errors='coerce').dt.year
    movies.dropna(subset=['year'], inplace=True)
    movies['year'] = movies['year'].astype(int)

    # CRITICAL: Reset to 0-based contiguous index so similarity[i] correctly maps to movies.iloc[i].
    # The original pipeline preserved the raw merge index (with gaps at dropped rows), causing
    # similarity[index_label] to raise IndexError for movies with labels >= 4805.
    movies.reset_index(drop=True, inplace=True)
    print(f"Total valid movies after cleaning: {len(movies)}")

    print("Parsing metadata fields...")
    movies['genres'] = movies['genres'].apply(convert)
    movies['keywords'] = movies['keywords'].apply(convert)
    movies['cast'] = movies['cast'].apply(lambda x: convert_cast(x, limit=3))
    movies['crew'] = movies['crew'].apply(fetch_director)

    print("Cleaning and tokenizing entities...")
    movies['genres_clean'] = movies['genres'].apply(clean_entities)
    movies['keywords_clean'] = movies['keywords'].apply(
        lambda x: clean_entities(x, is_keyword=True))
    movies['cast_clean'] = movies['cast'].apply(clean_entities)
    movies['crew_clean'] = movies['crew'].apply(clean_entities)

    ps = PorterStemmer()
    print("Cleaning and stemming overviews (stopwords removed before stemming)...")
    movies['overview_clean'] = movies['overview'].apply(
        lambda x: clean_overview_text(x, ps))

    print("Constructing weighted movie tags "
          "(Genres:4x  Keywords:3x  Director:1x  Cast:1x  Overview:1x)...")
    movies['tags'] = movies.apply(build_tags, axis=1)

    print("Preparing final DataFrame with required artifact schema...")
    new_df = movies[['movie_id', 'title', 'tags', 'year', 'vote_average']].copy()
    new_df.reset_index(drop=True, inplace=True)

    print("Fitting TF-IDF Vectorizer (max_features=7000, sublinear_tf=True)...")
    tfidf = TfidfVectorizer(max_features=7000, stop_words='english', sublinear_tf=True)
    tfidf_matrix = tfidf.fit_transform(new_df['tags'])
    print(f"TF-IDF matrix shape: {tfidf_matrix.shape}")

    print("Calculating cosine similarity matrix...")
    similarity = cosine_similarity(tfidf_matrix)
    print(f"Similarity matrix shape: {similarity.shape}")

    os.makedirs(artifacts_dir, exist_ok=True)
    movie_dict_path = os.path.join(artifacts_dir, 'movie_dict.pkl')
    similarity_path = os.path.join(artifacts_dir, 'similarity.pkl')

    print(f"Saving artifacts to '{artifacts_dir}/'...")
    with open(movie_dict_path, 'wb') as f:
        pickle.dump(new_df.to_dict(), f)
    print(f"  Saved: {movie_dict_path}")

    with open(similarity_path, 'wb') as f:
        pickle.dump(similarity, f)
    print(f"  Saved: {similarity_path}")

    print("Model build complete.")
    return new_df, similarity


if __name__ == '__main__':
    train_and_save_model()
