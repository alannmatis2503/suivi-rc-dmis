"""
Composants graphiques réutilisables
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import List, Dict, Optional


def format_number(value: float, devise: str = "XAF") -> str:
    """Formate un nombre avec séparateurs de milliers"""
    if value is None:
        return "0"
    if devise == "XAF":
        return f"{value:,.0f}".replace(",", " ")
    return f"{value:,.2f}".replace(",", " ")


def create_bar_chart(data: List[Dict], x: str, y: str, 
                     title: str = "", color: str = None,
                     orientation: str = 'v') -> go.Figure:
    """Crée un histogramme"""
    df = pd.DataFrame(data)
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="Aucune donnée disponible", 
                          xref="paper", yref="paper",
                          x=0.5, y=0.5, showarrow=False)
        return fig
    
    fig = px.bar(df, x=x, y=y, color=color, title=title,
                 orientation=orientation)
    fig.update_layout(
        xaxis_title="",
        yaxis_title="Montant",
        legend_title="",
        hovermode="x unified"
    )
    return fig


def create_grouped_bar_chart(data: List[Dict], x: str, y: List[str],
                             title: str = "", labels: Dict = None) -> go.Figure:
    """Crée un histogramme groupé"""
    df = pd.DataFrame(data)
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="Aucune donnée disponible",
                          xref="paper", yref="paper",
                          x=0.5, y=0.5, showarrow=False)
        return fig
    
    fig = go.Figure()
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    
    for i, col in enumerate(y):
        label = labels.get(col, col) if labels else col
        fig.add_trace(go.Bar(
            name=label,
            x=df[x],
            y=df[col],
            marker_color=colors[i % len(colors)]
        ))
    
    fig.update_layout(
        title=title,
        barmode='group',
        xaxis_title="",
        yaxis_title="Montant",
        legend_title=""
    )
    return fig


def create_pie_chart(data: List[Dict], names: str, values: str,
                     title: str = "", hole: float = 0.4) -> go.Figure:
    """Crée un graphique en secteurs (donut)"""
    df = pd.DataFrame(data)
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="Aucune donnée disponible",
                          xref="paper", yref="paper",
                          x=0.5, y=0.5, showarrow=False)
        return fig
    
    fig = px.pie(df, names=names, values=values, title=title, hole=hole)
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig


def create_line_chart(data: List[Dict], x: str, y: str,
                      title: str = "", color: str = None) -> go.Figure:
    """Crée un graphique en ligne"""
    df = pd.DataFrame(data)
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="Aucune donnée disponible",
                          xref="paper", yref="paper",
                          x=0.5, y=0.5, showarrow=False)
        return fig
    
    fig = px.line(df, x=x, y=y, color=color, title=title, markers=True)
    fig.update_layout(
        xaxis_title="",
        yaxis_title="Montant",
        legend_title="",
        hovermode="x unified"
    )
    return fig


def create_comparison_chart(prevu: float, paye: float, 
                           title: str = "Prévu vs Payé") -> go.Figure:
    """Crée un graphique de comparaison prévu/payé"""
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Prévu',
        x=['Montant'],
        y=[prevu],
        marker_color='#1f77b4'
    ))
    
    fig.add_trace(go.Bar(
        name='Payé',
        x=['Montant'],
        y=[paye],
        marker_color='#2ca02c'
    ))
    
    fig.update_layout(
        title=title,
        barmode='group',
        yaxis_title="Montant"
    )
    return fig


def create_waterfall_chart(data: List[Dict], title: str = "Balance Nette") -> go.Figure:
    """Crée un graphique en cascade (waterfall)"""
    if not data:
        fig = go.Figure()
        fig.add_annotation(text="Aucune donnée disponible",
                          xref="paper", yref="paper",
                          x=0.5, y=0.5, showarrow=False)
        return fig
    
    measures = []
    values = []
    labels = []
    
    for item in data:
        labels.append(item.get('label', ''))
        values.append(item.get('value', 0))
        measures.append(item.get('measure', 'relative'))
    
    fig = go.Figure(go.Waterfall(
        name="",
        orientation="v",
        measure=measures,
        x=labels,
        y=values,
        textposition="outside",
        connector={"line": {"color": "rgb(63, 63, 63)"}}
    ))
    
    fig.update_layout(
        title=title,
        showlegend=False
    )
    return fig


def create_aging_chart(data: List[Dict], title: str = "Aging des Arriérés") -> go.Figure:
    """Crée un graphique d'aging (arriérés par tranche)"""
    df = pd.DataFrame(data)
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="Aucune donnée disponible",
                          xref="paper", yref="paper",
                          x=0.5, y=0.5, showarrow=False)
        return fig
    
    # Ordre des tranches
    ordre = ['< 30 jours', '30-90 jours', '> 90 jours']
    df['tranche'] = pd.Categorical(df['tranche'], categories=ordre, ordered=True)
    df = df.sort_values('tranche')
    
    colors = {'< 30 jours': '#2ca02c', '30-90 jours': '#ff7f0e', '> 90 jours': '#d62728'}
    
    fig = px.bar(df, x='tranche', y='total_montant', color='tranche',
                 title=title, color_discrete_map=colors)
    
    fig.update_layout(
        xaxis_title="Tranche d'âge",
        yaxis_title="Montant en retard",
        showlegend=False
    )
    return fig


def create_kpi_card(title: str, value: float, devise: str = "XAF",
                    delta: float = None, delta_color: str = "normal") -> Dict:
    """Retourne les données pour une carte KPI (à utiliser avec st.metric)"""
    return {
        'label': title,
        'value': format_number(value, devise) + f" {devise}",
        'delta': f"{delta:+.1f}%" if delta is not None else None,
        'delta_color': delta_color
    }


def create_summary_table(data: List[Dict], columns: List[str] = None) -> pd.DataFrame:
    """Crée un DataFrame pour affichage en tableau"""
    df = pd.DataFrame(data)
    if columns and not df.empty:
        df = df[columns]
    return df
