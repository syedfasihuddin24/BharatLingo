from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, field_validator
from app.services.translator import translate, translate_batch, get_languages
from app.core.config import settings
import asyncio
from functools import partial

router = APIRouter(prefix="/api/v1")

class TranslateRequest(BaseModel):
    text: str
    lang_code: str = "hi"

    @field_validator("text")
    @classmethod
    def text_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError("Text cannot be empty")
        if len(v) > 1000:
            raise ValueError("Text too long (max 1000 chars)")
        return v.strip()

class BatchRequest(BaseModel):
    texts: list[str]
    lang_code: str = "hi"

    @field_validator("texts")
    @classmethod
    def validate_batch(cls, v):
        if not v:
            raise ValueError("texts list is empty")
        if len(v) > settings.max_batch_size:
            raise ValueError(f"Max batch size is {settings.max_batch_size}")
        return v

@router.get("/health")
def health():
    return {"status": "ok", "version": settings.version}

@router.get("/languages")
def languages():
    return get_languages()

@router.post("/translate")
async def translate_text(req: TranslateRequest):
    try:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, partial(translate, req.text, req.lang_code)
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch")
async def translate_batch_texts(req: BatchRequest):
    try:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, partial(translate_batch, req.texts, req.lang_code)
        )
        return {"results": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))