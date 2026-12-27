import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from main import load_yahoo_snapshot

COLORS = {
    "background": "#F4F6FA",
    "surface": "#FFFFFF",
    "primary": "#172554",
    "secondary": "#64748B",
    "blue": "#2563EB",
    "green": "#16A34A",
    "red": "#DC2626",
    "border": "#E2E8F0",
}


def create_kpi_card(title: str, value: str, subtitle: str = "") -> html.Div:
    """Create a performance indicator card."""

    return html.Div(
        [
            html.P(
                title,
                style={
                    "color": COLORS["secondary"],
                    "fontSize": "13px",
                    "marginBottom": "8px",
                },
            ),
            html.H2(
                value,
                style={
                    "color": COLORS["primary"],
                    "fontSize": "25px",
                    "margin": "0",
                },
            ),
            html.P(
                subtitle,
                style={
                    "color": COLORS["secondary"],
                    "fontSize": "12px",
                    "marginTop": "8px",
                },
            ),
        ],
        style={
            "backgroundColor": COLORS["surface"],
            "border": f"1px solid {COLORS['border']}",
            "borderRadius": "10px",
            "padding": "20px",
            "flex": "1",
            "minWidth": "180px",
        },
    )


def create_error_message(message: str) -> html.Div:
    """Create a visible error message."""

    return html.Div(
        message,
        style={
            "backgroundColor": "#FEE2E2",
            "color": "#991B1B",
            "padding": "15px",
            "borderRadius": "8px",
            "marginTop": "15px",
        },
    )


