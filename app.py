"""Explore how tariff announcements relate to trade, markets, currencies, and inflation."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


DATA_DIR = Path(__file__).parent / "data"
FILES = {
    "tariffs": "tariff_timeline.csv",
    "markets": "stock_market_reaction.csv",
    "sectors": "sector_impact.csv",
    "currencies": "currency_impact.csv",
    "inflation": "inflation_response.csv",
    "trade": "trade_volume_annual.csv",
}
COLORS = {
    "ink": "#18212f",
    "muted": "#667085",
    "blue": "#4f46e5",
    "teal": "#0eaa84",
    "coral": "#f36f56",
    "amber": "#e9a23b",
    "purple": "#9858d6",
}
PALETTE = [COLORS["blue"], COLORS["teal"], COLORS["coral"], COLORS["amber"], "#168cbd", COLORS["purple"]]

st.set_page_config(page_title="TradeScope | Tariff Impact Monitor", page_icon="◈", layout="wide")


@st.cache_data(show_spinner=False)
def load_data(filename: str) -> pd.DataFrame:
    """Load a project dataset and parse its date column when present."""
    path = DATA_DIR / filename
    if not path.is_file():
        path = DATA_DIR.parent / filename
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")
    frame = pd.read_csv(path, low_memory=False)
    if "date" in frame.columns:
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    return frame


def money(value: float) -> str:
    if pd.isna(value):
        return "—"
    if abs(value) >= 1_000_000_000_000:
        return f"${value / 1_000_000_000_000:,.1f}T"
    if abs(value) >= 1_000_000_000:
        return f"${value / 1_000_000_000:,.1f}B"
    return f"${value:,.0f}"


def filtered_dates(frame: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    if "date" not in frame.columns:
        return frame.copy()
    return frame.loc[frame["date"].between(start, end)].copy()


def chart_layout(fig: go.Figure, height: int = 330) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=18, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=COLORS["muted"], size=12),
        legend=dict(orientation="h", y=1.12, x=0),
        hoverlabel=dict(bgcolor="white", font_color=COLORS["ink"]),
    )
    fig.update_xaxes(showgrid=False, linecolor="#e8ebf0")
    fig.update_yaxes(gridcolor="#edf0f4", zerolinecolor="#d8dde5")
    return fig


def metric(label: str, value: str, note: str, color: str = COLORS["blue"]) -> None:
    st.markdown(
        f"""<div class="metric-card" style="--metric-accent:{color}">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note"><span style="color:{color}">●</span> {note}</div>
        </div>""",
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner="Loading trade and market datasets…")
def load_all() -> dict[str, pd.DataFrame]:
    return {key: load_data(filename) for key, filename in FILES.items()}


st.markdown(
    """<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: linear-gradient(135deg,#f5f7ff 0%,#f4fbf8 55%,#fff8f2 100%); }
    [data-testid="stSidebar"] { background: linear-gradient(180deg,#172554 0%,#312e81 54%,#174b67 100%); }
    [data-testid="stSidebar"] * { color: #e8edf5; }
    [data-testid="stSidebar"] [data-baseweb="select"] * { color: #18212f; }
    .block-container { max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem; }
    .brand { font: 800 1.05rem Manrope, sans-serif; letter-spacing: .03em; color: #fff; }
    .brand span { color: #a5f3fc; }
    .hero { padding: 1.6rem 1.8rem; border-radius: 18px; color: white;
        background: linear-gradient(115deg,#312e81 0%,#4f46e5 48%,#0eaa84 115%);
        box-shadow: 0 12px 30px rgba(79,70,229,.18);
        margin-bottom: 1.35rem; }
    .hero h1 { font: 800 1.8rem Manrope, sans-serif; margin: .25rem 0 .45rem; color: white; }
    .hero p { color: #d3dded; margin: 0; font-size: .96rem; }
    .eyebrow { text-transform: uppercase; letter-spacing: .12em; font-weight: 700;
        font-size: .68rem; color: #b7f4e3; }
    .metric-card { background: white; border: 1px solid #e6e9f4; border-top: 4px solid var(--metric-accent);
        border-radius: 14px; padding: 1rem 1.1rem; min-height: 122px;
        box-shadow: 0 6px 18px rgba(42,49,102,.07); }
    .metric-label { font-size: .78rem; color: #667085; font-weight: 600; }
    .metric-value { font: 800 1.55rem Manrope, sans-serif; color: #18212f; margin: .38rem 0; }
    .metric-note { font-size: .74rem; color: #7a8494; }
    .section-title { font: 700 1.1rem Manrope, sans-serif; color: #18212f; }
    .caption { color: #7a8494; font-size: .82rem; }
    div[data-testid="stDataFrame"] { border: 1px solid #e9edf3; border-radius: 12px; }
    div[data-baseweb="tab-list"] { gap: .45rem; }
    button[data-baseweb="tab"][aria-selected="true"] { color: #4f46e5; border-bottom-color: #4f46e5; }
    div.stButton > button, div.stDownloadButton > button {
        border: 0; border-radius: 10px; color: white;
        background: linear-gradient(100deg,#4f46e5,#0eaa84); font-weight: 700;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        color: white; border: 0; filter: brightness(1.06);
    }
    </style>""",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown('<div class="brand">◈ <span>TRADE</span>SCOPE</div>', unsafe_allow_html=True)
    st.caption("GLOBAL TRADE & MARKET INTELLIGENCE")
    st.divider()
    page = st.radio(
        "WORKSPACE",
        ["Overview", "Markets & sectors", "Tariff timeline", "Trade & inflation"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("**Analysis window**")

try:
    data = load_all()
except (FileNotFoundError, pd.errors.ParserError, UnicodeDecodeError) as error:
    st.error(f"Could not load a project dataset: {error}")
    st.stop()

all_dates = pd.concat(
    [frame["date"].dropna() for frame in data.values() if "date" in frame.columns],
    ignore_index=True,
)
if all_dates.empty:
    st.error("No valid dates were found in the project datasets.")
    st.stop()

minimum_date, maximum_date = all_dates.min().normalize(), all_dates.max().normalize()
with st.sidebar:
    selected_dates = st.date_input(
        "Date range",
        value=(minimum_date.date(), maximum_date.date()),
        min_value=minimum_date.date(),
        max_value=maximum_date.date(),
    )
    if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
    else:
        start_date = end_date = selected_dates
    start, end = pd.Timestamp(start_date), pd.Timestamp(end_date)
    if start > end:
        st.warning("Start date must be on or before end date.")
        st.stop()
    st.caption(f"Data available: {minimum_date:%b %Y} – {maximum_date:%b %Y}")
    with st.expander("About these datasets"):
        st.write("Six local CSV datasets covering tariff actions, market indices, sectors, currencies, trade, and inflation.")
        st.caption("Data is read from the project's data folder. Nothing is uploaded.")

markets = filtered_dates(data["markets"], start, end)
sectors = filtered_dates(data["sectors"], start, end)
tariffs = filtered_dates(data["tariffs"], start, end)
currencies = filtered_dates(data["currencies"], start, end)
inflation = filtered_dates(data["inflation"], start, end)

st.markdown(
    """<div class="hero"><div class="eyebrow">TRADE POLICY • MARKET RESPONSE • MACROECONOMICS</div>
    <h1>See the ripple effects of trade policy.</h1>
    <p>Explore tariff actions alongside market, sector, currency, trade, and inflation signals.</p></div>""",
    unsafe_allow_html=True,
)

if page == "Overview":
    selected_country = st.selectbox(
        "Market region",
        ["All regions"] + sorted(markets["country"].dropna().unique().tolist()),
        label_visibility="collapsed",
    )
    market_view = markets if selected_country == "All regions" else markets.loc[markets["country"] == selected_country]
    event_count = len(tariffs)
    affected_trade = pd.to_numeric(tariffs["estimated_trade_value_usd_bn"], errors="coerce").sum()
    avg_return = pd.to_numeric(market_view["daily_return_pct"], errors="coerce").mean()
    event_share = 100 * tariffs["retaliation"].astype(str).str.lower().eq("true").mean() if event_count else 0

    cols = st.columns(4)
    with cols[0]:
        metric("Tariff actions", f"{event_count:,}", "within selected period")
    with cols[1]:
        metric("Trade affected", money(affected_trade * 1_000_000_000), "estimated annual value", COLORS["teal"])
    with cols[2]:
        metric("Retaliatory actions", f"{event_share:.0f}%", "share of tariff actions", "#d18b36")
    with cols[3]:
        metric("Avg. daily index return", f"{avg_return:+.2f}%" if pd.notna(avg_return) else "—", "selected market data", COLORS["teal"])

    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([1.55, 1])
    with left:
        st.markdown('<div class="section-title">Market performance</div>', unsafe_allow_html=True)
        index_options = sorted(market_view["index_name"].dropna().unique().tolist())
        if index_options:
            index_name = st.selectbox("Benchmark", index_options, label_visibility="collapsed", key="overview_index")
            trend = market_view.loc[market_view["index_name"] == index_name].sort_values("date")
            fig = px.line(trend, x="date", y="indexed_to_100", color="index_name", labels={
                "date": "", "indexed_to_100": "Indexed performance", "index_name": "Index"
            }, color_discrete_sequence=PALETTE)
            event_dates = tariffs["date"].dropna().drop_duplicates()
            if not trend.empty and not event_dates.empty:
                nearest = pd.merge_asof(
                    pd.DataFrame({"date": event_dates.sort_values()}),
                    trend[["date", "indexed_to_100"]].dropna().sort_values("date"),
                    on="date",
                    direction="nearest",
                    tolerance=pd.Timedelta(days=3),
                ).dropna()
                if not nearest.empty:
                    fig.add_trace(go.Scatter(
                        x=nearest["date"], y=nearest["indexed_to_100"], mode="markers",
                        marker=dict(color="#e79a3b", size=8, symbol="diamond"),
                        name="Tariff action", hovertemplate="%{x|%d %b %Y}<extra>Tariff action</extra>",
                    ))
            st.plotly_chart(chart_layout(fig), use_container_width=True)
        else:
            st.info("No market observations in this date range.")
    with right:
        st.markdown('<div class="section-title">Tariff actions by type</div>', unsafe_allow_html=True)
        if not tariffs.empty:
            by_type = tariffs["type"].value_counts().rename_axis("Action type").reset_index(name="Actions")
            fig = px.bar(by_type, x="Actions", y="Action type", orientation="h", text="Actions",
                         color_discrete_sequence=PALETTE)
            fig.update_traces(textposition="outside", cliponaxis=False)
            st.plotly_chart(chart_layout(fig, 330), use_container_width=True)
        else:
            st.info("No tariff actions in this date range.")

    left, right = st.columns([1, 1])
    with left:
        st.markdown('<div class="section-title">Sector performance</div>', unsafe_allow_html=True)
        if not sectors.empty:
            latest = sectors.sort_values("date").groupby(["sector", "ticker"], as_index=False).tail(1)
            fig = px.bar(latest.sort_values("indexed_to_100"), x="indexed_to_100", y="sector",
                         color="tariff_sensitivity", orientation="h",
                         labels={"indexed_to_100": "Indexed to 100", "sector": ""},
                         color_discrete_map={"High": COLORS["coral"], "Medium": COLORS["amber"], "Low": COLORS["teal"]})
            st.plotly_chart(chart_layout(fig, 300), use_container_width=True)
        else:
            st.info("No sector observations in this date range.")
    with right:
        st.markdown('<div class="section-title">Latest tariff actions</div>', unsafe_allow_html=True)
        recent = tariffs.sort_values("date", ascending=False).head(6)
        if not recent.empty:
            display = recent[["date", "imposing_country", "target_country", "sector", "type", "tariff_rate_pct"]].copy()
            display["date"] = display["date"].dt.strftime("%d %b %Y")
            display = display.rename(columns={"imposing_country": "From", "target_country": "To", "tariff_rate_pct": "Rate %"})
            st.dataframe(display, hide_index=True, use_container_width=True)
        else:
            st.info("No tariff actions in this date range.")

elif page == "Markets & sectors":
    st.markdown('<div class="section-title">Market & sector response</div>', unsafe_allow_html=True)
    market_tab, sector_tab, currency_tab = st.tabs(["Stock indices", "Sectors", "Currencies"])
    with market_tab:
        options = sorted(markets["index_name"].dropna().unique().tolist())
        if options:
            selected = st.selectbox("Index", options)
            view = markets.loc[markets["index_name"] == selected].sort_values("date")
            fig = px.line(view, x="date", y="daily_return_pct", labels={"date": "", "daily_return_pct": "Daily return (%)"},
                          color_discrete_sequence=PALETTE)
            fig.add_hline(y=0, line_dash="dot", line_color="#98a2b3")
            st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
            st.dataframe(view[["date", "country", "index_name", "close", "daily_return_pct", "weekly_return_pct", "volatility_20d", "tariff_event_nearby"]].sort_values("date", ascending=False).head(250),
                         hide_index=True, use_container_width=True)
        else:
            st.info("No stock index observations for this date range.")
    with sector_tab:
        options = sorted(sectors["sector"].dropna().unique().tolist())
        if options:
            selected = st.multiselect("Sectors", options, default=options[:4])
            view = sectors.loc[sectors["sector"].isin(selected)]
            fig = px.line(view, x="date", y="indexed_to_100", color="sector",
                          labels={"date": "", "indexed_to_100": "Indexed performance"},
                          color_discrete_sequence=PALETTE)
            st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
            st.dataframe(view.sort_values("date", ascending=False).head(250), hide_index=True, use_container_width=True)
        else:
            st.info("No sector observations for this date range.")
    with currency_tab:
        options = sorted(currencies["currency"].dropna().unique().tolist())
        if options:
            selected = st.multiselect("Currencies", options, default=options[:5])
            view = currencies.loc[currencies["currency"].isin(selected)]
            fig = px.line(view, x="date", y="pct_change_1d", color="currency",
                          labels={"date": "", "pct_change_1d": "Daily change (%)"},
                          color_discrete_sequence=PALETTE)
            st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
            st.dataframe(view.sort_values("date", ascending=False).head(250), hide_index=True, use_container_width=True)
        else:
            st.info("No currency observations for this date range.")

elif page == "Tariff timeline":
    st.markdown('<div class="section-title">Tariff action register</div>', unsafe_allow_html=True)
    if not tariffs.empty:
        filters = st.columns(3)
        with filters[0]:
            impose = st.multiselect("Imposing country", sorted(tariffs["imposing_country"].dropna().unique()))
        with filters[1]:
            target = st.multiselect("Target", sorted(tariffs["target_country"].dropna().unique()))
        with filters[2]:
            action_types = st.multiselect("Action type", sorted(tariffs["type"].dropna().unique()))
        view = tariffs.copy()
        if impose:
            view = view.loc[view["imposing_country"].isin(impose)]
        if target:
            view = view.loc[view["target_country"].isin(target)]
        if action_types:
            view = view.loc[view["type"].isin(action_types)]
        st.success(f"Filters applied — showing {len(view):,} tariff actions.")
        chart_data = view.assign(
            _trade_value=pd.to_numeric(view["estimated_trade_value_usd_bn"], errors="coerce").fillna(0)
        )
        chart = px.scatter(chart_data, x="date", y="tariff_rate_pct", color="imposing_country",
                           size="_trade_value", size_max=22, hover_name="sector",
                           hover_data=["target_country", "type", "legal_basis", "estimated_trade_value_usd_bn"],
                           labels={"date": "", "tariff_rate_pct": "Tariff rate (%)", "imposing_country": "Imposing"},
                           color_discrete_sequence=PALETTE)
        st.plotly_chart(chart_layout(chart, 350), use_container_width=True)
        cols = ["date", "imposing_country", "target_country", "sector", "type", "tariff_rate_pct",
                "prev_rate_pct", "tariff_rate_delta", "estimated_trade_value_usd_bn", "retaliation", "legal_basis", "notes", "source"]
        st.dataframe(view[cols].sort_values("date", ascending=False), hide_index=True, use_container_width=True)
        if st.download_button("Download filtered actions", view[cols].to_csv(index=False).encode("utf-8"),
                              file_name="tariff_actions.csv", mime="text/csv"):
            st.success(f"Export ready — {len(view):,} tariff actions downloaded.")
    else:
        st.info("No tariff actions for the selected date range.")

else:
    st.markdown('<div class="section-title">Trade & inflation indicators</div>', unsafe_allow_html=True)
    trade_tab, inflation_tab = st.tabs(["Annual trade", "Inflation"])
    with trade_tab:
        trade = data["trade"].copy()
        trade["year"] = pd.to_numeric(trade["year"], errors="coerce")
        trade = trade.loc[trade["year"].between(start.year, end.year)]
        countries = sorted(trade["country"].dropna().unique().tolist())
        selected_countries = st.multiselect("Countries", countries, default=countries[:5])
        indicators = sorted(trade["indicator_name"].dropna().unique().tolist())
        selected_indicator = st.selectbox("Indicator", indicators) if indicators else None
        view = trade.loc[trade["country"].isin(selected_countries)]
        if selected_indicator:
            view = view.loc[view["indicator_name"] == selected_indicator]
        if not view.empty:
            fig = px.line(view, x="year", y="value", color="country", markers=True,
                          labels={"year": "", "value": "Value (USD)", "country": "Country"},
                          color_discrete_sequence=PALETTE)
            st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
            st.dataframe(view.sort_values("year", ascending=False), hide_index=True, use_container_width=True)
        else:
            st.info("No trade observations match the selected filters.")
    with inflation_tab:
        view = filtered_dates(inflation, start, end)
        countries = sorted(view["country"].dropna().unique().tolist())
        selected_country = st.selectbox("Country", countries) if countries else None
        if selected_country:
            view = view.loc[view["country"] == selected_country]
            metrics = sorted(view["metric"].dropna().unique().tolist())
            selected_metric = st.selectbox("Measure", metrics) if metrics else None
            if selected_metric:
                view = view.loc[view["metric"] == selected_metric]
                categories = sorted(view["category"].dropna().unique().tolist())
                selected_category = st.selectbox("Category", categories) if categories else None
                if selected_category:
                    view = view.loc[view["category"] == selected_category]
                if not view.empty:
                    fig = px.line(view, x="date", y="value", color="series_label",
                                  labels={"date": "", "value": "Index value", "series_label": "Series"},
                                  color_discrete_sequence=PALETTE)
                    st.plotly_chart(chart_layout(fig, 390), use_container_width=True)
                    st.dataframe(view.sort_values("date", ascending=False), hide_index=True, use_container_width=True)
                else:
                    st.info("No inflation observations match the selected filters.")
        else:
            st.info("No inflation observations in this date range.")

st.divider()
st.markdown(
    '<div class="caption">TradeScope · Local dataset explorer · Associations shown are descriptive and do not establish causation.</div>',
    unsafe_allow_html=True,
)