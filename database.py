from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password="Manukm@123",
    host="localhost",
    port=3306,
    database="fastapi_db"
)

# DATABASE_URL = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"

# connecting with database
engine = create_engine(DATABASE_URL)

# session, each api request each session has to exicute and close
sessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


# Base -> all the sqlalchemy model class is inherited from declarative base
Base = declarative_base()