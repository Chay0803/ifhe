import json
from typing import Any

from sqlalchemy.orm import Session

from models import AppConfig
from database import SessionLocal


DEFAULT_CONFIG = {
    "registration_links": {
        "ibs_bba_url": "https://ifheindia.org/Adm2026/student/BBA",
        "ibs_mba_url": "https://admissions.ibsindia.org/ibsat/registration/index.asp?utm_source=IFHE&utm_medium=IBS%20Hyderabad&utm_campaign=IBSAT2023",
        "ibs_emba_url": "https://www.ifheindia.org/exmba/",
        "ibs_phd_url": "https://www.ifheindia.org/IBS-Hyderabad/Admissions/PhD",
        "icfaitech_ug_url": "https://ifheindia.org/Adm2026/student/icfaitech2026",
        "icfaitech_pg_url": "https://ifheindia.org/icfaitech/PGAdmissions2026/",
        "icfaitech_phd_url": "https://www.ifheindia.org/icfaitech/phd-2025/",
        "law_ug_url": "https://ifheindia.org/Adm2026/student/ILSAT2026",
        "law_llm_url": "https://ifheindia.org/Adm2026/llm/LLMADM2026",
        "law_phd_url": "https://ifheindia.org/Adm2026/phdlaw/PhdLawADM2026",
        "arch_url": "https://ifheindia.org/Adm2026/student/BArch2026",
        "isoss_url": "https://ifheindia.org/Adm2026/isoss/ISOSSADM2026/",
        "isoss_phd_econ_url": "https://www.ifheindia.org/ICFAI-School-of-Social-Sciences/Admissions/PhD-Economics/",
        "isoss_phd_dspp_url": "https://www.ifheindia.org/ICFAI-School-of-Social-Sciences/Admissions/2024/PhD-DSPP2024/",
        "online_bba_url": "https://online.ifheindia.org/bba/",
        "online_mba_url": "https://online.ifheindia.org/?utm_source=IFHE-Website&utm_medium=referral",
        "distance_bba_url": "https://dlp.ifheindia.org/distance-bba",
        "distance_mba_url": "https://dlp.ifheindia.org/distance-mba",
        "applicant_login_url": "https://ifheindia.org/Adm2026/student/login",
        "apply_now_url": "https://ifheindia.org/online-registration",
    }
}


def _get_db() -> Session:
    return SessionLocal()


def get_app_config() -> dict[str, Any]:
    db = _get_db()
    try:
        record = db.query(AppConfig).filter(AppConfig.key == "app_config").first()
        if not record:
            return DEFAULT_CONFIG
        return json.loads(record.value)
    finally:
        db.close()


def save_app_config(payload: dict[str, Any]) -> dict[str, Any]:
    db = _get_db()
    try:
        record = db.query(AppConfig).filter(AppConfig.key == "app_config").first()
        if record is None:
            record = AppConfig(key="app_config", value="{}")
            db.add(record)

        merged = {**DEFAULT_CONFIG, **(json.loads(record.value) if record.value else {}), **payload}
        record.value = json.dumps(merged)
        db.commit()
        db.refresh(record)
        return merged
    finally:
        db.close()
