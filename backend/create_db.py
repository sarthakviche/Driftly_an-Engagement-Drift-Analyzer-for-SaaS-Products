import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os
import urllib.parse
from dotenv import load_dotenv

load_dotenv(override=True)

# Get the DB URL from .env
db_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5433/driftly")

try:
    # Parse the connection string
    result = urllib.parse.urlparse(db_url)
    username = result.username
    password = result.password
    host = result.hostname
    port = result.port
    dbname = result.path[1:]
    
    print(f"Connecting to default 'postgres' database on {host}:{port}...")
    # Connect to the default 'postgres' database to issue the CREATE DATABASE command
    conn = psycopg2.connect(
        dbname='postgres',
        user=username,
        password=password,
        host=host,
        port=port
    )
    
    # CREATE DATABASE cannot run inside a transaction block
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    # Check if database exists
    cursor.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{dbname}'")
    exists = cursor.fetchone()
    
    if not exists:
        print(f"Creating database '{dbname}'...")
        cursor.execute(f"CREATE DATABASE {dbname}")
        print(f"Database '{dbname}' created successfully!")
    else:
        print(f"Database '{dbname}' already exists.")
        
    cursor.close()
    conn.close()
except Exception as e:
    print(f"Error: {e}")
