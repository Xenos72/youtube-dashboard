import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# ── Page config ──
st.set_page_config(
    page_title="YT Dashboard",
    page_icon="📺",
    layout="centered",  # Centered layout is better for mobile (narrower)
)

# ── Custom CSS optimized for mobile ──
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,400;0,500;0,700&family=JetBrains+Mono:wght@400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Tighter padding for mobile */
    .block-container {
        padding-top: 1.5rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    /* Compact metric cards */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 10px;
        padding: 10px 14px;
    }
    [data-testid="stMetric"] label {
        color: #8892b0 !important;
        font-size: 0.7rem !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    [data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #ccd6f6 !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.4rem !important;
    }

    /* Channel card */
    .channel-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 0.8rem;
    }
    .channel-card h2 {
        margin: 0 0 6px 0;
        color: #ccd6f6;
        font-size: 1.3rem;
    }
    .channel-card .category-badge {
        display: inline-block;
        background: #e63946;
        color: white;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    .channel-card .tags {
        color: #8892b0;
        font-size: 0.8rem;
        margin-top: 6px;
    }
    .channel-card .stats-row {
        display: flex;
        justify-content: space-around;
        margin-top: 14px;
    }
    .channel-card .stat { text-align: center; }
    .channel-card .stat-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.4rem;
        font-weight: 700;
        color: #ccd6f6;
    }
    .channel-card .stat-label {
        font-size: 0.7rem;
        color: #8892b0;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    /* Section header */
    .section-header {
        font-family: 'DM Sans', sans-serif;
        font-size: 1.1rem;
        font-weight: 700;
        color: #ccd6f6;
        margin-top: 1.2rem;
        margin-bottom: 0.3rem;
        padding-bottom: 0.3rem;
        border-bottom: 2px solid #e63946;
    }

    /* Compact ranking list */
    .rank-item {
        display: flex;
        align-items: center;
        padding: 8px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.04);
    }
    .rank-item:last-child { border-bottom: none; }
    .rank-pos {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        color: #8892b0;
        width: 28px;
        flex-shrink: 0;
    }
    .rank-name {
        flex-grow: 1;
        color: #ccd6f6;
        font-size: 0.9rem;
        font-weight: 500;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        padding-right: 8px;
    }
    .rank-cat {
        font-size: 0.7rem;
        color: #8892b0;
        display: block;
        font-weight: 400;
    }
    .rank-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.9rem;
        color: #e63946;
        font-weight: 500;
        flex-shrink: 0;
    }

    /* Category row */
    .cat-item {
        display: flex;
        align-items: center;
        padding: 7px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.04);
    }
    .cat-item:last-child { border-bottom: none; }
    .cat-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        flex-shrink: 0;
        margin-right: 10px;
    }
    .cat-name {
        flex-grow: 1;
        color: #ccd6f6;
        font-size: 0.85rem;
    }
    .cat-count {
        font-size: 0.75rem;
        color: #8892b0;
        display: block;
        font-weight: 400;
    }
    .cat-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.85rem;
        color: #e63946;
        font-weight: 500;
        flex-shrink: 0;
    }

    /* Divider */
    .custom-divider {
        border: none;
        height: 1px;
        background: linear-gradient(to right, transparent, rgba(230, 57, 70, 0.3), transparent);
        margin: 1.2rem 0;
    }

    /* Hide Streamlit chrome */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ── Plotly defaults (compact for mobile) ──
PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans", color="#8892b0", size=11),
    margin=dict(l=30, r=10, t=35, b=50),
)

CATEGORY_COLORS = {
    "Hockey": "#e63946",
    "Space": "#457b9d",
    "Miniature Painting": "#e9c46a",
    "Science & Education": "#2a9d8f",
    "Warhammer Lore & Gaming": "#9b5de5",
    "Gaming": "#f77f00",
    "TCG": "#06d6a0",
    "History": "#d4a373",
    "Neurodiversity": "#ff6b8a",
    "Urban Planning & Transit": "#48cae4",
    "GIS & Cartography": "#80ed99",
    "Programming & Data": "#72efdd",
    "Other": "#6c757d",
    "Unknown": "#495057",
}

# ── Load data ──
@st.cache_data
def load_data():
    df = pd.read_csv("youtube_subscriptions_analysis.csv")
    bin_cols = [c for c in df.columns if " - " in c and "channel" not in c]
    return df, bin_cols

df, bin_cols = load_data()

# ── Header (compact) ──
st.markdown("## 📺 YT Dashboard")

# ── Quick stats ──
c1, c2, c3 = st.columns(3)
c1.metric("Subs", len(df))
c2.metric("Watched", f"{df['videos_watched_year'].sum():,}")
active = len(df[df["videos_watched_year"] > 0])
c3.metric("Active", f"{active}/{len(df)}")


