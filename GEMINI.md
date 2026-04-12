# Gemini Project Context - Manhattan Traffic System

## Project Overview
**Name:** Manhattan Traffic Prediction & Visualization System (曼哈顿交通需求预测与可视化系统)
**Purpose:** A graduate thesis project designed to predict and visualize traffic demand in Manhattan, NY. It aims to support multi-modal data (subway, bike, taxi), regional analysis, and AI-driven suggestions.
**Status:** **Initial Scaffold**. The project currently consists of a Streamlit UI shell (`app.py`) and an empty source code structure (`src/`). The core logic for data loading, model prediction, and the LLM agent has not yet been implemented.

## Key Technologies
*   **Frontend/UI:** Streamlit
*   **Data Processing:** Pandas, GeoPandas, NumPy
*   **Visualization:** PyDeck, Plotly, Matplotlib
*   **Machine Learning:** PyTorch, Scikit-learn
*   **LLM Integration:** (Planned) `src/llm_agent.py`

## Project Structure
*   `app.py`: The main entry point for the Streamlit application. Currently implements the basic layout and sidebar controls.
*   `requirements.txt`: Python dependencies.
*   `src/`: Source code directory (currently empty files).
    *   `data_loader.py`: Intended for data ingestion and preprocessing.
    *   `llm_agent.py`: Intended for the AI suggestion logic.
    *   `map_utils.py`: Intended for map visualization helpers.
    *   `model_runner.py`: Intended for managing and running prediction models.
*   `data/`: Directory for storing traffic datasets.
*   `models/`: Directory for saving/loading trained model artifacts.

## Building and Running

### Prerequisites
*   Python 3.10+
*   `uv` package manager (recommended) or `pip`

### Setup
1.  **Create and activate a virtual environment:**
    ```bash
    uv venv
    # Windows:
    .venv\Scripts\activate
    # Linux/Mac:
    source .venv/bin/activate
    ```
2.  **Install dependencies:**
    ```bash
    uv pip install -r requirements.txt
    ```

### Execution
Run the Streamlit app:
```bash
streamlit run app.py
```

## Development Conventions (Recommended)
Since the implementation is pending, follow these conventions:
*   **Type Hinting:** Use Python type hints for all function signatures in `src/`.
*   **Docstrings:** Add docstrings (Google or NumPy style) to all modules and functions.
*   **Modular Design:** Keep UI logic in `app.py` and business logic in `src/`.
*   **Path Handling:** Use `pathlib` for file path manipulations to ensure cross-platform compatibility.
*   **Configuration:** Store constants and configuration settings (e.g., model hyperparameters) separately or at the top of relevant files.


注意：每次回答前叫主人且在本项目中使用中文交互。