def create_dashboard() -> Dash:
    """Create the MarketPulse interactive performance dashboard."""

    app = Dash(__name__)
    app.title = "MarketPulse | Dashboard"

    period_options = {
        "3 mois": "3mo",
        "6 mois": "6mo",
        "1 an": "1y",
        "2 ans": "2y",
    }

    initial_period = "1y"

    try:
        snapshot = load_yahoo_snapshot(period=initial_period)
        initial_error = None
    except Exception as exc:
        snapshot = None
        initial_error = str(exc)

    def build_figure(
        current_snapshot: dict,
        selected_tickers: list[str],
    ) -> go.Figure:
        """Build the base-100 comparison chart."""

        benchmark = current_snapshot["benchmark"]
        benchmark_ticker = benchmark["ticker"]

        instruments = current_snapshot["instruments"]

        names = {
            benchmark_ticker: benchmark["name"],
            **{instrument["ticker"]: instrument["name"] for instrument in instruments},
        }

        tickers = [benchmark_ticker] + selected_tickers

        figure = go.Figure()

        for ticker in tickers:
            points = current_snapshot["base_100"][ticker]

            figure.add_trace(
                go.Scatter(
                    x=[point["date"] for point in points],
                    y=[point["value"] for point in points],
                    mode="lines",
                    name=f"{names[ticker]} ({ticker})",
                    line={"width": 2.5},
                )
            )

        figure.update_layout(
            template="plotly_white",
            title={
                "text": "Comparaison des performances — Base 100",
                "font": {"size": 18, "color": COLORS["primary"]},
            },
            xaxis_title="Date",
            yaxis_title="Indice base 100",
            hovermode="x unified",
            legend={"orientation": "h", "y": -0.2},
            margin={"l": 40, "r": 30, "t": 70, "b": 70},
            plot_bgcolor="white",
            paper_bgcolor="white",
        )

        figure.update_yaxes(
            showgrid=True,
            gridcolor="#EDF0F5",
        )

        return figure

    def build_indicators(
        current_snapshot: dict,
        selected_tickers: list[str],
    ) -> list:
        """Build KPI cards from the current snapshot."""

        benchmark = current_snapshot["benchmark"]
        instruments = current_snapshot["instruments"]

        indicators = [
            create_kpi_card(
                f"Benchmark — {benchmark['ticker']}",
                f"{benchmark['period_return_pct']:+.2f}%",
                "Performance sur la période",
            )
        ]

        for instrument in instruments:
            ticker = instrument["ticker"]

            if ticker not in selected_tickers:
                continue

            relative = instrument["relative_performance_pts"]

            indicators.append(
                create_kpi_card(
                    f"{instrument['name']} ({ticker})",
                    f"{instrument['period_return_pct']:+.2f}%",
                    f"Performance relative : {relative:+.2f} points",
                )
            )

        if not selected_tickers:
            indicators.append(
                html.P(
                    "Sélectionnez au moins un actif.",
                    style={"color": COLORS["secondary"]},
                )
            )

        return indicators

    initial_tickers = (
        [item["ticker"] for item in snapshot["instruments"]] if snapshot else ["BNP", "SG"]
    )

    app.layout = html.Div(
        [
            # Header
            html.Div(
                [
                    html.Div(
                        [
                            html.H1(
                                "MarketPulse",
                                style={
                                    "margin": "0",
                                    "fontSize": "30px",
                                    "fontWeight": "700",
                                },
                            ),
                            html.P(
                                "Financial Performance Dashboard",
                                style={
                                    "margin": "5px 0 0",
                                    "color": "#CBD5E1",
                                    "fontSize": "14px",
                                },
                            ),
                        ]
                    ),
                    html.Div(
                        [
                            html.P(
                                "Source : Yahoo Finance",
                                style={"margin": "0"},
                            ),
                            html.P(
                                "Benchmark : CAC 40",
                                style={"margin": "5px 0 0"},
                            ),
                        ],
                        style={
                            "textAlign": "right",
                            "fontSize": "12px",
                            "color": "#CBD5E1",
                        },
                    ),
                ],
                style={
                    "backgroundColor": COLORS["primary"],
                    "color": "white",
                    "padding": "25px 35px",
                    "display": "flex",
                    "justifyContent": "space-between",
                    "alignItems": "center",
                    "flexWrap": "wrap",
                    "gap": "15px",
                },
            ),
            # Main content
            html.Div(
                [
                    html.H2(
                        "Vue d'ensemble",
                        style={"color": COLORS["primary"]},
                    ),
                    html.P(
                        "Configurez votre comparaison financière.",
                        style={"color": COLORS["secondary"]},
                    ),
                    # Period selection
                    html.Label(
                        "Période d'analyse",
                        style={"fontWeight": "600"},
                    ),
                    dcc.Dropdown(
                        id="period-selector",
                        options=[
                            {"label": label, "value": value}
                            for label, value in period_options.items()
                        ],
                        value=initial_period,
                        clearable=False,
                        style={"marginTop": "10px"},
                    ),
                    html.Br(),
                    # Instrument selection
                    html.Label(
                        "Actifs financiers",
                        style={"fontWeight": "600"},
                    ),
                    dcc.Dropdown(
                        id="ticker-selector",
                        options=[
                            {"label": "BNP Paribas (BNP)", "value": "BNP"},
                            {
                                "label": "Société Générale (SG)",
                                "value": "SG",
                            },
                        ],
                        value=initial_tickers,
                        multi=True,
                        clearable=True,
                        placeholder="Sélectionner les actifs...",
                        style={"marginTop": "10px"},
                    ),
                    html.P(
                        "Benchmark de référence : CAC 40 (^FCHI)",
                        style={
                            "color": COLORS["secondary"],
                            "fontSize": "13px",
                            "marginTop": "10px",
                        },
                    ),
                    html.Hr(
                        style={
                            "border": "none",
                            "borderTop": f"1px solid {COLORS['border']}",
                            "margin": "30px 0",
                        }
                    ),
                    html.H2(
                        "Indicateurs de performance",
                        style={"color": COLORS["primary"]},
                    ),
                    html.Div(
                        id="performance-indicators",
                        children=(
                            build_indicators(snapshot, initial_tickers)
                            if snapshot
                            else create_error_message(initial_error)
                        ),
                        style={
                            "display": "flex",
                            "gap": "15px",
                            "flexWrap": "wrap",
                            "marginTop": "20px",
                        },
                    ),
                    html.Hr(
                        style={
                            "border": "none",
                            "borderTop": f"1px solid {COLORS['border']}",
                            "margin": "30px 0",
                        }
                    ),
                    dcc.Loading(
                        id="loading-chart",
                        type="circle",
                        children=[
                            html.Div(
                                id="dashboard-error",
                                children=(
                                    create_error_message(initial_error) if initial_error else None
                                ),
                            ),
                            dcc.Graph(
                                id="performance-chart",
                                figure=(
                                    build_figure(snapshot, initial_tickers)
                                    if snapshot
                                    else go.Figure()
                                ),
                                config={"displayModeBar": True},
                            ),
                        ],
                    ),
                    html.Div(
                        id="data-information",
                        children=(
                            f"Données disponibles : "
                            f"{snapshot['dates_count']} observations communes."
                            if snapshot
                            else "Données indisponibles."
                        ),
                        style={
                            "color": COLORS["secondary"],
                            "fontSize": "12px",
                            "textAlign": "right",
                        },
                    ),
                ],
                style={
                    "maxWidth": "1250px",
                    "margin": "auto",
                    "padding": "30px",
                },
            ),
        ],
        style={
            "backgroundColor": COLORS["background"],
            "minHeight": "100vh",
            "fontFamily": "Arial, sans-serif",
        },
    )

    @app.callback(
        Output("performance-chart", "figure"),
        Output("performance-indicators", "children"),
        Output("dashboard-error", "children"),
        Output("data-information", "children"),
        Input("period-selector", "value"),
        Input("ticker-selector", "value"),
    )
    def update_dashboard(
        selected_period: str,
        selected_tickers: list[str] | None,
    ):
        """Update dashboard when period or instruments change."""

        selected_tickers = selected_tickers or []

        try:
            current_snapshot = load_yahoo_snapshot(period=selected_period)

            valid_tickers = {item["ticker"] for item in current_snapshot["instruments"]}

            selected_tickers = [ticker for ticker in selected_tickers if ticker in valid_tickers]

            figure = build_figure(current_snapshot, selected_tickers)

            indicators = build_indicators(
                current_snapshot,
                selected_tickers,
            )

            error_message = None

            information = (
                f"Données disponibles : {current_snapshot['dates_count']} observations communes."
            )

        except Exception as exc:
            figure = go.Figure()
            figure.update_layout(title="Impossible de charger les données financières")

            indicators = create_error_message("Les indicateurs ne sont pas disponibles.")

            error_message = create_error_message(
                f"Erreur lors de la récupération des données : {exc}"
            )

            information = "Données indisponibles."

        return figure, indicators, error_message, information

    return app


if __name__ == "__main__":
    dashboard = create_dashboard()
    dashboard.run(debug=True)
