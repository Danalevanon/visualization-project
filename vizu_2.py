
# Every Genre Has Its Season

import pandas as pd
import plotly.graph_objects as go
import numpy as np


#  Load and preprocess data

def load_and_prep_seasonality_relative():
    df = pd.read_csv('final_project_data_ready.csv', low_memory=False)  # load data


    df['dt'] = pd.to_datetime(df['rateDate'], errors='coerce')

    if df['dt'].notna().sum() == 0:
        df['dt'] = pd.to_datetime(df['rateDate'], unit='s', errors='coerce')
        if df['dt'].max().year < 1980:
            df['dt'] = pd.to_datetime(df['rateDate'], unit='ms', errors='coerce')

    df = df.dropna(subset=['dt'])

    # filter hype + invalid years
    df['movie_year'] = pd.to_numeric(df['Release_Year'], errors='coerce')
    df = df.dropna(subset=['movie_year'])

    df['rating_year'] = df['dt'].dt.year
    df = df[df['rating_year'] > df['movie_year']]  # remove release-year ratings


    df['Month'] = df['dt'].dt.month_name()

    # explode genres
    df_exploded = df[['Month', 'genres']].copy()
    df_exploded['genres'] = df_exploded['genres'].astype(str).str.split('|')
    df_exploded = df_exploded.explode('genres')
    df_exploded['genres'] = df_exploded['genres'].str.strip()

    # select genres
    all_counts = df_exploded['genres'].value_counts()
    top_genres = all_counts.head(8).index.tolist()

    for extra in ['Horror', 'Romance', 'Animation', 'Children', 'Musical']:
        if extra in all_counts.index and extra not in top_genres:
            top_genres.append(extra)

    top_genres.sort()

    df_final = df_exploded[df_exploded['genres'].isin(top_genres)]


    global_monthly_counts = df['Month'].value_counts()

    return df_final, top_genres, global_monthly_counts



#  Build the chart

def create_relative_polar_chart(df, top_genres, global_counts):
    if df is None:
        return

    months_order = ['January', 'February', 'March', 'April', 'May', 'June',
                    'July', 'August', 'September', 'October', 'November', 'December']

    global_baseline = global_counts.reindex(months_order, fill_value=1)

    # color map
    genre_colors = {
        'Action': '#EF553B', 'Adventure': '#00CC96', 'Animation': '#FFA15A',
        'Comedy': '#FECB52', 'Crime': '#2c3e50', 'Drama': '#636EFA',
        'Fantasy': '#AB63FA', 'Horror': '#000000', 'Mystery': '#19D3F3',
        'Romance': '#FF6692', 'Sci-Fi': '#B6E880', 'Thriller': '#FF97FF',
        'Children': '#00CC96', 'Musical': '#DAA520'
    }

    fig = go.Figure()
    start_genre = 'Horror' if 'Horror' in top_genres else top_genres[0]

    for genre in top_genres:
        genre_data = df[df['genres'] == genre]

        raw_counts = genre_data.groupby('Month').size().reindex(months_order, fill_value=0)
        relative_share = raw_counts / global_baseline

        min_val = relative_share.min()
        max_val = relative_share.max()

        if max_val > min_val:
            final_metric = ((relative_share - min_val) / (max_val - min_val)) * 9 + 1
        else:
            final_metric = relative_share * 0 + 10

        fig.add_trace(go.Barpolar(
            r=final_metric.values,
            theta=final_metric.index,
            name=genre,
            visible=(genre == start_genre),
            marker_color=genre_colors.get(genre, '#636EFA'),
            opacity=0.8,
            hovertemplate=(
                "<b>%{theta}</b><br>"
                "Seasonality Score: %{r:.1f}/10<br>"
                "Actual Market Share: %{customdata:.1f}%<extra></extra>"
            ),
            customdata=relative_share * 100
        ))

    # dropdown buttons
    buttons = []
    for i, genre in enumerate(top_genres):
        visible_status = [False] * len(top_genres)
        visible_status[i] = True
        buttons.append(dict(label=genre, method="update", args=[{"visible": visible_status}]))

    static_title = (
        "<b>Every Genre Has Its Season</b>"
        "<br><span style='font-size:12px; color:gray;'>Normalized monthly ratings for each genre averaged across all years</span>"
    )

    definitions_text = (
        "<b>Metric Definitions:</b><br>"
        "• <b>Actual Market Share:</b> The percentage of ratings for this genre out of ALL ratings in that month.<br>"
        "• <b>Seasonality Score (1-10):</b> Relative strength compared to the genre's own yearly low & high.<br>"
        "<br>"
        "<span style='color:#a52a2a'><b>* Note:</b></span> <i>Ratings from the movie's release year are excluded to filter out marketing hype.</i>"
    )

    fig.update_layout(
        title=static_title,
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 10], showticklabels=False),
            angularaxis=dict(direction="clockwise", period=12)
        ),
        updatemenus=[
            dict(
                active=top_genres.index(start_genre),
                buttons=buttons,
                x=0.0,
                y=1.05,
                xanchor="left",
                yanchor="top"
            )
        ],
        annotations=[
            dict(
                text=definitions_text,
                xref="paper", yref="paper",
                x=0.5,
                y=-0.28,
                showarrow=False,
                font=dict(size=11, color="#333333"),
                align="left",
                bgcolor="#f9f9f9",
                bordercolor="#e0e0e0",
                borderwidth=1,
                borderpad=12
            )
        ],
        template="plotly_white",
        height=780,
        margin=dict(t=160, b=160, l=40, r=40)
    )

    fig.show()



# Run
df_season, genres_list, global_counts = load_and_prep_seasonality_relative()
create_relative_polar_chart(df_season, genres_list, global_counts)
