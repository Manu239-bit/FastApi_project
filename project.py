from fastapi import FastAPI, Depends
from database import get_db, engine
from sqlalchemy.orm import Session
import models
from pydantic import BaseModel

app = FastAPI()

class BookStore(BaseModel):
    id: int
    title: str
    author: str
    publish_date: str

@app.post("/books")
def create_book(book: BookStore, db: Session= Depends(get_db)):
    # new_book = models.Book(id= book.id, title= book.title, author= book.author, publish_date= book.publish_date)
    new_book = models.Book(**book.model_dump()) # ** upack the dict key and value into keyword arguments
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

@app.get("/book")
def get_book(db: Session = Depends(get_db)):
    books = db.query(models.Book).all()
    return books
