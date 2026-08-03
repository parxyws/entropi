import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.api.deps import initialize_db, verify_api_key
from app.api.response import APIResponse, success_response
from app.services.research import ResearchResult, create_research_data


router = APIRouter(
    prefix="/research",
    tags=["Research"],
    dependencies=[Depends(verify_api_key)],
)


@router.post("/upload", response_model=APIResponse[ResearchResult])
async def upload_research_data(file: UploadFile = File(...), session: Session = Depends(initialize_db)):
    suffix = Path(file.filename).suffix if file.filename else ".xlsx"
    tmp_path = None
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = Path(tmp.name)

    try:
        result = create_research_data(tmp_path=str(tmp_path), session=session)
        return success_response(
            data=result,
            message="Data uploaded successfully",
            code=200,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


