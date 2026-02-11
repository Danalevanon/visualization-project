
#The Budget Myth: High Investment Aligns with High Revenue, But Not with Audience Acclaim

import pandas as pd
import plotly.express as px
import numpy as np


#  Load and preprocess data

def load_and_group_data():
    try:
        df = pd.read_csv('final_project_data_ready.csv', low_memory=False)
    except FileNotFoundError:
        return None

    # Standardize title column name
    if 'Title' in df.columns:
        df = df.rename(columns={'Title': 'title'})

    # Convert numeric columns
    for col in ['budget', 'revenue', 'rating']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Remove missing and unrealistic values
    df_clean = df.dropna(subset=['budget', 'rating', 'revenue'])
    df_clean = df_clean[(df_clean['budget'] > 100) & (df_clean['revenue'] > 100)]

    # Aggregate ratings per movie
    group_cols = ['title', 'budget', 'revenue', 'genres']
    if 'movieId' in df_clean.columns:
        group_cols.insert(0, 'movieId')

    movies_df = df_clean.groupby(group_cols).agg(
        Avg_Rating=('rating', 'mean'),
        Vote_Count=('rating', 'count')
    ).reset_index()

    return movies_df



#  Simplify genres (Top 5 + Other)

def apply_top_genres_ordered(df):
    all_genres_series = df['genres'].astype(str).str.split('|').explode()
    top_5_genres = all_genres_series.value_counts().head(5).index.tolist()

    # Assign each movie to one main genre
    def categorize_genre(genre_string):
        if not isinstance(genre_string, str): return "Other"
        current_genres = genre_string.split('|')
        for g in current_genres:
            if g in top_5_genres: return g
        return "Other"

    df['Simplified_Genre'] = df['genres'].apply(categorize_genre)
    top_5_genres.sort()
    custom_order = top_5_genres + ['Other']
    return df, custom_order



# 3. Compute weighted rating (IMDb)

def calculate_weighted_rating(df):
    v = df['Vote_Count']
    R = df['Avg_Rating']
    C = df['Avg_Rating'].mean()
    m = df['Vote_Count'].quantile(0.50)

    df['Weighted_Rating'] = (v / (v + m) * R) + (m / (v + m) * C)
    return df



# Create visualization

df_real = load_and_group_data()

if df_real is not None:
    df_real, genre_order = apply_top_genres_ordered(df_real)
    df_real = calculate_weighted_rating(df_real)

    custom_colors = ['#FF0000', '#FFD700', '#009900', '#0000FF', '#FF8C00', '#FF00FF']

    print("Generating Final Graph (Clean Format, No Dollar)...")

    # Scatter plot: budget vs rating, revenue as size
    fig = px.scatter(
        df_real,
        x="budget",
        y="Weighted_Rating",
        size="revenue",

        color="Simplified_Genre",
        facet_col="Simplified_Genre",
        facet_col_wrap=3,

        category_orders={"Simplified_Genre": genre_order},
        color_discrete_sequence=custom_colors,

        log_x=True,

        size_max=40,
        opacity=0.6,
        hover_name="title",
        hover_data=["revenue", "Weighted_Rating"],

        title=(
            "<b>The Budget Myth: High Investment Aligns with High Revenue, But Not with Audience Acclaim</b>"
            "<br><span style='font-size:13px; color:gray;'>Genre-based analysis of the correlation between production budget, ratings, and revenue (circle size)</span>"
        ),

        labels={
            "budget": "Production Budget (Log)",
            "Weighted_Rating": "Weighted Rating (1-5)",
            "revenue": "Box Office Revenue",
            "Simplified_Genre": "Genres"
        },
        template="plotly_white",
        render_mode='webgl'
    )

    fig.update_layout(
        height=500,
        margin=dict(t=100, b=40, l=40, r=40)
    )
    fig.update_traces(marker=dict(sizemin=5, line=dict(width=0.5, color='DarkSlateGrey')))

    # Style Y axis
    fig.update_yaxes(
        showline=True, linewidth=1, linecolor='black',
        mirror=True,
        showgrid=True, gridcolor='lightgray'
    )

    # Style X axis (log scale formatting)
    fig.update_xaxes(
        showline=True, linewidth=1, linecolor='black',
        mirror=True,
        showgrid=True, gridcolor='lightgray',
        tickformat="s"
    )


    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))

    fig.show()
