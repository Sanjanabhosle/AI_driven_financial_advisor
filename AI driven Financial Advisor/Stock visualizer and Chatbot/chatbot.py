from flask import Flask, render_template, request, jsonify
from dash import Dash, dcc, html
from dash.dependencies import Input, Output
import datetime
import yfinance as yf
import google.generativeai as genai
import os

# Set your API key here
os.environ["API_KEY"] = ""
genai.configure(api_key=os.environ["API_KEY"])

# Create the model instance
model = genai.GenerativeModel("gemini-1.5-flash")

# Create Flask app
server = Flask(__name__)

# Create Dash app for stock visualization
dash_app = Dash(__name__, server=server, url_base_pathname='/dash/')

# Update this part in your Flask+Dash app file (e.g., app.py)

dash_app.layout = html.Div([
    html.H1("Stock Visualisation Dashboard", className='dashboard-title'),
    html.Div([
        html.H4("Please enter the stock name", className='input-label'),
        dcc.Input(id='input', value='AAPL', type='text', className='stock-input'),
        html.Button('Submit', id='submit-button', n_clicks=0, className='submit-button')
    ], className='input-container'),
    html.Div(id='output-graph', className='graph-container')
], className='dashboard-container')

@dash_app.callback(
    Output('output-graph', 'children'),
    [Input('input', 'value'),
     Input('submit-button', 'n_clicks')]
)
def update_graph(input_data, n_clicks):
    if n_clicks > 0:
        start = datetime.datetime(2010, 1, 1)
        end = datetime.datetime.now()

        try:
            # Fetch stock data using yfinance
            df = yf.download(input_data, start=start, end=end)

            if df.empty:
                raise ValueError("Stock data is empty")

            # Create a graph with the stock's closing price over time
            graph = dcc.Graph(
                figure={
                    'data': [{'x': df.index, 'y': df['Close'], 'type': 'line', 'name': input_data}],
                    'layout': {
                        'title': f'Stock Price for {input_data}',
                        'height': 600,  # Keep the height
                        'width': '100%'  # Make the graph responsive
                    }
                },
                className='stock-graph',
                config={'responsive': True}  # This ensures the graph is responsive
            )

            return graph

        except Exception as e:
            return html.Div(f"Error retrieving stock data: {str(e)}")

    return "Please enter a stock name and click submit."

# Function for financial advice
def get_financial_advice(user_query):
    response = model.generate_content(user_query)
    return response.text

# Flask route for the chatbot
@server.route('/')
def index():
    return render_template('index.html')

# Flask route for the stock visualizer
@server.route('/stock-visualizer')
def stock_visualizer():
    return render_template('stock.html', dash_app=dash_app.index())

# Flask route for asking questions to the chatbot
@server.route('/ask', methods=['POST'])
def ask():
    user_query = request.json.get('query')
    advice = get_financial_advice(user_query)
    return jsonify({'advice': advice})

if __name__ == '__main__':
    server.run(debug=True)