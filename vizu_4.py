
# Graph: Franchise engagement over time

import pandas as pd
import plotly.graph_objects as go



# 1. Load and preprocess data

def load_and_prep_franchise_data():


    df = pd.read_csv('final_movies_dataset_enriched_full.csv', low_memory=False)  # load file

    # normalize column names
    df.columns = [c.lower() for c in df.columns]

    # extract rating year
    if 'ratedate' in df.columns:
        try:
            df['rate_year'] = pd.to_datetime(df['ratedate']).dt.year
        except:
            df['rate_year'] = pd.to_datetime(df['ratedate'], unit='s').dt.year

    # list of franchises to analyze
    franchise_map = {
        "Toy Story": "Toy Story",
        "The Hunger Games": "Hunger Games",
        "Pirates of the Caribbean": "Pirates of the Caribbean",
        "Mission: Impossible": "Mission: Impossible",
        "Superman": "Superman",
        "X-Men": "X-Men",
        "Captain America": "Captain America",
        "Iron Man": "Iron Man",
        "Ice Age": "Ice Age",
        "Scream": "Scream"
    }

    processed_data = {}


    for display_name, search_term in franchise_map.items():
        subset = df[df['title'].str.contains(search_term, case=False, na=False)].copy()

        # franchise-specific cleaning
        if display_name == "Toy Story":
            allowed = ["Toy Story", "Toy Story 2", "Toy Story 3", "Toy Story 4"]
            subset = subset[subset['title'].isin(allowed)]
        elif display_name == "Scream":
            allowed = ["Scream", "Scream 2", "Scream 3", "Scream 4"]
            subset = subset[subset['title'].isin(allowed)]
        elif display_name == "Iron Man":
            allowed = ["Iron Man", "Iron Man 2", "Iron Man 3"]
            subset = subset[subset['title'].isin(allowed)]
        elif display_name == "Captain America":
            allowed_cap = ["Captain America: The First Avenger", "The First Avenger",
                           "Captain America: The Winter Soldier", "The Winter Soldier",
                           "Captain America: Civil War", "Civil War"]
            subset = subset[subset['title'].isin(allowed_cap)]
        elif display_name == "Ice Age":
            allowed_full = ["Ice Age", "Ice Age: The Meltdown", "The Meltdown",
                            "Ice Age: Dawn of the Dinosaurs", "Dawn of the Dinosaurs",
                            "Ice Age: Continental Drift", "Continental Drift",
                            "Ice Age: Collision Course", "Collision Course"]
            subset = subset[subset['title'].isin(allowed_full)]
        elif display_name == "Superman":
            allowed_superman = ["Superman", "Superman II", "Superman III",
                                "Superman IV: The Quest for Peace", "Superman Returns"]
            subset = subset[subset['title'].isin(allowed_superman)]

        # count ratings per year per movie
        if not subset.empty:
            counts = subset.groupby(['rate_year', 'title']).size().reset_index(name='vote_count')
            processed_data[display_name] = counts

    return processed_data, list(franchise_map.keys())



#  Build interactive chart

def create_interactive_franchise_chart(franchise_data_dict, franchise_list):
    if not franchise_data_dict:
        return

    fig = go.Figure()

    # color palette
    custom_colors = [
        '#1976D2', '#D32F2F', '#FBC02D', '#388E3C', '#7B1FA2', '#F57C00', '#FF00CC'
    ]

    total_traces = 0
    franchise_indices = {}


    first_franchise = franchise_list[0]

    for franchise_name in franchise_list:
        if franchise_name not in franchise_data_dict:
            continue

        data = franchise_data_dict[franchise_name]
        titles = data['title'].unique()
        start_index = total_traces

        for i, movie_title in enumerate(titles):
            movie_data = data[data['title'] == movie_title].sort_values('rate_year')
            is_visible = (franchise_name == first_franchise)

            fig.add_trace(go.Scatter(
                x=movie_data['rate_year'],
                y=movie_data['vote_count'],
                mode='lines+markers',
                name=movie_title,
                visible=is_visible,
                line=dict(width=3, color=custom_colors[i % len(custom_colors)]),
                marker=dict(size=7),
                hovertemplate="<b>Year:</b> %{x}<br><b>Number of Ratings:</b> %{y}<extra></extra>"
            ))
            total_traces += 1

        end_index = total_traces
        franchise_indices[franchise_name] = (start_index, end_index)

    # dropdown buttons
    buttons = []
    for franchise_name in franchise_list:
        if franchise_name not in franchise_indices:
            continue
        visible_status = [False] * total_traces
        start, end = franchise_indices[franchise_name]
        for i in range(start, end):
            visible_status[i] = True

        buttons.append(dict(
            label=franchise_name,
            method="update",
            args=[{"visible": visible_status}]
        ))

    # final layout
    fig.update_layout(
        title=dict(
            text="<b>New releases reignite the franchise yet rarely match the engagement of the original classic</b><br><span style='font-size:14px; color:gray;'>Annual count of user ratings per movie over time</span>",
            font=dict(size=22, color="#2c3e50"),
            x=0,
            y=0.96
        ),
        xaxis_title="Year",
        yaxis_title="Number of Ratings",
        template="plotly_white",

        updatemenus=[dict(
            active=0,
            buttons=buttons,
            x=0.0,
            y=1.12,
            xanchor="left",
            yanchor="top",
            bgcolor="white",
            bordercolor="#ecf0f1"
        )],

        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02
        ),

        margin=dict(t=130, b=50, l=60, r=150),
        height=600
    )

    fig.show()


# Run

data_dict, franchises = load_and_prep_franchise_data()
if data_dict:
    create_interactive_franchise_chart(data_dict, franchises)
