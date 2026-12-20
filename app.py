import html
from pathlib import Path
import matplotlib.pyplot as plt

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
# ----------------------------------------------------------------------------
# Page config
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Netflix Catalogue Intelligence",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# Design system — "screening room" theme
# ----------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root{
    --stage:#0B0D10;
    --stage-2:#111418;
    --panel:#15181D;
    --panel-border:#22262D;
    --red:#E50914;
    --gold:#E8B94D;
    --text-hi:#F2F2F0;
    --text-mid:#A7ADB5;
    --text-lo:#686F79;
}

html, body, [class*="css"]{
    font-family:'Inter', sans-serif;
}

.stApp{
    background:
        radial-gradient(ellipse 900px 500px at 15% -10%, rgba(229,9,20,0.10), transparent 60%),
        radial-gradient(ellipse 700px 500px at 100% 0%, rgba(232,185,77,0.06), transparent 55%),
        var(--stage);
    color: var(--text-hi);
}

/* Tone down default chrome while keeping sidebar toggle accessible */
#MainMenu, footer{visibility:hidden;}
header[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:2rem; padding-bottom:3rem; max-width:1340px;}

/* ---------- Marquee header ---------- */
.marquee{
    display:flex; align-items:baseline; gap:14px;
    border-bottom:1px solid var(--panel-border);
    padding-bottom:18px; margin-bottom:6px;
}
.marquee .slash{ color:var(--red); font-family:'Bebas Neue', sans-serif; font-size:2.6rem; line-height:1;}
.marquee h1{
    font-family:'Bebas Neue', sans-serif;
    font-weight:400;
    letter-spacing:0.03em;
    font-size:2.6rem;
    color:var(--text-hi);
    margin:0;
    line-height:1;
}
.marquee .tag{
    font-family:'JetBrains Mono', monospace;
    font-size:0.72rem;
    color:var(--text-lo);
    text-transform:uppercase;
    letter-spacing:0.12em;
    margin-left:auto;
    padding-top:6px;
}
.subhead{
    font-size:0.92rem; color:var(--text-mid); margin:10px 0 28px 0; max-width:720px;
}

/* ---------- Section labels ---------- */
.section-eyebrow{
    font-family:'JetBrains Mono', monospace;
    font-size:0.7rem;
    letter-spacing:0.14em;
    text-transform:uppercase;
    color:var(--gold);
    margin: 30px 0 10px 0;
    display:flex; align-items:center; gap:10px;
}
.section-eyebrow::after{
    content:"";
    flex:1;
    height:1px;
    background:var(--panel-border);
}

/* ---------- KPI stat cards ---------- */
.stat-card{
    background:var(--panel);
    border:1px solid var(--panel-border);
    border-radius:6px;
    padding:16px 18px;
    position:relative;
    overflow:hidden;
}
.stat-card::before{
    content:"";
    position:absolute; left:0; top:0; bottom:0; width:3px;
    background:var(--red);
}
.stat-label{
    font-family:'JetBrains Mono', monospace;
    font-size:0.66rem;
    letter-spacing:0.1em;
    text-transform:uppercase;
    color:var(--text-lo);
    margin-bottom:8px;
}
.stat-value{
    font-family:'Bebas Neue', sans-serif;
    font-size:2.1rem;
    color:var(--text-hi);
    line-height:1;
}
.stat-sub{ font-size:0.74rem; color:var(--text-mid); margin-top:6px;}

/* ---------- Panel containers for charts ---------- */
[class*="st-key-panel_"]{
    background:var(--panel);
    border:1px solid var(--panel-border);
    border-radius:6px;
    padding:18px 20px 10px 20px;
    margin-bottom:14px;
}
.panel-title{
    font-weight:700; font-size:0.95rem; color:var(--text-hi); margin-bottom:2px;
}
.panel-caption{
    font-size:0.76rem; color:var(--text-lo); margin-bottom:10px;
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"]{
    background:var(--stage-2);
    border-right:1px solid var(--panel-border);
}
section[data-testid="stSidebar"] .block-container{padding-top:1.6rem;}
.sidebar-title{
    font-family:'Bebas Neue', sans-serif;
    font-size:1.5rem;
    letter-spacing:0.03em;
    color:var(--text-hi);
    border-bottom:1px solid var(--panel-border);
    padding-bottom:12px;
    margin-bottom:18px;
}
.sidebar-title span{color:var(--red);}

