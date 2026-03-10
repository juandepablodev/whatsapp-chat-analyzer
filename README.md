# WhatsApp Chat Analyzer 

A Python tool for analyzing and visualizing WhatsApp group chat logs. Extract insights about messaging patterns, user activity, and characteristic vocabulary from any WhatsApp chat export.

## Why this project
 This project started as a university assignment in 2024 and evolved into an opportunity to revisit an early idea using better engineering practices. I wanted to turn a simple academic project into something more polished and useful, combining data analysis, visualization, and interface design in a way that makes chat exploration both practical and intuitive.
The GUI was refined through AI-assisted iteration with CustomTkinter, while the application logic, integration, testing, and overall structure were developed and consolidated as part of the project.

## Features

- **WhatsApp Chat Analyzer GUI** — A desktop application built with `CustomTkinter` featuring dark mode, KPI ribbons, and simulated chat bubbles.
- **Multi-platform Support** — Parses both Android and iOS WhatsApp export formats.
- **Deep Analytics** — Extracts message counts, monthly trends, weekly heatmaps, and time-of-day distributions.
- **Response Time Metrics** — Calculates average hours between consecutive messages.
- **NLP Lexicon Modeling** — Uses a mathematical formula to identify each user's most characteristic vocabulary.
- **Interactive Visualizations** — Generates `matplotlib` dashboards and custom word clouds integrated into the GUI.
- **CLI Interface** — Includes a command-line tool for headless execution and automated reporting.

## Project Structure

```
├── src/
│   ├── models.py       # Data models (Message dataclass, Platform/TimeOfDay enums)
│   ├── parser.py       # Chat log file parser with regex pattern matching
│   ├── analyzer.py     # Statistical analysis functions
│   ├── nlp.py          # Text analysis and TF-IDF characteristic word scoring
│   ├── visualizer.py   # Matplotlib chart generation and word clouds
│   └── cli.py          # Command-line interface
├── tests/
│   ├── conftest.py     # Shared pytest fixtures
│   ├── test_parser.py  # Parser tests
│   ├── test_analyzer.py # Analyzer tests
│   └── test_nlp.py     # NLP module tests
├── assets/             # Internal assets (e.g., logo)
├── data/               # Sample chat log data
├── requirements.txt
└── LICENSE
```

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/whatsapp-chat-analyzer.git
cd whatsapp-chat-analyzer

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Launching the WhatsApp Chat Analyzer

To launch the full graphical interface with dashboards and interactive data:

```bash
python -m src.gui
```
This proyect includes a synthetic WhatsApp-style sample chat created for demonstration and testing purposes. You can find the transcription in the `data/` directory.
However, you can use your own chat logs if you want to.

### CLI Options (Headless Mode)

```bash
# Analyze a specific user
python -m src.cli data/bigbangtheory_es.txt --user Sheldon

# Generate visual report
python -m src.cli data/bigbangtheory_es.txt --report

# Generate word cloud for a user
python -m src.cli data/bigbangtheory_es.txt --wordcloud Sheldon

# Save outputs to a directory
python -m src.cli data/bigbangtheory_es.txt --report --save-to output/

# Use iOS format
python -m src.cli data/mychat.txt --platform ios
```

### Using Your Own Chat Logs

1. Open WhatsApp on your phone
2. Go to the group chat you want to analyze
3. Export the chat (**without media**):
   - **Android**: Menu → More → Export chat → Without media
   - **iOS**: Tap group name → Export chat → Without media
4. Save the `.txt` file to the `data/` directory
5. Run the analyzer on your file

## Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run a specific test file
python -m pytest tests/test_analyzer.py -v
```

## Technical Highlights

- **Clean architecture** — Separated concerns into models, parser, analyzer, NLP, and visualization modules
- **Immutable data models** — Uses `@dataclass(frozen=True)` for thread-safe message objects
- **Compiled regex** — Patterns compiled once with `re.compile()` for efficient parsing
- **Proper error handling** — Custom exceptions, logging, and input validation
- **Type hints throughout** — Full type annotations on all public functions
- **Tested with pytest** — Automated tests with session-scoped fixtures for efficiency

## Algorithm: Characteristic Word Scoring

The NLP module uses a TF-IDF-inspired formula to identify words that are distinctive to a specific user:

```
importance(word) = √( (count_user(word) / total_words_user) × (total_words_rest / count_rest(word)) )
```

Words with high usage by the target user and low usage by others receive the highest scores, making them appear larger in the word cloud.

## Privacy & Security

This tool is designed with a **privacy-first** approach:
- **Local Processing**: All chat parsing and analysis are performed locally on your machine. No data is ever sent to external servers or cloud services.
- **No Media Required**: The analyzer only requires text exports (`.txt`). You should always export chats **without media** to ensure your photos, videos, and voice notes remain private.
- **Anonymity**: The tool simply processes the names as they appear in the chat log. For maximum privacy, you can manually find-and-replace sensitive names in the `.txt` file before running the analysis.

## Example of use:

Below are some screenshots of the application in action taken with the export feature.

![General Dashboard Preview](assets/screenshots/general_dashboard.png)
*Figure 1: Analytics Dashboard with message volume for all users.*

![Chloe Dashboard Preview](assets/screenshots/chloe_dashboard.png)
*Figure 2: Analytics Dashboard with message volume for a specific user.*

![Chloe Keywords Preview](assets/screenshots/chloe_keywords.png)
*Figure 3: Word Cloud for a specific user.*


