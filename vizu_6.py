
# Graph: Gender differences in ratings by genre

import pandas as pd
import plotly.graph_objects as go


# 1. Load and preprocess data

def get_final_dumbbell_chart():
    # load file
    df = pd.read_csv('final_project_data_ready.csv', low_memory=False)

    # normalize column names
    if 'Title' in df.columns: df = df.rename(columns={'Title': 'title'})
    if 'gender' in df.columns: df = df.rename(columns={'gender': 'Gender'})

    # make sure rating is numeric + keep only M/F
    df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
    df = df[df['Gender'].isin(['M', 'F'])]

    # split multi-genre into rows
    df['genres'] = df['genres'].str.split('|')
    df_exploded = df.explode('genres')

    # drop junk genres
    df_exploded = df_exploded[df_exploded['genres'] != '(no genres listed)']
    df_exploded = df_exploded[df_exploded['genres'] != 'IMAX']
    df_exploded = df_exploded[df_exploded['genres'].notna()]

    # average rating by genre + gender
    genre_ratings = df_exploded.pivot_table(index='genres', columns='Gender', values='rating', aggfunc='mean')

    # keep only big genres
    counts = df_exploded['genres'].value_counts()
    major_genres = counts[counts > 1000].index

    data = genre_ratings.loc[major_genres].dropna()

    # sort by gender gap
    data['diff'] = data['F'] - data['M']
    data = data.sort_values(by='diff', ascending=True)

    return data


#  Build the chart

df_chart = get_final_dumbbell_chart()

if df_chart is not None and not df_chart.empty:
    fig = go.Figure()


    for genre, row in df_chart.iterrows():
        fig.add_trace(go.Scatter(
            x=[row['M'], row['F']],
            y=[genre, genre],
            mode='lines',
            line=dict(color='silver', width=3),
            showlegend=False,
            hoverinfo='skip'
        ))

    # men points
    fig.add_trace(go.Scatter(
        x=df_chart['M'],
        y=df_chart.index,
        mode='markers',
        name='Men',
        marker=dict(color='#1f77b4', size=12),
        hovertemplate="Men Avg: %{x:.2f}<extra></extra>"
    ))

    # women points
    fig.add_trace(go.Scatter(
        x=df_chart['F'],
        y=df_chart.index,
        mode='markers',
        name='Women',
        marker=dict(color='#e377c2', size=12),
        hovertemplate="Women Avg: %{x:.2f}<extra></extra>"
    ))

    # final layout
    fig.update_layout(
        title=(
            "<b>Contrary to stereotypes, gender plays a negligible role in ratings—and in certain genres, even contradicts expectations</b>"
            "<br><span style='font-size:13px; color:gray;'>Average rating (1-5) by genre for Men and Women</span>"
        ),
        xaxis_title="Average Rating",
        yaxis=dict(title="", automargin=True),
        template="plotly_white",
        height=700,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    fig.show()
