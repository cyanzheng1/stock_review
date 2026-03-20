"""
数据库表结构定义
"""

TABLE_SCHEMAS = {
    'trades': '''
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trade_date DATE NOT NULL,
            trade_time TEXT NOT NULL,
            stock_code TEXT NOT NULL,
            stock_name TEXT NOT NULL,
            action TEXT NOT NULL,  -- BUY/SELL
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            amount REAL NOT NULL,
            reason TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) ,
            updated_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) ,
            UNIQUE(trade_date, trade_time, stock_code, quantity)
        )
    ''',
    
    'watchlist': '''
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL UNIQUE,
            stock_name TEXT NOT NULL,
            added_date DATE NOT NULL,
            reason TEXT,
            status TEXT DEFAULT 'active',  -- active/historical
            notes TEXT,
            created_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) ,
            updated_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) 
        )
    ''',
    
    'review_notes': '''
        CREATE TABLE IF NOT EXISTS review_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            review_date DATE NOT NULL UNIQUE,
            index_review TEXT,  -- 指数复盘
            market_analysis TEXT,  -- 市场分析
            strategy_notes TEXT,  -- 策略笔记
            tomorrow_plan TEXT,  -- 明日计划
            created_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) ,
            updated_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) 
        )
    ''',
    
        'trade_logs': '''
        CREATE TABLE IF NOT EXISTS trade_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_date DATE NOT NULL,
            stock_code TEXT NOT NULL,
            stock_name TEXT NOT NULL,
            log_type TEXT NOT NULL,  -- 'why_not_buy', 'why_not_sell', 'observation', 'insight', 'reflection'
            content TEXT NOT NULL,
            related_trade_id INTEGER,
            tags TEXT,
            image_paths TEXT,  -- 新增：存储图片路径，JSON格式
            created_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) ,
            updated_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) ,
            FOREIGN KEY (related_trade_id) REFERENCES trades(id)
        )
    ''',

    'images': '''
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            original_filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            file_size INTEGER NOT NULL,
            mime_type TEXT NOT NULL,
            description TEXT,
            uploaded_by TEXT,
            created_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) ,
            updated_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) 
        )
    ''',

    'trade_images': '''
        CREATE TABLE IF NOT EXISTS trade_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trade_id INTEGER NOT NULL,
            image_id INTEGER NOT NULL,
            image_type TEXT DEFAULT 'attachment',  -- 'attachment', 'chart', 'screenshot'
            caption TEXT,
            display_order INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) ,
            updated_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) ,
            FOREIGN KEY (trade_id) REFERENCES trades(id) ON DELETE CASCADE,
            FOREIGN KEY (image_id) REFERENCES images(id) ON DELETE CASCADE,
            UNIQUE(trade_id, image_id)
        )
    ''',

    # 更新：读书笔记表，添加主题字段
    'book_notes': '''
        CREATE TABLE IF NOT EXISTS book_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note_date DATE NOT NULL,
            book_title TEXT NOT NULL,
            note_title TEXT NOT NULL, 
            content_type TEXT DEFAULT 'note',  -- note/highlight/summary
            content TEXT NOT NULL,
            image_paths TEXT,  -- 存储图片路径，JSON格式
            created_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) ,
            updated_at TIMESTAMP DEFAULT (DATETIME('now', 'localtime')) 
        )
    '''
}

