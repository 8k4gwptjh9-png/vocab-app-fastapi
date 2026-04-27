from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import List

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.database import engine, SessionLocal
from app.models import Base, Word
from app.services.sm2_service import update_sm2
from app.services.ai_service import generate_sentence, generate_meaning


# -------------------------
# スキーマ
# -------------------------
class WordCreate(BaseModel):
    word: str
    meaning: str


class AutoWordRequest(BaseModel):
    word: str


class ReviewRequest(BaseModel):
    quality: int  # 0〜5


# -------------------------
# DBセッション
# -------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -------------------------
# アプリ初期化
# -------------------------
app = FastAPI()

Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="static"), name="static")


# -------------------------
# ルート
# -------------------------
@app.get("/")
def root():
    return {"message": "起動成功！"}


@app.get("/ui")
def ui():
    return FileResponse("static/index.html")


# -------------------------
# 単語CRUD
# -------------------------
@app.get("/words")
def get_words(db: Session = Depends(get_db)) -> List[dict]:
    words = db.query(Word).all()

    result = []

    for w in words:
        if w.repetition == 0:
            level = "未習得"
        elif w.repetition < 3:
            level = "学習中"
        else:
            level = "習得済み"

        result.append({
            "id": w.id,
            "word": w.word,
            "meaning": w.meaning,
            "level": level,
            "repetition": w.repetition,
            "interval": w.interval
        })

    return result


@app.post("/words")
def create_word(request: WordCreate, db: Session = Depends(get_db)):
    new_word = Word(word=request.word, meaning=request.meaning)

    db.add(new_word)
    db.commit()
    db.refresh(new_word)

    return new_word


@app.delete("/words/{word_id}")
def delete_word(word_id: int, db: Session = Depends(get_db)):
    word = db.query(Word).filter(Word.id == word_id).first()

    if not word:
        raise HTTPException(status_code=404, detail="Word not found")

    db.delete(word)
    db.commit()

    return {"message": "削除しました"}


# -------------------------
# 探索モード（AI）
# -------------------------
@app.get("/explore")
def explore(level: str = "easy"):
    data = generate_sentence(level)

    return {
        "sentence": data.get("sentence", ""),
        "translation": data.get("translation", "")
    }


@app.post("/words/auto")
def create_word_auto(request: AutoWordRequest, db: Session = Depends(get_db)):
    data = generate_meaning(request.word)

    new_word = Word(
        word=data["word"],
        meaning=data["meaning"]
    )

    db.add(new_word)
    db.commit()
    db.refresh(new_word)

    return new_word


# -------------------------
# 意味取得
# -------------------------
@app.get("/meaning")
def get_meaning(word: str):
    return generate_meaning(word)


# -------------------------
# 復習モード（SM-2）
# -------------------------
@app.get("/review")
def get_review_word(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)

    # 復習対象をすべて取得（キュー方式）
    words = (
        db.query(Word)
        .filter(Word.next_review <= now)
        .order_by(Word.next_review)
        .all()
    )

    if not words:
        return {"message": "今日の復習は終了！"}

    word = words[0]

    return {
        "id": word.id,
        "word": word.word,
        "meaning": word.meaning
    }


@app.post("/review/{word_id}")
def review_word(word_id: int, request: ReviewRequest, db: Session = Depends(get_db)):
    word = db.query(Word).filter(Word.id == word_id).first()

    if not word:
        raise HTTPException(status_code=404, detail="Word not found")

    update_sm2(word, request.quality)

    db.commit()
    db.refresh(word)

    return {
        "message": "updated",
        "next_review": word.next_review.isoformat()
    }


@app.get("/review/{word_id}")
def get_answer(word_id: int, db: Session = Depends(get_db)):
    word = db.query(Word).filter(Word.id == word_id).first()

    if not word:
        raise HTTPException(status_code=404, detail="Word not found")

    return {
        "word": word.word,
        "meaning": word.meaning
    }