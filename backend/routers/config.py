from typing import Any

from fastapi import APIRouter, Body

from config import get_public_config
from services.config_service import get_app_config, save_app_config

router = APIRouter(tags=["Config"])


@router.get("/config")
def get_config():
    public_config = get_public_config()
    public_config["stored_config"] = get_app_config()
    return public_config


@router.post("/config")
def update_config(payload: dict[str, Any] = Body(...)):
    return save_app_config(payload)
