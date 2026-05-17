import pandas as pd
import plotly.graph_objects as go
from format_value import format_value

def plot_single_metric(df, ticker, metric_name, color, y_label=None, is_percent=False, is_currency=False):
    years_list = df.index.tolist()
    values = df[metric_name].values
    
    changes = [None]
    change_labels = [None]
    
    for i in range(1, len(values)):
        prev = values[i-1]
        curr = values[i]
        if prev != 0 and not pd.isna(prev) and not pd.isna(curr):
            if is_percent:
                diff_pp = (curr - prev) * 100
                changes.append(diff_pp)
                change_labels.append(f"{diff_pp:+.1f} pp")
            else:
                pct_change = (curr - prev) / prev
                changes.append(pct_change)
                change_labels.append(f"{pct_change:+.1%}")
        else:
            changes.append(None)
            change_labels.append(None)
    
    labels = []           # for chart annotations (with <br>)
    hover_texts = []      # for hover tooltips (with <br>)
    
    for i, (year, val) in enumerate(zip(years_list, values)):
        if pd.isna(val):
            labels.append("")
            hover_texts.append("")
            continue
        
        value_str = format_value(val, is_percent, is_currency)

        if i == 0:
            change_str = ""
        else:
            c_label = change_labels[i]
            change_str = f"<br>({c_label})" if c_label is not None else ""
        
        # For chart label
        labels.append(f"{value_str}{change_str}")
        
        # For hover
        hover_texts.append(f"<b>{metric_name}-{ticker}</b><br>{value_str}{change_str}")
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=years_list,
        y=values,
        mode='lines+markers+text',
        name=ticker,
        text=labels,
        textfont=dict(size=10, color=color),
        hovertext=hover_texts,
        hoverinfo="text",
        line=dict(width=2, color=color),
        marker=dict(size=8, color=color)
    ))
    
    # y=0 reference line
    fig.add_hline(
        y=0, 
        line_width=2, 
        line_dash="dash", 
        line_color="#555555",
        opacity=0.8
    )
    
    y_title = y_label if y_label else metric_name
    fig.update_layout(
        title=dict(text=f"<b>{metric_name} ({ticker})</b>", font=dict(size=13, color=color)),
        xaxis_title="Year",
        yaxis_title=y_title,
        height=380,
        hovermode="x unified",
        showlegend=False
    )
    return fig