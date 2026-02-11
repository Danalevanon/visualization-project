
import os
import pandas as pd


# =========================
#  Load data
# =========================
users = pd.read_csv("users.csv")
movies = pd.read_csv("movies.csv")
ratings = pd.read_csv("ratings.csv")

output_path = "final_movies_dataset.csv"

print("Ratings loaded:", ratings.shape)

# =========================
#  Merge tables
# =========================
merged_df_1 = pd.merge(
    ratings,
    users,
    left_on='userId',
    right_on='User_ID',
    how='inner'
)

merge_df = pd.merge(
    merged_df_1,
    movies,
    left_on='movieId',
    right_on='movieId',
    how='inner'
)

print("Merged dataset:", merge_df.shape)

# =========================
#  Preprocessing
# =========================

# Extract release year
merge_df['Release_Year'] = (
    merge_df['title']
    .str.extract(r'\((\d{4})\)\s*$')[0]
    .astype('Int64')
)

# Clean movie title
merge_df['Title'] = (
    merge_df['title']
    .str.replace(r'\s*\(\d{4}\)\s*$', '', regex=True)
)

merge_df = merge_df.drop(columns=['title'])

# Convert timestamp to date
merge_df['rateDate'] = pd.to_datetime(
    merge_df['timestamp'],
    unit='s'
).dt.date

merge_df = merge_df.drop(columns=['timestamp'])

# Age groups
age_map = {
    1: "Under 18",
    18: "18-24",
    25: "25-34",
    35: "35-44",
    45: "45-49",
    50: "50-55",
    56: "56+"
}

merge_df['Age_Group'] = merge_df['Age'].map(age_map)
merge_df = merge_df.drop(columns=['Age'])

# Occupation mapping
occupation_map = {
    0: "other / not specified",
    1: "academic/educator",
    2: "artist",
    3: "clerical/admin",
    4: "college/grad student",
    5: "customer service",
    6: "doctor/health care",
    7: "executive/managerial",
    8: "farmer",
    9: "homemaker",
    10: "K-12 student",
    11: "lawyer",
    12: "programmer",
    13: "retired",
    14: "sales/marketing",
    15: "scientist",
    16: "self-employed",
    17: "technician/engineer",
    18: "tradesman/craftsman",
    19: "unemployed",
    20: "writer"
}

merge_df['occupation'] = merge_df['Occupation'].map(occupation_map)
merge_df = merge_df.drop(columns=['Occupation'])


# =========================
# Save file
# =========================
merge_df.to_csv(output_path, index=False)
print("Saved to:", output_path)
