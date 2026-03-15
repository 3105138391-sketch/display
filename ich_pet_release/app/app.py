from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dash_table, dcc, html


APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR.parent / "database" / "game_design_db.sqlite"

MECHANIC_COLUMNS = [
    "has_pet_system",
    "has_ugc",
    "has_trading",
    "has_ai_generation",
    "has_story",
    "has_multiplayer",
    "has_collection",
    "has_customization",
]

MECHANIC_LABELS = {
    "has_pet_system": "Pet",
    "has_ugc": "UGC",
    "has_trading": "Trading",
    "has_ai_generation": "AI",
    "has_story": "Story",
    "has_multiplayer": "Multi",
    "has_collection": "Collection",
    "has_customization": "Customization",
}


def _load_frames() -> tuple[pd.DataFrame, pd.DataFrame]:
    with sqlite3.connect(DB_PATH) as conn:
        games_df = pd.read_sql_query(
            """
            SELECT
                g.game_id,
                g.game_name,
                g.category,
                g.country,
                g.genre,
                g.platform,
                g.developer,
                g.publisher,
                g.release_year,
                g.price,
                g.downloads,
                g.rating,
                g.rating_count,
                gm.has_pet_system,
                gm.has_ugc,
                gm.has_trading,
                gm.has_ai_generation,
                gm.has_story,
                gm.has_multiplayer,
                gm.has_collection,
                gm.has_customization,
                c.culture_origin,
                c.culture_type,
                c.has_architecture,
                c.has_costume,
                c.has_music,
                c.has_history,
                c.has_mythology,
                m.monetization_type,
                m.has_skin_store,
                m.has_gacha,
                m.has_subscription,
                m.has_ugc_market,
                m.avg_skin_price,
                u.has_creation_tools,
                u.has_mod_support,
                u.has_marketplace,
                u.creator_percentage,
                u.ugc_ratio,
                COUNT(r.review_id) AS review_count,
                AVG(r.sentiment_score) AS avg_sentiment
            FROM games g
            LEFT JOIN reviews r ON g.game_id = r.game_id
            LEFT JOIN game_mechanics gm ON g.game_id = gm.game_id
            LEFT JOIN culture_elements c ON g.game_id = c.game_id
            LEFT JOIN monetization m ON g.game_id = m.game_id
            LEFT JOIN ugc_features u ON g.game_id = u.game_id
            GROUP BY g.game_id
            ORDER BY review_count DESC, g.game_name
            """,
            conn,
        )
        reviews_df = pd.read_sql_query(
            """
            SELECT
                r.review_id,
                g.game_name,
                g.category,
                g.platform,
                r.rating,
                r.likes,
                r.review_date,
                r.language,
                r.sentiment_score,
                r.review_text
            FROM reviews r
            JOIN games g ON r.game_id = g.game_id
            ORDER BY r.review_date DESC, r.review_id DESC
            """,
            conn,
        )

    for column in ["rating", "rating_count", "review_count", "avg_sentiment", "downloads", "price"]:
        games_df[column] = pd.to_numeric(games_df[column], errors="coerce")
    for column in ["rating", "likes", "sentiment_score"]:
        reviews_df[column] = pd.to_numeric(reviews_df[column], errors="coerce")
    reviews_df["review_date"] = pd.to_datetime(reviews_df["review_date"], errors="coerce")
    return games_df, reviews_df


GAMES_DF, REVIEWS_DF = _load_frames()
app = Dash(__name__, title="Game Design DB")
server = app.server


def build_card(title: str, value_id: str) -> html.Div:
    return html.Div(
        className="metric-card",
        children=[
            html.Div(title, className="metric-title"),
            html.Div(id=value_id, className="metric-value"),
        ],
    )


