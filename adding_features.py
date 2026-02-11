import pandas as pd
import numpy as np

# Load dataset
df = pd.read_csv('final_movies_dataset_enriched_full.csv', low_memory=False)

# Rating statistics per movie

movie_stats = df.groupby(['Title', 'Release_Year'])['rating'].agg(
    Rating_Count='count',
    Avg_Rating='mean',
    Controversy_Score='std'
).reset_index()

movie_stats['Controversy_Score'] = movie_stats['Controversy_Score'].fillna(0)

df = pd.merge(df, movie_stats, on=['Title', 'Release_Year'], how='left')

# ROI calculation

df['budget'] = pd.to_numeric(df['budget'], errors='coerce')
df['revenue'] = pd.to_numeric(df['revenue'], errors='coerce')

valid_budget = (df['budget'] > 1000) & (df['revenue'].notna())

df['ROI'] = np.where(
    valid_budget,
    (df['revenue'] - df['budget']) / df['budget'],
    np.nan
)

# Decade column
df['Decade'] = (df['Release_Year'] // 10) * 10

# Save file
output_filename = 'final_project_data_ready.csv'
df.to_csv(output_filename, index=False)