/* Streamlit widget label tone-down */
label, .stMarkdown p{ color:var(--text-mid) !important; }
section[data-testid="stSidebar"] label { font-size:0.8rem !important; font-weight:600 !important; color:var(--text-hi) !important;}

/* Selectbox / multiselect chips */
div[data-baseweb="select"] > div{
    background:var(--panel) !important;
    border-color:var(--panel-border) !important;
}
span[data-baseweb="tag"]{
    background:var(--red) !important;
}

/* DataFrame */
[data-testid="stDataFrame"]{
    border:1px solid var(--panel-border);
    border-radius:6px;
    overflow:hidden;
}

/* Divider */
hr{ border-color: var(--panel-border); }

/* Footer credit */
.credit{
    font-family:'JetBrains Mono', monospace;
    font-size:0.68rem;
    color:var(--text-lo);
    text-align:center;
    margin-top:40px;
    letter-spacing:0.05em;
}

/* Tabs */
button[data-baseweb="tab"]{
    font-family:'Inter', sans-serif;
    font-weight:600;
    color:var(--text-mid);
}
button[data-baseweb="tab"][aria-selected="true"]{
    color:var(--text-hi) !important;
}
div[data-baseweb="tab-highlight"]{
    background-color: var(--red) !important;
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

PLOTLY_BASE_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#A7ADB5", size=12),
    title_font=dict(family="Inter, sans-serif", color="#F2F2F0", size=14),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
    xaxis=dict(gridcolor="#22262D", zerolinecolor="#22262D"),
    yaxis=dict(gridcolor="#22262D", zerolinecolor="#22262D"),
    margin=dict(l=10, r=10, t=40, b=10),
)
ACCENT_RED = "#E50914"
ACCENT_GOLD = "#E8B94D"
SEQ_PALETTE = [
    "#E50914", "#E8B94D", "#8C1017", "#B3862E", "#5C5F66",
    "#F2637A", "#F0D28C", "#3D4048", "#C4404C", "#7A5C1E",
]
CHART_CONFIG = {"displayModeBar": False}


def style_fig(fig: go.Figure, height: int = 320, **overrides) -> go.Figure:
    fig.update_layout(**PLOTLY_BASE_LAYOUT, height=height)
    if overrides:
        fig.update_layout(**overrides)
    return fig


