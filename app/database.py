
import psycopg2
import os
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor, Json

load_dotenv()

def get_connection():
    return psycopg2.connect(os.getenv("DATABASE_URL"))

def execute_query(query, params=None, fetch=True):
    connection = get_connection()

    try:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, params or ())

            if fetch:
                result = cursor.fetchall()
            else:
                result = None

        connection.commit()
        return result

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
