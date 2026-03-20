# Stock Review System - Project Structure

## Overview

This is a professional stock trading review system with both command-line and web interfaces.

## Directory Structure

```
stock_review/
├── Core Modules/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # Interactive CLI (menu-driven)
│   ├── cli.py               # Command-line interface
│   ├── config.py            # Configuration management
│   ├── utils.py             # Utility functions
│   ├── start.py             # Startup wizard
│   ├── run_web.py           # Web app launcher
│   ├── test_system.py       # System testing
│   └── check_web_files.py   # Web file structure check
│
├── Web Application/
│   ├── web/main.py          # Web app main entry
│   ├── web/base_page.py     # Base page class
│   └── web/pages/           # Page components
│       ├── dashboard.py     # Dashboard page
│       ├── trades.py        # Trades management page
│       ├── watchlist.py     # Watchlist page
│       ├── review.py        # Review notes page
│       ├── analysis.py      # Analysis page
│       └── settings.py      # Settings page
│
├── Documentation/
│   ├── README.md            # Main documentation
│   ├── PROJECT_STRUCTURE.md # This file
│   ├── USER_GUIDE.md        # Detailed user guide
│   └── PROJECT_SUMMARY.md   # Project summary
│
├── Data Files/
│   ├── stock_review.db      # SQLite database (auto-created)
│   ├── example_trades.csv   # Example trade data
│   └── requirements.txt     # Dependencies list
│
└── Auto-created Directories/
    ├── data/                # Data storage
    ├── reports/             # Report output
    ├── templates/           # Template files
    │   ├── trade_templates/ # Trade templates
    │   └── review_template.md # Review template
    ├── backups/             # Backup files
    └── __pycache__/         # Python cache
```

## File Descriptions

### Core Modules

1. **main.py** - Interactive command-line interface with menu system
2. **cli.py** - Command-line tool for batch operations
3. **config.py** - Configuration management (paths, formats, templates)
4. **utils.py** - Utility functions (validation, analysis, export)
5. **start.py** - Startup wizard for system initialization
6. **run_web.py** - Web application launcher with dependency check
7. **test_system.py** - System functionality testing
8. **check_web_files.py** - Web application file structure validation

### Web Application

1. **web/main.py** - Streamlit web application main entry
2. **web/base_page.py** - Abstract base class for all pages
3. **web/pages/dashboard.py** - Dashboard with system overview
4. **web/pages/trades.py** - Trade record management
5. **web/pages/watchlist.py** - Watchlist management
6. **web/pages/review.py** - Daily review notes
7. **web/pages/analysis.py** - Statistical analysis and visualization
8. **web/pages/settings.py** - System settings and maintenance

### Documentation

1. **README.md** - Main documentation with installation and usage
2. **PROJECT_STRUCTURE.md** - This file, project structure overview
3. **USER_GUIDE.md** - Detailed user guide (Chinese)
4. **PROJECT_SUMMARY.md** - Project technical summary (Chinese)

### Data Files

1. **stock_review.db** - SQLite database file
2. **example_trades.csv** - Example trade data for testing
3. **requirements.txt** - Python dependencies list

## Design Patterns

### Object-Oriented Page Design

The web application uses an object-oriented design pattern:

1. **BasePage Class** - Defines common interface and data methods
2. **Page Subclasses** - Each functional page is a separate class
3. **Page Factory** - Creates page instances based on user selection
4. **Page Lifecycle** - Pages are created when needed and destroyed after use

### Benefits
- **Modularity** - Each page is independent and easy to maintain
- **Extensibility** - Add new pages by creating new classes
- **Performance** - Pages load on demand, efficient resource usage
- **Standardization** - Unified interface, consistent code structure

## Database Schema

### trades Table
```sql
CREATE TABLE trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trade_date DATE NOT NULL,
    stock_code TEXT NOT NULL,
    stock_name TEXT NOT NULL,
    action TEXT NOT NULL,  -- BUY/SELL
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    amount REAL NOT NULL,
    reason TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### watchlist Table
```sql
CREATE TABLE watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL UNIQUE,
    stock_name TEXT NOT NULL,
    added_date DATE NOT NULL,
    reason TEXT,
    status TEXT DEFAULT 'active',  -- active/historical
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### review_notes Table
```sql
CREATE TABLE review_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    review_date DATE NOT NULL UNIQUE,
    index_review TEXT,
    market_analysis TEXT,
    strategy_notes TEXT,
    tomorrow_plan TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Getting Started

### Installation
```bash
pip install pandas openpyxl streamlit plotly
```

### Quick Start
```bash
cd stock_review

# Option 1: Startup wizard (recommended for beginners)
python start.py

# Option 2: Command-line interface
python cli.py --help

# Option 3: Web application
python run_web.py
# or
streamlit run web/main.py
```

## Development

### Adding New Pages
1. Create new class in `web/pages/` directory
2. Inherit from `BasePage` class
3. Implement `render()` method
4. Register page in `web/main.py`

### Modifying Configuration
Edit `config.py` to customize:
- Directory paths
- Import formats
- Watchlist categories
- Review templates

### Database Backup
```bash
python cli.py backup
# or use Web interface: Settings → Data Maintenance → Backup
```

## License

This project is for educational and personal use.
