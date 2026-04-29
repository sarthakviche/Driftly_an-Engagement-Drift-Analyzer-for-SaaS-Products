from database import engine, Base
import models

def create_schema():
    Base.metadata.create_all(bind=engine)
    print("Schema successfully created in PostgreSQL.")

if __name__ == "__main__":
    create_schema()
