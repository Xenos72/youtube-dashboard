import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ── Page config ──
st.set_page_config(
    page_title="YouTube Subscriptions Dashboard",
    page_icon="📺",
    layout="wide"
)

# ── Custom CSS for a clean, editorial look ──
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,wght@0,400;0,500;0,700&family=JetBrains+Mono:wght@400;500&display=swap');

    /* Global font */
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 16px 20px;
    }
    [data-testid="stMetric"] label {
        color: #8892b0 !important;
        font-size: 0.8rem !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    [data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #ccd6f6 !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 1.8rem !important;
    }

    /* Section headers */
    .section-header {
        font-family: 'DM Sans', sans-serif;
        font-size: 1.3rem;
        font-weight: 700;
        color: #ccd6f6;
        margin-top: 2rem;
        margin-bottom: 0.5rem;
        padding-bottom: 0.4rem;
        border-bottom: 2px solid #e63946;
    }

    /* Channel detail card */
    .channel-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 1rem;
    }
    .channel-card h2 {
        margin: 0 0 4px 0;
        color: #ccd6f6;
        font-size: 1.5rem;
    }
    .channel-card .category-badge {
        display: inline-block;
        background: #e63946;
        color: white;
        padding: 3px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 500;
        margin-bottom: 8px;
    }
    .channel-card .tags {
        color: #8892b0;
        font-size: 0.85rem;
        margin-top: 6px;
    }
    .channel-card .stats-row {
        display: flex;
        gap: 32px;
        margin-top: 16px;
    }
    .channel-card .stat {
        text-align: center;
    }
    .channel-card .stat-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.6rem;
        font-weight: 700;
        color: #ccd6f6;
    }
    .channel-card .stat-label {
        font-size: 0.75rem;
        color: #8892b0;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Divider */
    .custom-divider {
        border: none;
        height: 1px;
        background: linear-gradient(to right, transparent, rgba(230, 57, 70, 0.3), transparent);
        margin: 2rem 0;
    }

    /* Hide default Streamlit footer and hamburger */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Plotly chart backgrounds — handled in chart config */
</style>
""", unsafe_allow_html=True)

# ── Plotly theme defaults ──
PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans", color="#8892b0"),
    margin=dict(l=40, r=20, t=40, b=40),
)

# Category color palette — consistent across all charts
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

    # Identify the 30-day bin columns (they contain " - ")
    bin_cols = [c for c in df.columns if " - " in c and "channel" not in c]

    return df, bin_cols

df, bin_cols = load_data()

# ── Header ──
st.markdown("# 📺 YouTube Subscriptions Dashboard")
st.markdown(
    "*An overview of my YouTube subscriptions, viewing habits, "
    "and channel activity over the past 12 months.*"
)
st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)


# ══════════════════════════════════════════════
# SECTION 1: Overview metrics
# ══════════════════════════════════════════════

col1, col2, col3, col4 = st.columns(4)
col1.metric("Subscriptions", len(df))
col2.metric("Videos Published", f"{df['videos_published_year'].sum():,}")
col3.metric("Videos Watched", f"{df['videos_watched_year'].sum():,}")

active_channels = len(df[df["videos_watched_year"] > 0])
col4.metric("Channels Watched", f"{active_channels} / {len(df)}")


# ══════════════════════════════════════════════
# SECTION 2: Category breakdowns
# ══════════════════════════════════════════════

st.markdown('<p class="section-header">Categories Overview</p>', unsafe_allow_html=True)

# Build a category summary DataFrame
cat_summary = (
    df.groupby("category")
    .agg(
        channels=("channel_name", "count"),
        published=("videos_published_year", "sum"),
        watched=("videos_watched_year", "sum"),
    )
    .reset_index()
    .sort_values("watched", ascending=False)
)

col_left, col_right = st.columns(2)

# ── Treemap: subscriptions by category, sized by watched ──
with col_left:
    # For the treemap, we only include channels with at least 1 watch
    # so the sizing is meaningful
    treemap_df = df[df["videos_watched_year"] > 0].copy()

    fig_tree = px.treemap(
        treemap_df,
        path=["category", "channel_name"],
        values="videos_watched_year",
        color="category",
        color_discrete_map=CATEGORY_COLORS,
        title="Where Your Watch Time Goes",
    )
    fig_tree.update_layout(**PLOT_LAYOUT, title_font_size=15)
    fig_tree.update_traces(
        textinfo="label+value",
        hovertemplate="<b>%{label}</b><br>Videos watched: %{value}<extra></extra>",
    )
    st.plotly_chart(fig_tree, use_container_width=True)

# ── Horizontal bar chart: watched by category ──
with col_right:
    fig_cat = go.Figure()

    fig_cat.add_trace(go.Bar(
        y=cat_summary["category"],
        x=cat_summary["watched"],
        orientation="h",
        marker_color=[CATEGORY_COLORS.get(c, "#6c757d") for c in cat_summary["category"]],
        text=cat_summary["watched"],
        textposition="auto",
        hovertemplate="<b>%{y}</b><br>Videos watched: %{x}<br>Channels: %{customdata}<extra></extra>",
        customdata=cat_summary["channels"],
    ))

    fig_cat.update_layout(
        **PLOT_LAYOUT,
        title="Videos Watched by Category",
        title_font_size=15,
        yaxis=dict(autorange="reversed"),
        xaxis=dict(title="Videos watched", gridcolor="rgba(255,255,255,0.05)"),
        showlegend=False,
        height=450,
    )
    st.plotly_chart(fig_cat, use_container_width=True)


# ══════════════════════════════════════════════
# SECTION 3: Top channels
# ══════════════════════════════════════════════

st.markdown('<p class="section-header">Top Channels by Videos Watched</p>', unsafe_allow_html=True)

top_n = st.slider("Number of channels to show", 5, 30, 15, key="top_slider")
top_df = df.head(top_n).copy()

fig_top = go.Figure()

fig_top.add_trace(go.Bar(
    x=top_df["channel_name"],
    y=top_df["videos_watched_year"],
    marker_color=[CATEGORY_COLORS.get(c, "#6c757d") for c in top_df["category"]],
    text=top_df["videos_watched_year"],
    textposition="auto",
    hovertemplate=(
        "<b>%{x}</b><br>"
        "Watched: %{y}<br>"
        "Published: %{customdata[0]}<br>"
        "Category: %{customdata[1]}<extra></extra>"
    ),
    customdata=list(zip(top_df["videos_published_year"], top_df["category"])),
))

fig_top.update_layout(
    **PLOT_LAYOUT,
    xaxis=dict(tickangle=-45),
    yaxis=dict(title="Videos watched", gridcolor="rgba(255,255,255,0.05)"),
    showlegend=False,
    height=420,
)
st.plotly_chart(fig_top, use_container_width=True)


# ══════════════════════════════════════════════
# SECTION 4: Published vs Watched scatter
# ══════════════════════════════════════════════

st.markdown('<p class="section-header">Engagement: Published vs Watched</p>', unsafe_allow_html=True)
st.markdown(
    "*Channels in the top-left publish a lot but you watch very little. "
    "Channels in the bottom-right are high-engagement relative to their output.*"
)

scatter_df = df[df["videos_published_year"] > 0].copy()

fig_scatter = px.scatter(
    scatter_df,
    x="videos_published_year",
    y="videos_watched_year",
    color="category",
    color_discrete_map=CATEGORY_COLORS,
    hover_name="channel_name",
    hover_data={
        "videos_published_year": True,
        "videos_watched_year": True,
        "category": True,
        "videos_published_year": ":.0f",
        "videos_watched_year": ":.0f",
    },
    title="",
    size_max=12,
)

fig_scatter.update_traces(marker=dict(size=9, line=dict(width=1, color="rgba(0,0,0,0.3)")))
fig_scatter.update_layout(
    **PLOT_LAYOUT,
    xaxis=dict(title="Videos published (past year)", gridcolor="rgba(255,255,255,0.05)"),
    yaxis=dict(title="Videos watched (past year)", gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(title="Category", font_size=11),
    height=500,
)
st.plotly_chart(fig_scatter, use_container_width=True)


# ══════════════════════════════════════════════
# SECTION 5: Publishing activity over time (stacked)
# ══════════════════════════════════════════════

st.markdown('<p class="section-header">Publishing Activity Over Time</p>', unsafe_allow_html=True)

# Aggregate by category across the 30-day bins
time_data = df.groupby("category")[bin_cols].sum()
# Reverse columns so oldest is on the left
time_data = time_data[bin_cols[::-1]]

fig_time = go.Figure()
for cat in time_data.index:
    fig_time.add_trace(go.Bar(
        x=time_data.columns,
        y=time_data.loc[cat],
        name=cat,
        marker_color=CATEGORY_COLORS.get(cat, "#6c757d"),
    ))

fig_time.update_layout(
    **PLOT_LAYOUT,
    barmode="stack",
    xaxis=dict(title="Period", tickangle=-45),
    yaxis=dict(title="Videos published", gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(title="Category", font_size=11),
    height=450,
)
st.plotly_chart(fig_time, use_container_width=True)


# ══════════════════════════════════════════════
# SECTION 6: Channel Explorer
# ══════════════════════════════════════════════

st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-header">Channel Explorer</p>', unsafe_allow_html=True)

# Build a sorted list for the dropdown: watched channels first, then alphabetical
watched_channels = (
    df[df["videos_watched_year"] > 0]
    .sort_values("videos_watched_year", ascending=False)["channel_name"]
    .tolist()
)
unwatched_channels = (
    df[df["videos_watched_year"] == 0]
    .sort_values("channel_name")["channel_name"]
    .tolist()
)
channel_list = watched_channels + ["───── Not watched in past year ─────"] + unwatched_channels

selected_channel = st.selectbox(
    "Pick a channel",
    channel_list,
    index=0,
)

# Skip the separator label
if selected_channel and "─────" not in selected_channel:
    ch = df[df["channel_name"] == selected_channel].iloc[0]

    # ── Channel info card ──
    watch_ratio = (
        f"{(ch['videos_watched_year'] / ch['videos_published_year'] * 100):.0f}%"
        if ch["videos_published_year"] > 0
        else "N/A"
    )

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

    # ── Monthly publishing chart for this channel ──
    ch_bins = ch[bin_cols].values.tolist()
    ch_bin_labels = bin_cols[::-1]  # oldest first
    ch_bins_reversed = ch_bins[::-1]

    fig_ch = go.Figure()

    fig_ch.add_trace(go.Bar(
        x=ch_bin_labels,
        y=ch_bins_reversed,
        marker_color=CATEGORY_COLORS.get(ch["category"], "#6c757d"),
        text=ch_bins_reversed,
        textposition="auto",
        hovertemplate="<b>%{x}</b><br>Videos: %{y}<extra></extra>",
    ))

    # ── Add category average as a reference line ──
    same_cat = df[df["category"] == ch["category"]]
    cat_avg_bins = same_cat[bin_cols].mean().values.tolist()[::-1]

    fig_ch.add_trace(go.Scatter(
        x=ch_bin_labels,
        y=cat_avg_bins,
        mode="lines+markers",
        name=f"{ch['category']} avg",
        line=dict(color="rgba(255,255,255,0.35)", width=2, dash="dash"),
        marker=dict(size=5),
        hovertemplate="<b>%{x}</b><br>Category avg: %{y:.1f}<extra></extra>",
    ))

    fig_ch.update_layout(
        **PLOT_LAYOUT,
        title=f"Publishing Activity: {ch['channel_name']}",
        title_font_size=15,
        xaxis=dict(tickangle=-45),
        yaxis=dict(title="Videos published", gridcolor="rgba(255,255,255,0.05)"),
        legend=dict(font_size=11),
        height=380,
    )
    st.plotly_chart(fig_ch, use_container_width=True)

    # ── Comparison to category ──
    cat_avg_published = same_cat["videos_published_year"].mean()
    cat_avg_watched = same_cat["videos_watched_year"].mean()

    col_a, col_b = st.columns(2)
    with col_a:
        diff_pub = ch["videos_published_year"] - cat_avg_published
        direction = "above" if diff_pub >= 0 else "below"
        st.metric(
            f"vs {ch['category']} Avg (Published)",
            f"{ch['videos_published_year']:,}",
            f"{diff_pub:+,.0f} {direction} avg ({cat_avg_published:,.0f})",
        )
    with col_b:
        diff_watch = ch["videos_watched_year"] - cat_avg_watched
        direction = "above" if diff_watch >= 0 else "below"
        st.metric(
            f"vs {ch['category']} Avg (Watched)",
            f"{ch['videos_watched_year']:,}",
            f"{diff_watch:+,.0f} {direction} avg ({cat_avg_watched:,.0f})",
        )


# ══════════════════════════════════════════════
# SECTION 7: Dead subscriptions
# ══════════════════════════════════════════════

st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-header">Subscription Cleanup Candidates</p>', unsafe_allow_html=True)
st.markdown("*Channels you subscribe to but haven't watched in the past year.*")

dead_df = (
    df[df["videos_watched_year"] == 0]
    .sort_values("videos_published_year", ascending=False)
    [["channel_name", "category", "tags", "videos_published_year"]]
    .copy()
)
dead_df.columns = ["Channel", "Category", "Tags", "Videos Published"]

st.dataframe(
    dead_df,
    use_container_width=True,
    height=400,
    hide_index=True,
)

st.markdown(
    f"*{len(dead_df)} channels with 0 videos watched. "
    f"Some may be inactive, others may just not match your current interests.*"
)