# ══════════════════════════════════════════════
# CHANNEL EXPLORER (the main feature on mobile)
# ══════════════════════════════════════════════

st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-header">Channel Explorer</p>', unsafe_allow_html=True)

# Dropdown: watched channels first, then unwatched
watched = (
    df[df["videos_watched_year"] > 0]
    .sort_values("videos_watched_year", ascending=False)["channel_name"]
    .tolist()
)
unwatched = (
    df[df["videos_watched_year"] == 0]
    .sort_values("channel_name")["channel_name"]
    .tolist()
)
channel_list = watched + ["───── Not watched ─────"] + unwatched

selected = st.selectbox("Pick a channel", channel_list, index=0, label_visibility="collapsed")

if selected and "─────" not in selected:
    ch = df[df["channel_name"] == selected].iloc[0]

    watch_ratio = (
        f"{(ch['videos_watched_year'] / ch['videos_published_year'] * 100):.0f}%"
        if ch["videos_published_year"] > 0
        else "N/A"
    )

    # Channel info card
    st.markdown(f"""
    <div class="channel-card">
        <h2>{ch['channel_name']}</h2>
        <span class="category-badge">{ch['category']}</span>
        <div class="tags">🏷️ {ch['tags'] if pd.notna(ch['tags']) and ch['tags'] else 'No tags'}</div>
        <div class="stats-row">
            <div class="stat">
                <div class="stat-value">{ch['videos_published_year']:,}</div>
                <div class="stat-label">Published</div>
            </div>
            <div class="stat">
                <div class="stat-value">{ch['videos_watched_year']:,}</div>
                <div class="stat-label">Watched</div>
            </div>
            <div class="stat">
                <div class="stat-value">{watch_ratio}</div>
                <div class="stat-label">Watch Rate</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Monthly publishing chart (compact)
    ch_bins = ch[bin_cols].values.tolist()[::-1]
    ch_labels = bin_cols[::-1]
    # Shorten labels for mobile (e.g., "Mar 21 - Apr 20" → "Mar 21")
    short_labels = [lbl.split(" - ")[0] for lbl in ch_labels]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=short_labels,
        y=ch_bins,
        marker_color=CATEGORY_COLORS.get(ch["category"], "#6c757d"),
        text=ch_bins,
        textposition="outside",
        textfont=dict(size=9),
        hovertemplate="<b>%{x}</b><br>Videos: %{y}<extra></extra>",
    ))

    fig.update_layout(
        **PLOT_LAYOUT,
        title="Monthly Publishing",
        title_font_size=13,
        xaxis=dict(tickangle=-60, tickfont=dict(size=9)),
        yaxis=dict(
            title="",
            gridcolor="rgba(255,255,255,0.05)",
            showticklabels=True,
        ),
        showlegend=False,
        height=280,
    )
    st.plotly_chart(fig, use_container_width=True)


# ══════════════════════════════════════════════
# TOP WATCHED CHANNELS (compact list)
# ══════════════════════════════════════════════

st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-header">Top 10 Watched</p>', unsafe_allow_html=True)

top10 = df[df["videos_watched_year"] > 0].head(10)
rank_html = ""
for i, (_, row) in enumerate(top10.iterrows(), 1):
    rank_html += f"""
    <div class="rank-item">
        <span class="rank-pos">{i}.</span>
        <span class="rank-name">
            {row['channel_name']}
            <span class="rank-cat">{row['category']}</span>
        </span>
        <span class="rank-value">{row['videos_watched_year']}</span>
    </div>
    """

st.markdown(rank_html, unsafe_allow_html=True)


# ══════════════════════════════════════════════
# TOP CATEGORIES (compact list)
# ══════════════════════════════════════════════

st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-header">Watched by Category</p>', unsafe_allow_html=True)

cat_summary = (
    df.groupby("category")
    .agg(
        channels=("channel_name", "count"),
        watched=("videos_watched_year", "sum"),
    )
    .reset_index()
    .sort_values("watched", ascending=False)
)

# Only show categories with at least 1 watch
cat_watched = cat_summary[cat_summary["watched"] > 0]

cat_html = ""
for _, row in cat_watched.iterrows():
    color = CATEGORY_COLORS.get(row["category"], "#6c757d")
    cat_html += f"""
    <div class="cat-item">
        <span class="cat-dot" style="background: {color};"></span>
        <span class="cat-name">
            {row['category']}
            <span class="cat-count">{row['channels']} channels</span>
        </span>
        <span class="cat-value">{row['watched']}</span>
    </div>
    """

st.markdown(cat_html, unsafe_allow_html=True)
