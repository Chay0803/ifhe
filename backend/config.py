"""
Central application configuration.

Holds environment-driven settings AND the hardcoded static config
(contact details, URLs) that must NEVER be answered via RAG, per the
"Static Responses" section of the spec.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    groq_model: str = Field(default="llama-3.3-70b-versatile", alias="GROQ_MODEL")

    database_url: str = Field(default="sqlite:///./data/ifhe_chatbot.db", alias="DATABASE_URL")

    chroma_persist_dir: str = Field(default="./data/chroma_store", alias="CHROMA_PERSIST_DIR")
    chroma_collection_name: str = Field(default="ifhe_knowledge_base", alias="CHROMA_COLLECTION_NAME")

    embedding_model: str = Field(default="all-MiniLM-L6-v2", alias="EMBEDDING_MODEL")

    allowed_origins: str = Field(default="http://localhost:8080,http://127.0.0.1:8080", alias="ALLOWED_ORIGINS")

    app_url: str = Field(default="http://localhost:8080", alias="APP_URL")
    frontend_dev_url: str = Field(default="", alias="FRONTEND_DEV_URL")
    start_frontend: bool = Field(default=False, alias="START_FRONTEND")
    open_browser: bool = Field(default=True, alias="OPEN_BROWSER")
    wotnot_lead_api_url: str = Field(
        default="https://www.icfaiuniversity.in/WotnotLeadAPI/Wotnot/PostODLUTM/",
        alias="WOTNOT_LEAD_API_URL",
    )
    wotnot_lead_api_timeout_seconds: int = Field(default=8, alias="WOTNOT_LEAD_API_TIMEOUT_SECONDS")

    rag_top_k: int = Field(default=5, alias="RAG_TOP_K")
    lead_trigger_threshold: int = Field(default=2, alias="LEAD_TRIGGER_THRESHOLD")

    class Config:
        env_file = ".env"
        populate_by_name = True

    @property
    def cors_origins(self) -> list[str]:
        origins = [o.strip() for o in self.allowed_origins.split(",") if o.strip()]
        if self.app_url and self.app_url not in origins:
            origins.append(self.app_url)
        return origins

    @property
    def ai_api_key(self) -> str:
        return self.groq_api_key


@lru_cache
def get_settings() -> Settings:
    return Settings()


# ---------------------------------------------------------------------------
# STATIC CONFIG — never hallucinated, never routed through RAG or the LLM.
# Edit these values directly for your institution.
# ---------------------------------------------------------------------------
REGISTRATION_LINKS_CONFIG = {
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

STATIC_CONFIG = {
    "institution_name": "ICFAI Foundation for Higher Education (IFHE)",
    "phone": "18005990767",
    "email": "ifheadmissions@icfaiuniversity.in",
    "website": "https://www.ifheindia.org",
    "apply_now_url": REGISTRATION_LINKS_CONFIG["apply_now_url"],
    "google_maps_url": "https://maps.google.com/?q=IFHE+Donthanapally+Shankarapalli+Road+Hyderabad",
    "address": "Donthanapally, Shankarapalli Road, Hyderabad, Telangana - 501203",
    "office_hours": "Monday - Saturday, 9:30 AM - 5:30 PM (IST)",
    "admission_contact": "Toll Free: 18005990767; Telangana: 8498053801; Andhra Pradesh: 9160191166; BBA Admissions: ifheadmissions@icfaiuniversity.in; MBA Admissions: ibsat@ibsindia.org",
    "social_links": {
        "facebook": "https://facebook.com/ifheindia",
        "instagram": "https://instagram.com/ifheindia",
        "linkedin": "https://linkedin.com/school/ifhe-india",
        "youtube": "https://youtube.com/@ifheindia",
    },
}


def get_public_config() -> dict:
    from services.config_service import get_app_config

    stored_config = get_app_config()
    registration_links = stored_config.get("registration_links", REGISTRATION_LINKS_CONFIG)
    return {
        "registration_links": registration_links,
        "static_config": STATIC_CONFIG,
    }

# Keyword -> static config key routing table used by the intent/static engine
STATIC_INTENT_KEYWORDS = {
    "phone": ["phone", "call", "contact number", "mobile", "helpline"],
    "email": ["email", "e-mail", "mail id"],
    "website": ["website", "site", "url", "web address"],
    "address": ["address", "location", "where is", "campus address"],
    "google_maps_url": ["map", "directions", "how to reach"],
    "apply_now_url": ["apply now", "application link", "how to apply online", "apply link"],
    "office_hours": ["office hours", "timing", "open hours", "working hours"],
    "admission_contact": ["admission office", "admission contact", "counsellor contact"],
}
