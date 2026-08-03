from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.api.deps import verify_api_key
from app.api.response import APIResponse


router = APIRouter(
    prefix="/file",
    tags=["File"],
    dependencies=[Depends(verify_api_key)],
)

# Resolve template file paths relative to the project root
_TEMPLATES_DIR = Path(__file__).resolve().parent.parent.parent.parent / "templates"
_RESEARCH_TEMPLATE = _TEMPLATES_DIR / "template-input-data.xlsx"
_KEYWORD_TEMPLATE = _TEMPLATES_DIR / "template-keyword-data.xlsx"


@router.get(
    "/template-file",
    response_class=FileResponse,
    responses={
        200: {
            "description": "Excel template file for research data upload",
            "content": {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": {}},
        },
        404: {"model": APIResponse, "description": "Template file not found"},
    },
)
def download_research_template():
    if not _RESEARCH_TEMPLATE.exists():
        raise HTTPException(status_code=404, detail="Research template file not found on server")

    return FileResponse(
        path=str(_RESEARCH_TEMPLATE),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="template-input-data.xlsx",
    )


@router.get(
    "/template-file-keyword",
    response_class=FileResponse,
    responses={
        200: {
            "description": "Excel template file for keyword data upload",
            "content": {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": {}},
        },
        404: {"model": APIResponse, "description": "Template file not found"},
    },
)
def download_keyword_template():
    if not _KEYWORD_TEMPLATE.exists():
        raise HTTPException(status_code=404, detail="Keyword template file not found on server")

    return FileResponse(
        path=str(_KEYWORD_TEMPLATE),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="template-keyword-data.xlsx",
    )

