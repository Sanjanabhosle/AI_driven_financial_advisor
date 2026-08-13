# app.py
import datetime
import yfinance as yf
from flask import Flask, render_template
from dash import Dash, dcc, html
from dash.dependencies import Input, Output

# Create Flask app
server = Flask(__name__)

# Create Dash app
app = Dash(__name__, server=server, routes_pathname_prefix='/dash/')

# App layout for the stock visualizer
app.layout = html.Div(children=[
    html.H1("Stock Visualisation Dashboard"),
    html.H4("Please enter the stock name"),
    dcc.Input(id='input', value='AAPL', type='text'),
    html.Div(id='output-graph')
])

# Callback for updating the graph
@app.callback(
    Output(component_id='output-graph', component_property='children'),
    [Input(component_id='input', component_property='value')]
)
def update_graph(input_data):
    start = datetime.datetime(2010, 1, 1)
    end = datetime.datetime.now()

    try:
        # Fetch stock data using yfinance
        df = yf.download(input_data, start=start, end=end)

        if df.empty:
            raise ValueError("Stock data is empty")

        # Create a graph with the stock's closing price over time
        graph = dcc.Graph(id="example", figure={
            'data': [{'x': df.index, 'y': df['Close'], 'type': 'line', 'name': input_data}],
            'layout': {
                'title': f'Stock Price for {input_data}'
            }
        })

    except Exception as e:
        graph = html.Div(f"Error retrieving stock data: {str(e)}")

    return graph

# Flask route for the chatbot
@server.route('/')
def chatbot():
    return render_template('index.html')

# Flask route for the stock visualizer
@server.route('/stock-visualizer')
def stock_visualizer():
    return render_template('stock.html')

if __name__ == '__main__':
    server.run(debug=True)