app.layout = html.Div(
    className="page",
    children=[
        html.Div(
            className="hero",
            children=[
                html.Div(
                    [
                        html.Div("Game Design DB", className="eyebrow"),
                        html.H1("游戏数据库仪表盘", className="title"),
                        html.P(
                            "基于 15 款游戏和 37,347 条评论的交互式数据库前端，支持竞品筛选、机制对照、文化元素比较和评论检索。",
                            className="subtitle",
                        ),
                    ]
                ),
                html.Div(
                    className="control-panel",
                    children=[
                        html.Div("筛选器", className="panel-title"),
                        dcc.Dropdown(
                            id="category-filter",
                            options=[{"label": item, "value": item} for item in sorted(GAMES_DF["category"].dropna().unique())],
                            multi=True,
                            placeholder="按类别筛选",
                        ),
                        dcc.Dropdown(
                            id="platform-filter",
                            options=[{"label": item, "value": item} for item in sorted(GAMES_DF["platform"].dropna().unique())],
                            multi=True,
                            placeholder="按平台筛选",
                        ),
                        dcc.Dropdown(
                            id="game-filter",
                            options=[{"label": item, "value": item} for item in sorted(GAMES_DF["game_name"].unique())],
                            multi=True,
                            placeholder="按游戏筛选",
                        ),
                        html.Label("评论评分范围", className="input-label"),
                        dcc.RangeSlider(
                            id="rating-filter",
                            min=1,
                            max=5,
                            step=1,
                            value=[1, 5],
                            marks={i: str(i) for i in range(1, 6)},
                        ),
                        dcc.Input(
                            id="review-keyword",
                            type="text",
                            placeholder="搜索评论关键词",
                            className="search-input",
                        ),
                    ],
                ),
            ],
        ),
        html.Div(
            className="metrics-grid",
            children=[
                build_card("游戏数", "metric-games"),
                build_card("评论数", "metric-reviews"),
                build_card("平均商店评分", "metric-rating"),
                build_card("UGC 游戏数", "metric-ugc"),
            ],
        ),
        dcc.Tabs(
            className="tabs",
            children=[
                dcc.Tab(
                    label="总览",
                    children=[
                        html.Div(
                            className="chart-grid",
                            children=[
                                dcc.Graph(id="review-count-chart", className="chart-card"),
                                dcc.Graph(id="rating-sentiment-chart", className="chart-card"),
                            ],
                        ),
                    ],
                ),
                dcc.Tab(
                    label="设计特征",
                    children=[
                        html.Div(
                            className="chart-grid",
                            children=[
                                dcc.Graph(id="mechanics-heatmap", className="chart-card"),
                                dcc.Graph(id="monetization-chart", className="chart-card"),
                            ],
                        ),
                    ],
                ),
                dcc.Tab(
                    label="评论浏览",
                    children=[
                        html.Div(
                            className="table-card",
                            children=[
                                html.Div("评论预览", className="panel-title"),
                                dash_table.DataTable(
                                    id="reviews-table",
                                    columns=[
                                        {"name": "游戏", "id": "game_name"},
                                        {"name": "类别", "id": "category"},
                                        {"name": "平台", "id": "platform"},
                                        {"name": "评分", "id": "rating"},
                                        {"name": "点赞", "id": "likes"},
                                        {"name": "日期", "id": "review_date"},
                                        {"name": "情感", "id": "sentiment_score"},
                                        {"name": "评论", "id": "review_text"},
                                    ],
                                    page_size=15,
                                    sort_action="native",
                                    style_table={"overflowX": "auto"},
                                    style_cell={
                                        "backgroundColor": "#f7f3ea",
                                        "color": "#1f1d1a",
                                        "padding": "10px",
                                        "textAlign": "left",
                                        "fontFamily": "'IBM Plex Sans', 'Noto Sans SC', sans-serif",
                                        "whiteSpace": "normal",
                                        "height": "auto",
                                        "lineHeight": "1.4",
                                    },
                                    style_header={"backgroundColor": "#dfd5c0", "fontWeight": "600", "border": "none"},
                                    style_data={"border": "none"},
                                ),
                            ],
                        ),
                    ],
                ),
                dcc.Tab(
                    label="游戏主表",
                    children=[
                        html.Div(
                            className="table-card",
                            children=[
                                html.Div("games 表视图", className="panel-title"),
                                dash_table.DataTable(
                                    id="games-table",
                                    columns=[
                                        {"name": "游戏", "id": "game_name"},
                                        {"name": "类别", "id": "category"},
                                        {"name": "国家", "id": "country"},
                                        {"name": "类型", "id": "genre"},
                                        {"name": "平台", "id": "platform"},
                                        {"name": "商店评分", "id": "rating"},
                                        {"name": "评分数", "id": "rating_count"},
                                        {"name": "评论数", "id": "review_count"},
                                        {"name": "变现", "id": "monetization_type"},
                                        {"name": "UGC占比", "id": "ugc_ratio"},
                                    ],
                                    page_size=15,
                                    sort_action="native",
                                    style_table={"overflowX": "auto"},
                                    style_cell={
                                        "backgroundColor": "#f7f3ea",
                                        "color": "#1f1d1a",
                                        "padding": "10px",
                                        "textAlign": "left",
                                        "fontFamily": "'IBM Plex Sans', 'Noto Sans SC', sans-serif",
                                        "whiteSpace": "normal",
                                        "height": "auto",
                                    },
                                    style_header={"backgroundColor": "#dfd5c0", "fontWeight": "600", "border": "none"},
                                    style_data={"border": "none"},
                                ),
                            ],
                        ),
                    ],
                ),
            ],
        ),
    ],
)


