from database.sqlite_manager import SQLiteManager

db = SQLiteManager()
db.migrate_schema()
print("✅ Migration complete")