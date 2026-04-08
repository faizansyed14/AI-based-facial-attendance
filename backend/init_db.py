"""
Initialize the database with tables
"""
from models import Base, engine

if __name__ == '__main__':
    print("Creating database tables...")
    Base.metadata.create_all(engine)
    print("Database initialized successfully!")