def panel_header(title: str, caption: str) -> None:
    st.markdown(f'<div class="panel-title">{html.escape(title)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="panel-caption">{html.escape(caption)}</div>', unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------------
DATA_PATH = Path(__file__).resolve().parent / "netflix_movies_clean.csv"


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["Date_Added"] = pd.to_datetime(df["Date_Added"], errors="coerce")
    return df


if not DATA_PATH.exists():
    st.error(
        f"Dataset not found at `{DATA_PATH}`. "
        "Place `netflix_movies_clean.csv` in the same folder as this script and rerun."
    )
    st.stop()

df = load_data(str(DATA_PATH))

# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="marquee">
        <span class="slash">//</span>
        <h1>NETFLIX CATALOGUE INTELLIGENCE</h1>
        <span class="tag">Cleaned Dataset &middot; {len(df):,} Titles</span>
    </div>
    <div class="subhead">
        An exploratory dashboard built on a fully cleaned and validated Netflix
        movies dataset &mdash; deduplicated IDs, standardised genres, currencies,
        dates, countries and languages, with domain-rule outlier handling on
        ratings, runtime, budget and revenue.
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Sidebar filters
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="sidebar-title">FILTER<span>.</span>ROOM</div>', unsafe_allow_html=True)

    valid_years = df["Release_Year"].dropna()
    if valid_years.empty:
        year_range = None
        st.caption("Release year: unavailable")
    else:
        year_min, year_max = int(valid_years.min()), int(valid_years.max())
        if year_min < year_max:
            year_range = st.slider("Release year", year_min, year_max, (year_min, year_max))
        else:
            year_range = (year_min, year_max)
            st.caption(f"Release year: **{year_min}**")

    genres = sorted(df["Genre"].dropna().unique())
    pick_genres = st.multiselect("Genre", genres, default=[])

    countries = sorted(df["Country"].dropna().unique())
    pick_countries = st.multiselect("Country", countries, default=[])

    languages = sorted(df["Language"].dropna().unique())
    pick_languages = st.multiselect("Language", languages, default=[])

    age_ratings = sorted(df["Age_Rating"].dropna().unique())
    pick_age = st.multiselect("Age rating", age_ratings, default=[])

    min_imdb = st.slider("Minimum IMDb rating", 0.0, 10.0, 0.0, 0.1)

    st.markdown("---")
    search = st.text_input("Search title / director", "")

mask = df["IMDb_Rating"].fillna(0) >= min_imdb
if year_range is not None:
    mask &= df["Release_Year"].between(year_range[0], year_range[1])
if pick_genres:
    mask &= df["Genre"].isin(pick_genres)
if pick_countries:
    mask &= df["Country"].isin(pick_countries)
if pick_languages:
    mask &= df["Language"].isin(pick_languages)
if pick_age:
    mask &= df["Age_Rating"].isin(pick_age)
if search:
    s = search.strip().lower()
    if s:
        mask &= (
            df["Title"].fillna("").astype(str).str.lower().str.contains(s, regex=False)
            | df["Director"].fillna("").astype(str).str.lower().str.contains(s, regex=False)
        )

fdf = df[mask].copy()

# ----------------------------------------------------------------------------
# KPI row
# ----------------------------------------------------------------------------
st.markdown('<div class="section-eyebrow">Overview</div>', unsafe_allow_html=True)

total_titles = len(fdf)
avg_imdb = fdf["IMDb_Rating"].mean()
avg_runtime = fdf["Duration"].mean()
total_revenue = fdf["Revenue"].sum(skipna=True)
genre_mode = fdf["Genre"].dropna().mode()
top_genre = str(genre_mode.iloc[0]) if not genre_mode.empty else "—"

k1, k2, k3, k4, k5 = st.columns(5)
kpi_data = [
    (k1, "Titles in view", f"{total_titles:,}", f"of {len(df):,} total"),
    (k2, "Avg IMDb rating", f"{avg_imdb:.1f}" if pd.notna(avg_imdb) else "—", "out of 10"),
    (k3, "Avg runtime", f"{avg_runtime:.0f} min" if pd.notna(avg_runtime) else "—", "per title"),
    (k4, "Combined revenue", f"${total_revenue / 1e9:.2f}B" if total_revenue else "$0", "reported titles only"),
    (k5, "Leading genre", top_genre, "by title count"),
]
for col, label, value, sub in kpi_data:
    with col:
        st.markdown(
            f"""<div class="stat-card">
                    <div class="stat-label">{html.escape(label)}</div>
                    <div class="stat-value">{html.escape(value)}</div>
                    <div class="stat-sub">{html.escape(sub)}</div>
                </div>""",
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Tabs
# ----------------------------------------------------------------------------
tab_overview, tab_money, tab_geo, tab_table = st.tabs(
    ["📊 Catalogue", "💰 Box Office", "🌍 Geography", "🗂 Explore Data"]
)

# ---- Tab 1: Catalogue ----
with tab_overview:
    c1, c2 = st.columns([1.1, 1])

    with c1:
        with st.container(key="panel_year"):
            panel_header("Titles by release year", "Release year distribution across the filtered catalogue")
            year_counts = fdf["Release_Year"].value_counts().sort_index()
            if year_counts.empty:
                st.info("No release year data in the current filter.")
            else:
                fig = go.Figure(go.Bar(
                    x=year_counts.index,
                    y=year_counts.values,
                    marker_color=ACCENT_RED,
                    marker_line_width=0,
                ))
                style_fig(fig, height=320, xaxis_title=None, yaxis_title="Titles")
                st.plotly_chart(fig, width="stretch", config=CHART_CONFIG)

    with c2:
        with st.container(key="panel_genre"):
            panel_header("Genre mix", "Share of titles by primary genre")
            genre_counts = fdf["Genre"].value_counts()
            if genre_counts.empty:
                st.info("No genre data in the current filter.")
            else:
                fig = go.Figure(go.Pie(
                    labels=genre_counts.index,
                    values=genre_counts.values,
                    hole=0.58,
                    marker=dict(colors=SEQ_PALETTE, line=dict(color="#0B0D10", width=2)),
                    textfont=dict(color="#F2F2F0"),
                ))
                style_fig(fig, height=320, showlegend=True, legend=dict(orientation="v", font=dict(size=10)))
                st.plotly_chart(fig, width="stretch", config=CHART_CONFIG)

    c3, c4 = st.columns(2)
    with c3:
        with st.container(key="panel_imdb"):
            panel_header("IMDb rating distribution", "How critically rated titles are spread")
            imdb_vals = fdf["IMDb_Rating"].dropna()
            if imdb_vals.empty:
                st.info("No IMDb rating data in the current filter.")
            else:
                fig = go.Figure(go.Histogram(
                    x=imdb_vals,
                    nbinsx=20,
                    marker_color=ACCENT_GOLD,
                ))
                style_fig(fig, height=300, xaxis_title="IMDb rating", yaxis_title="Titles")
                st.plotly_chart(fig, width="stretch", config=CHART_CONFIG)

    with c4:
        with st.container(key="panel_runtime"):
            panel_header("Runtime by genre", "Median runtime (minutes) across genres")
            med_runtime = fdf.groupby("Genre")["Duration"].median().dropna().sort_values(ascending=True)
            if med_runtime.empty:
                st.info("No runtime data in the current filter.")
            else:
                fig = go.Figure(go.Bar(
                    x=med_runtime.values,
                    y=med_runtime.index,
                    orientation="h",
                    marker_color=ACCENT_RED,
                ))
                style_fig(fig, height=300, xaxis_title="Minutes", yaxis_title=None)
                st.plotly_chart(fig, width="stretch", config=CHART_CONFIG)

# ---- Tab 2: Box Office ----
with tab_money:
    c1, c2 = st.columns(2)
    with c1:
        with st.container(key="panel_scatter"):
            panel_header("Budget vs. revenue", "Each point is a title with both figures reported")
            money_df = fdf.dropna(subset=["Budget", "Revenue"])
            if money_df.empty:
                st.info("No titles with both budget and revenue reported in the current filter.")
            else:
                fig = go.Figure(go.Scatter(
                    x=money_df["Budget"],
                    y=money_df["Revenue"],
                    mode="markers",
                    marker=dict(
                        color=ACCENT_RED,
                        size=7,
                        opacity=0.65,
                        line=dict(color="#0B0D10", width=0.5),
                    ),
                    text=money_df["Title"],
                    hovertemplate="%{text}<br>Budget: $%{x:,.0f}<br>Revenue: $%{y:,.0f}<extra></extra>",
                ))
                style_fig(fig, height=340, xaxis_title="Budget ($)", yaxis_title="Revenue ($)")
                st.plotly_chart(fig, width="stretch", config=CHART_CONFIG)

    with c2:
        with st.container(key="panel_rev_genre"):
            panel_header("Revenue by genre", "Total reported revenue, top genres")
            rev_genre = fdf.groupby("Genre")["Revenue"].sum().sort_values(ascending=False).head(10)
            rev_genre = rev_genre[rev_genre > 0]
            if rev_genre.empty:
                st.info("No reported revenue in the current filter.")
            else:
                fig = go.Figure(go.Bar(
                    x=rev_genre.index,
                    y=rev_genre.values,
                    marker_color=ACCENT_GOLD,
                ))
                style_fig(fig, height=340, xaxis_title=None, yaxis_title="Revenue ($)")
                st.plotly_chart(fig, width="stretch", config=CHART_CONFIG)

    with st.container(key="panel_top_votes"):
        panel_header("Top 10 titles by votes", "Audience engagement leaders in the current filter")
        top_votes = (
            fdf.dropna(subset=["Votes"])
            .nlargest(10, "Votes")[["Title", "Votes", "IMDb_Rating"]]
            .sort_values("Votes")
        )
        if top_votes.empty:
            st.info("No vote data in the current filter.")
        else:
            fig = go.Figure(go.Bar(
                x=top_votes["Votes"],
                y=top_votes["Title"],
                orientation="h",
                marker_color=ACCENT_RED,
                text=top_votes["IMDb_Rating"].map(
                    lambda v: f"IMDb {v:.1f}" if pd.notna(v) else "IMDb N/A"
                ),
                textposition="outside",
                cliponaxis=False,
                textfont=dict(color="#A7ADB5"),
            ))
            style_fig(
                fig,
                height=380,
                xaxis_title="Votes",
                yaxis_title=None,
                margin=dict(l=10, r=70, t=40, b=10),
            )
            st.plotly_chart(fig, width="stretch", config=CHART_CONFIG)

# ---- Tab 3: Geography ----
with tab_geo:
    c1, c2 = st.columns([1.2, 1])
    with c1:
        with st.container(key="panel_map"):
            panel_header("Titles by country", "Production country footprint")
            country_counts = fdf["Country"].value_counts()
            if country_counts.empty:
                st.info("No country data in the current filter.")
            else:
                fig = go.Figure(go.Choropleth(
                    locations=country_counts.index,
                    locationmode="country names",
                    z=country_counts.values,
                    colorscale=[[0, "#22262D"], [1, ACCENT_RED]],
                    marker_line_color="#0B0D10",
                    marker_line_width=0.5,
                    colorbar=dict(title="Titles", tickfont=dict(color="#A7ADB5")),
                ))
                fig.update_geos(
                    bgcolor="rgba(0,0,0,0)",
                    showframe=False,
                    showcoastlines=False,
                    landcolor="#15181D",
                    oceancolor="#0B0D10",
                    showocean=True,
                )
                style_fig(fig, height=380, geo=dict(bgcolor="rgba(0,0,0,0)"))
                st.plotly_chart(fig, width="stretch", config=CHART_CONFIG)

    with c2:
        with st.container(key="panel_lang"):
            panel_header("Language breakdown", "Titles by primary language")
            lang_counts = fdf["Language"].value_counts()
            if lang_counts.empty:
                st.info("No language data in the current filter.")
            else:
                fig = go.Figure(go.Bar(
                    x=lang_counts.values,
                    y=lang_counts.index,
                    orientation="h",
                    marker_color=ACCENT_GOLD,
                ))
                style_fig(fig, height=380, xaxis_title="Titles", yaxis_title=None)
                st.plotly_chart(fig, width="stretch", config=CHART_CONFIG)

# ---- Tab 4: Explore Data ----
with tab_table:
    with st.container(key="panel_table"):
        panel_header("Filtered dataset", "Every column post-cleaning — sort, scroll, or export below")
        st.dataframe(
            fdf,
            width="stretch",
            height=460,
            hide_index=True,
        )
        st.download_button(
            "⬇ Download filtered CSV",
            data=fdf.to_csv(index=False).encode("utf-8"),
            file_name="netflix_movies_filtered.csv",
            mime="text/csv",
        )

st.markdown(
    '<div class="credit">CLEANED WITH PANDAS &middot; BUILT WITH STREAMLIT + PLOTLY</div>',
    unsafe_allow_html=True,
)
