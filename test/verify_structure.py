#!/usr/bin/env python3
"""
Verify project structure and file integrity
"""

import os
import sys
from pathlib import Path

def check_structure():
    """Check project structure"""
    print("Verifying Stock Review System Structure...")
    print("=" * 60)
    
    base_dir = Path(__file__).parent
    
    # Expected structure
    expected_structure = {
        'Core Files': [
            'main.py',
            'cli.py',
            'config.py',
            'utils.py',
            'start.py',
            'run_web.py',
            'verify_structure.py',
            'requirements.txt',
            'example_trades.csv',
            'stock_review.db'
        ],
        'Optional Test Files': [
            'test_system.py',
            'check_web_files.py'
        ],
        'Web Application': [
            'web/main.py',
            'web/base_page.py',
            'web/pages/dashboard.py',
            'web/pages/trades.py',
            'web/pages/watchlist.py',
            'web/pages/review.py',
            'web/pages/analysis.py',
            'web/pages/settings.py'
        ],
        'Documentation': [
            'doc/README.md',
            'doc/PROJECT_STRUCTURE.md',
            'doc/USER_GUIDE.md',
            'doc/PROJECT_SUMMARY.md'
        ],
        'Auto-created Directories': [
            'data/',
            'reports/',
            'templates/',
            'templates/trade_templates/',
            'backups/'
        ]
    }

    all_good = True

    for category, files in expected_structure.items():
        print(f"\n{category}:")
    print("-" * 40)
    
        for filepath in files:
            full_path = base_dir / filepath

            if filepath.endswith('/'):  # Directory
                if full_path.exists():
                    print(f"  ✓ {filepath} (directory)")
                else:
                    print(f"  ✗ {filepath} (missing directory)")
                    all_good = False
            else:  # File
                if full_path.exists():
                    size = full_path.stat().st_size
                    print(f"  ✓ {filepath} ({size:,} bytes)")
                else:
                    if 'Optional' in category:
                        print(f"  ⚠ {filepath} (optional, not found)")
                    else:
                        print(f"  ✗ {filepath} (missing file)")

    # Check Python imports
    print("\n\nChecking Python imports...")
        sys.path.append(str(base_dir))

        # Test core imports (skip pandas dependency for now)
        imports_to_test = [
            ('config', 'Config'),
        ]

        for module_name, class_name in imports_to_test:
            try:
                module = __import__(module_name)
                if hasattr(module, class_name):
                    print(f"  ✓ {module_name}.{class_name}")
                else:
                    print(f"  ✗ {module_name}.{class_name} (class not found)")
            except ImportError as e:
                print(f"  ⚠ {module_name} (import error: {e})")
                # Don't fail for missing pandas
                if 'pandas' not in str(e):

        # Check if pandas is installed
        try:
            import pandas
            print(f"  ✓ pandas (version: {pandas.__version__})")
        except ImportError:
            print(f"  ⚠ pandas (not installed - required for full functionality)")

        # Check if streamlit is installed
        try:
            import streamlit
            print(f"  ✓ streamlit (version: {streamlit.__version__})")
        except ImportError:
            print(f"  ⚠ streamlit (not installed - required for web interface)")
    except Exception as e:
        print(f"  ✗ Import check failed: {e}")
        all_good = False

    # Check database
    print("\n\nChecking database...")
    print("-" * 40)

    db_path = base_dir / "stock_review.db"
    if db_path.exists():
        db_size = db_path.stat().st_size
        print(f"  ✓ Database exists ({db_size:,} bytes)")

        # Try to connect to database
        try:
            import sqlite3
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()

            # Check tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()

            expected_tables = ['trades', 'watchlist', 'review_notes']
            found_tables = [table[0] for table in tables]

            for table in expected_tables:
                if table in found_tables:
                    print(f"  ✓ Table: {table}")
                    print(f"  ✗ Table: {table} (missing)")
                    all_good = False

            conn.close()
        except Exception as e:
            print(f"  ✗ Database connection failed: {e}")
            all_good = False
        print("  ⚠ Database file not found (will be created on first run)")

    print("\n" + "=" * 60)

    if all_good:
        print("✅ Project structure verification PASSED!")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run startup wizard: python start.py")
        print("3. Or start web app: python run_web.py")
        print("❌ Project structure verification FAILED!")
        print("Please check the missing files/directories above.")

    return all_good

def main():
    """Main function"""
    print("Stock Review System - Structure Verification")
    print("=" * 60)

    success = check_structure()

    if success:
        sys.exit(0)
    else:
        sys.exit(1)
    print("Stock Review System - Structure Verification")
    print("=" * 60)

    success = check_structure()

    if success:
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()