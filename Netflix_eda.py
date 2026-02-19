# netflix_eda.py
import pandas as pd
import matplotlib.pyplot as plt

# --- 1) load file ---
df = pd.read_csv("netflix.csv")

# --- 2) quick info ---
print("Rows,Cols:", df.shape)
print(df.columns.tolist())
print(df.head(3))

# --- 3) common cleanups ---
# safe column name fixes (lowercase, strip)
df.columns = [c.strip() for c in df.columns]
if 'date_added' in df.columns:
    df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')

# drop rows with no title
df = df.dropna(subset=['Title'])

# --- 4) top-level KPIs ---
total_titles = len(df)
movies = (df['type'].str.lower() == 'movie').sum() if 'type' in df.columns else None
shows = (df['type'].str.lower() == 'tv show').sum() if 'type' in df.columns else None
unique_genres = df['listed_in'].nunique() if 'listed_in' in df.columns else None

print("Total titles:", total_titles)
print("Movies:", movies, "Shows:", shows, "Unique genre groups:", unique_genres)

# --- 5) Genre frequency (split multiple genres) ---
if 'listed_in' in df.columns:
    # explode genres into rows
    genre_series = df['listed_in'].dropna().str.split(',').apply(lambda lst: [g.strip() for g in lst])
    genres_exploded = genre_series.explode()
    top_genres = genres_exploded.value_counts().head(15)
    print("\nTop genres:\n", top_genres)

    # plot top genres
    plt.figure(figsize=(8,5))
    top_genres.plot(kind='barh')
    plt.gca().invert_yaxis()
    plt.title("Top Genres (by title count)")
    plt.xlabel("Number of Titles")
    plt.tight_layout()
    plt.savefig("top_genres.png")
    plt.show()

# --- 6) Titles per Year (release_year) ---
if 'release_year' in df.columns:
    years = df['release_year'].value_counts().sort_index()
    years_tail = years.tail(20)  # last 20 years
    plt.figure(figsize=(10,4))
    years_tail.plot(kind='bar')
    plt.title("Titles by Release Year (last 20 years)")
    plt.xlabel("Year")
    plt.ylabel("Number of Titles")
    plt.tight_layout()
    plt.savefig("titles_by_year.png")
    plt.show()

# --- 7) Rating distribution (if rating column exists) ---
if 'rating' in df.columns:
    plt.figure(figsize=(6,4))
    df['rating'].value_counts().head(20).plot(kind='bar')
    plt.title("Rating distribution (top)")
    plt.tight_layout()
    plt.savefig("ratings_dist.png")
    plt.show()

# --- 8) Save a small summary CSV for Power BI -->
summary = {
    'total_titles': [total_titles],
    'top_genres_1': [top_genres.index[0] if 'top_genres' in locals() and len(top_genres)>0 else None],
    'top_genre_count': [top_genres.iloc[0] if 'top_genres' in locals() and len(top_genres)>0 else None]
}
pd.DataFrame(summary).to_csv("netflix_summary.csv", index=False)
print("Saved netflix_summary.csv and plots.")