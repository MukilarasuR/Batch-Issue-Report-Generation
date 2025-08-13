# quick_fix.py - Run this to fix immediate database issues

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app.db.session import engine
from sqlalchemy import text

def force_reset_database():
    """Force reset the database using CASCADE"""
    connection = engine.connect()
    
    try:
        # Drop all tables with CASCADE
        print("🔄 Dropping all tables with CASCADE...")
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
        print("✅ Database schema reset successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    force_reset_database()
    print("✅ Run 'python scripts/seed_sample_data.py' now to populate with fresh data")