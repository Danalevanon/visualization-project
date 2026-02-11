import pandas as pd
import re

# Clean title for matching
def get_clean_join_key(text):
    if not isinstance(text, str):
        return ""
    text = text.replace('&', 'and')
    text = re.sub(r'\([^)]*\)', '', text)
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    words = text.split()
    words.sort()
    return " ".join(words)

# Year difference for best match
def calculate_diff(row):
    if pd.isna(row['year_meta']) or pd.isna(row['revenue']):
        return 9999
    return abs(row['year_main'] - row['year_meta'])

# Load data
main_df = pd.read_csv('final_movies_dataset.csv', low_memory=False)
meta_df = pd.read_csv('movies_metadata.csv', low_memory=False)

main_df.columns = main_df.columns.str.strip()

# Unique movies for matching
unique_movies = main_df[['Title', 'Release_Year']].drop_duplicates().copy()
unique_movies['join_key'] = unique_movies['Title'].apply(get_clean_join_key)
unique_movies['year_main'] = pd.to_numeric(unique_movies['Release_Year'], errors='coerce').fillna(0).astype(int)

# Prepare metadata
meta_df['release_date'] = pd.to_datetime(meta_df['release_date'], errors='coerce')
meta_df['year_meta'] = meta_df['release_date'].dt.year.fillna(0).astype(int)
meta_df['join_key'] = meta_df['title'].apply(get_clean_join_key)

cols_to_keep = ['join_key', 'year_meta', 'revenue', 'budget', 'overview', 'poster_path', 'runtime', 'original_language']
meta_subset = meta_df[cols_to_keep].copy()
meta_subset = meta_subset.drop_duplicates(subset=['join_key', 'year_meta'])

# Match metadata
candidates = pd.merge(unique_movies, meta_subset, on='join_key', how='left')
candidates['year_diff'] = candidates.apply(calculate_diff, axis=1)
candidates.sort_values(by=['Title', 'Release_Year', 'year_diff'], inplace=True)

best_matches = candidates.drop_duplicates(subset=['Title', 'Release_Year'], keep='first')
best_matches = best_matches.drop(columns=['join_key', 'year_main', 'year_meta', 'year_diff'])

# Merge back to full dataset
final_df = pd.merge(main_df, best_matches, on=['Title', 'Release_Year'], how='left')

# Save result
output_filename = 'final_movies_dataset_enriched_full.csv'
final_df.to_csv(output_filename, index=False)