TABLE_INDEXES = {
    'trades': [
        'CREATE INDEX IF NOT EXISTS idx_trades_date ON trades(trade_date)',
        'CREATE INDEX IF NOT EXISTS idx_trades_stock ON trades(stock_code)',
        'CREATE INDEX IF NOT EXISTS idx_trades_action ON trades(action)'
    ],

    'watchlist': [
        'CREATE INDEX IF NOT EXISTS idx_watchlist_status ON watchlist(status)',
        'CREATE INDEX IF NOT EXISTS idx_watchlist_added_date ON watchlist(added_date)'
    ],

    'review_notes': [
        'CREATE INDEX IF NOT EXISTS idx_review_date ON review_notes(review_date)'
    ],

    'trade_logs': [
        'CREATE INDEX IF NOT EXISTS idx_logs_date ON trade_logs(log_date)',
        'CREATE INDEX IF NOT EXISTS idx_logs_stock ON trade_logs(stock_code)',
        'CREATE INDEX IF NOT EXISTS idx_logs_type ON trade_logs(log_type)',
        'CREATE INDEX IF NOT EXISTS idx_logs_related_trade ON trade_logs(related_trade_id)'
    ],

    'images': [
        'CREATE INDEX IF NOT EXISTS idx_images_filename ON images(filename)',
        'CREATE INDEX IF NOT EXISTS idx_images_uploaded_at ON images(created_at)'
    ],

    'trade_images': [
        'CREATE INDEX IF NOT EXISTS idx_trade_images_trade ON trade_images(trade_id)',
        'CREATE INDEX IF NOT EXISTS idx_trade_images_image ON trade_images(image_id)',
        'CREATE INDEX IF NOT EXISTS idx_trade_images_type ON trade_images(image_type)'
    ],

    # 更新：读书笔记索引，添加主题索引
    'book_notes': [
        'CREATE INDEX IF NOT EXISTS idx_book_notes_date ON book_notes(note_date)',
        'CREATE INDEX IF NOT EXISTS idx_book_notes_book_title ON book_notes(book_title)',
        'CREATE INDEX IF NOT EXISTS idx_book_notes_note_title ON book_notes(note_title)',
        'CREATE INDEX IF NOT EXISTS idx_book_notes_type ON book_notes(content_type)'
    ]
}

# 触发器：自动更新 updated_at 时间戳
TABLE_TRIGGERS = {
    'trades': '''
        CREATE TRIGGER IF NOT EXISTS update_trades_timestamp 
        AFTER UPDATE ON trades
        BEGIN
            UPDATE trades SET updated_at = DATETIME('now', 'localtime')  WHERE id = NEW.id;
        END;
    ''',

    'watchlist': '''
        CREATE TRIGGER IF NOT EXISTS update_watchlist_timestamp 
        AFTER UPDATE ON watchlist
        BEGIN
            UPDATE watchlist SET updated_at = DATETIME('now', 'localtime') WHERE id = NEW.id;
        END;
    ''',

    'review_notes': '''
        CREATE TRIGGER IF NOT EXISTS update_review_notes_timestamp 
        AFTER UPDATE ON review_notes
        BEGIN
            UPDATE review_notes SET updated_at = DATETIME('now', 'localtime')
        END;
    ''',

    'trade_logs': '''
        CREATE TRIGGER IF NOT EXISTS update_trade_logs_timestamp 
        AFTER UPDATE ON trade_logs
        BEGIN
            UPDATE trade_logs SET updated_at = DATETIME('now', 'localtime') WHERE id = NEW.id;
        END;
    ''',

    'images': '''
        CREATE TRIGGER IF NOT EXISTS update_images_timestamp 
        AFTER UPDATE ON images
        BEGIN
            UPDATE images SET updated_at = DATETIME('now', 'localtime') WHERE id = NEW.id;
        END;
    ''',

    'trade_images': '''
        CREATE TRIGGER IF NOT EXISTS update_trade_images_timestamp 
        AFTER UPDATE ON trade_images
        BEGIN
            UPDATE trade_images SET updated_at = DATETIME('now', 'localtime') WHERE id = NEW.id;
        END;
    ''',

    # 新增：读书笔记触发器
    'book_notes': '''
        CREATE TRIGGER IF NOT EXISTS update_book_notes_timestamp 
        AFTER UPDATE ON book_notes
        BEGIN
            UPDATE book_notes SET updated_at = DATETIME('now', 'localtime') WHERE id = NEW.id;
        END;
    '''
}