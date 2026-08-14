# AI-Driven Financial Advisor for Personalized Investment Strategies

An AI-driven financial advisory project developed as a final-year academic project to provide personalized investment insights using Machine Learning, Natural Language Processing, financial data analysis, and real-time market data.

> **Note:** This repository contains my implementation and contributions to the team project. The complete project was developed collaboratively by a team of 3 members.

## 📌 Project Overview

The financial advisor analyzes user-specific information such as:

- Financial goals
- Risk tolerance
- Investment duration
- Investment amount
- Liquidity requirements
- Tax preferences

Based on these inputs, the system provides investment recommendations and financial insights.

The complete project consists of multiple modules, including:

- Personalized investment recommendation
- Stock analysis and forecasting
- Financial news sentiment analysis
- Gold analysis
- Financial planning
- AI chatbot
- Interactive financial visualizations

## 🧠 Machine Learning Components

### 1. Investment Recommendation System

A Decision Tree classifier was developed to recommend suitable investment categories based on user preferences and risk-related inputs.

The investment categories considered include:

- Mutual Funds
- SIPs
- PPF
- NPS
- Fixed Deposits
- Recurring Deposits
- Gold
- Equity Stocks
- Government Bonds
- Corporate Bonds
- REITs

The recommendation dataset was created by researching investment options available in India and considering factors such as risk, liquidity, investment duration, tax benefits, and expected returns.

### 2. Financial News Sentiment Analysis

A BERT-based NLP model was used to classify financial news into:

- Positive
- Neutral
- Negative

The model was integrated with real-time financial news retrieval to analyze current news related to specific companies and stocks.

### 3. Stock Price Forecasting

The project uses the Prophet forecasting model to analyze historical stock data and generate price forecasts and trend information.

## 📊 Key Results

| Component | Result |
|---|---|
| Stock Forecasting | MAPE: 4.16% |
| News Sentiment Analysis | ~89% validation accuracy |
| Investment Recommendation | 80% accuracy |
| Investment Recommendation | Weighted F1: 0.733 |

## 🚀 Other Project Features

### Stock Analysis
Uses financial market data obtained through APIs for stock analysis and visualization.

### Gold Analysis
Provides analysis and visualization of gold price data.

### Financial Planning
Provides investment insights based on user financial requirements and goals.

### AI Chatbot
A Gemini-powered chatbot provides an interactive interface for financial queries and assistance.

### Interactive Visualization
Dash and Plotly are used to present financial data, trends, and analysis.

## 🛠️ Tech Stack

**Programming**
- Python

**Machine Learning & NLP**
- Scikit-learn
- BERT
- Prophet

**Data Analysis**
- Pandas
- NumPy

**Visualization**
- Plotly
- Dash

**Backend**
- Flask

**APIs**
- Yahoo Finance API
- News API
- Gemini API

## 👩‍💻 My Contributions

As part of the 3-member team, my primary contributions included:

- Developed the Decision Tree-based investment recommendation system.
- Researched and created the investment recommendation dataset.
- Developed and fine-tuned the BERT-based financial news sentiment analysis model.
- Integrated real-time financial news data with the sentiment analysis module.
- Contributed to overall project implementation and documentation.
- Contributed to the research paper.

## 👥 Project Information

**Type:** Final-Year Academic Project  
**Duration:** 3 months  
**Team Size:** 3 members

## 📄 Publication

The project resulted in a research paper that was published through IEEE.