@app.callback(
    Output("metric-games", "children"),
    Output("metric-reviews", "children"),
    Output("metric-rating", "children"),
    Output("metric-ugc", "children"),
    Output("review-count-chart", "figure"),
    Output("rating-sentiment-chart", "figure"),
    Output("mechanics-heatmap", "figure"),
    Output("monetization-chart", "figure"),
    Output("reviews-table", "data"),
    Output("games-table", "data"),
    Input("category-filter", "value"),
    Input("platform-filter", "value"),
    Input("game-filter", "value"),
    Input("rating-filter", "value"),
    Input("review-keyword", "value"),
)
def update_dashboard(categories, platforms, games, rating_range, keyword):
    filtered_games = GAMES_DF.copy()
    if categories:
        filtered_games = filtered_games[filtered_games["category"].isin(categories)]
    if platforms:
        filtered_games = filtered_games[filtered_games["platform"].isin(platforms)]
    if games:
        filtered_games = filtered_games[filtered_games["game_name"].isin(games)]

    filtered_reviews = REVIEWS_DF[REVIEWS_DF["game_name"].isin(filtered_games["game_name"])]
    if rating_range:
        filtered_reviews = filtered_reviews[filtered_reviews["rating"].fillna(0).between(rating_range[0], rating_range[1])]
    if keyword:
        filtered_reviews = filtered_reviews[filtered_reviews["review_text"].str.contains(keyword, case=False, na=False)]

    game_order = filtered_games.sort_values("review_count", ascending=False)["game_name"].tolist()

    count_chart = px.bar(
        filtered_games.sort_values("review_count", ascending=True),
        x="review_count",
        y="game_name",
        orientation="h",
        color="category",
        color_discrete_sequence=px.colors.qualitative.Safe,
        title="各游戏评论量",
    )
    count_chart.update_layout(
        paper_bgcolor="#f7f3ea",
        plot_bgcolor="#f7f3ea",
        margin=dict(l=20, r=20, t=60, b=20),
        legend_title_text="类别",
        font=dict(family="'IBM Plex Sans', 'Noto Sans SC', sans-serif"),
    )

    scatter = px.scatter(
        filtered_games,
        x="rating",
        y="avg_sentiment",
        size="review_count",
        color="category",
        hover_name="game_name",
        title="商店评分 vs 评论情感",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    scatter.update_layout(
        paper_bgcolor="#f7f3ea",
        plot_bgcolor="#f7f3ea",
        margin=dict(l=20, r=20, t=60, b=20),
        xaxis_title="商店评分",
        yaxis_title="平均情感分数",
        font=dict(family="'IBM Plex Sans', 'Noto Sans SC', sans-serif"),
    )

    heatmap_df = filtered_games[["game_name", *MECHANIC_COLUMNS]].copy().set_index("game_name").reindex(game_order)
    heatmap = go.Figure(
        data=go.Heatmap(
            z=heatmap_df.fillna(0).to_numpy(),
            x=[MECHANIC_LABELS[col] for col in MECHANIC_COLUMNS],
            y=heatmap_df.index.tolist(),
            colorscale=[[0, "#efe5d0"], [1, "#b55d3d"]],
            showscale=False,
        )
    )
    heatmap.update_layout(
        title="设计机制矩阵",
        paper_bgcolor="#f7f3ea",
        plot_bgcolor="#f7f3ea",
        margin=dict(l=20, r=20, t=60, b=20),
        font=dict(family="'IBM Plex Sans', 'Noto Sans SC', sans-serif"),
    )

    monetization = (
        filtered_games.groupby("monetization_type", dropna=False)["game_id"]
        .count()
        .reset_index(name="game_count")
        .sort_values("game_count", ascending=False)
    )
    monetization_fig = px.bar(
        monetization,
        x="monetization_type",
        y="game_count",
        color="monetization_type",
        title="商业模式分布",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    monetization_fig.update_layout(
        paper_bgcolor="#f7f3ea",
        plot_bgcolor="#f7f3ea",
        margin=dict(l=20, r=20, t=60, b=20),
        showlegend=False,
        xaxis_title="商业模式",
        yaxis_title="游戏数",
        font=dict(family="'IBM Plex Sans', 'Noto Sans SC', sans-serif"),
    )

    review_table = filtered_reviews.sort_values(["review_date", "likes"], ascending=[False, False]).copy()
    review_table["review_date"] = review_table["review_date"].dt.strftime("%Y-%m-%d")
    review_table["sentiment_score"] = review_table["sentiment_score"].round(2)

    games_table = filtered_games[
        ["game_name", "category", "country", "genre", "platform", "rating", "rating_count", "review_count", "monetization_type", "ugc_ratio"]
    ].copy()
    games_table["rating"] = games_table["rating"].round(2)
    games_table["ugc_ratio"] = games_table["ugc_ratio"].round(2)

    avg_rating = filtered_games["rating"].dropna().mean()
    ugc_count = int(filtered_games["has_ugc"].fillna(0).sum())

    return (
        f"{len(filtered_games):,}",
        f"{len(filtered_reviews):,}",
        f"{avg_rating:.2f}" if pd.notna(avg_rating) else "N/A",
        f"{ugc_count:,}",
        count_chart,
        scatter,
        heatmap,
        monetization_fig,
        review_table.head(300).to_dict("records"),
        games_table.to_dict("records"),
    )


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8050"))
    debug = os.getenv("DASH_DEBUG", "0") == "1"
    app.run(host=host, port=port, debug=debug)
