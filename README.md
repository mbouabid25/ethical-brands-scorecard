# Ethical AI Risk Scorecard

An AI-powered supplier risk assessment tool that analyzes ESG (Environmental, Social, Governance) risks using web search and LLM analysis.

## Features

- **Automated Risk Detection**: Uses AI to identify and categorize ethical risks (Labor, Environment, Governance)
- **Risk Scoring**: Calculates risk scores based on severity and frequency of incidents
- **Interactive Dashboard**: Built with Streamlit for easy visualization of risk assessments
- **Web Search Integration**: Leverages Tavily API for comprehensive supplier research
- **Pydantic Validation**: Ensures structured, validated risk data analysis

## Prerequisites

- Python 3.8 or higher
- OpenAI API key
- Tavily API key (for web search functionality)

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd Ethical-AI
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the project root with the following:
   ```
   OPENAI_API_KEY=your_openai_api_key
   TAVILY_API_KEY=your_tavily_api_key
   ```

## Dependencies

The project requires the following Python packages:
- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **streamlit** - Interactive web app framework
- **langchain** - LLM orchestration
- **langchain-openai** - OpenAI integration
- **langchain-community** - Community integrations
- **tavily-python** - Web search API client
- **pydantic** - Data validation
- **pandas** - Data analysis
- **plotly** - Interactive visualizations
- **python-dotenv** - Environment variable management

See `requirements.txt` for the complete list.

## Usage

### Running the Streamlit App

```bash
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`

### Using the Application

1. Enter a company/supplier name in the search field
2. The app will search for recent incidents and risk factors
3. Risk events are analyzed and categorized by type (Labor, Environment, Governance)
4. A risk score (0-100) is calculated and displayed on an interactive gauge
5. View detailed risk events sorted by date

## Project Structure

- `app.py` - Main Streamlit application interface
- `analyzer.py` - Core analysis logic and risk scoring engine
- `search_tools.py` - Web search integration using Tavily API
- `requirements.txt` - Python package dependencies

## How It Works

1. **Search Phase**: Searches for recent news and incidents about the supplier
2. **Analysis Phase**: Uses Claude/GPT to identify and categorize risk events
3. **Scoring Phase**: Calculates risk scores based on:
   - Event severity (1-5 scale)
   - Recency (recent events weighted higher)
   - Category distribution
4. **Visualization**: Displays results in an interactive dashboard

## Risk Scoring

Risk scores are calculated on a 0-100 scale:
- **0-20**: Low Risk (Green)
- **20-50**: Medium Risk (Yellow)
- **50-100**: High Risk (Red)

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or contributions, please open an issue on GitHub.
