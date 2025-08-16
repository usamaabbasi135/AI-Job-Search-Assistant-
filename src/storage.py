from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, UniqueConstraint
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
import json

Base = declarative_base()

class ProfileRow(Base):
    __tablename__ = "profiles"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    email = Column(String, index=True)
    phone = Column(String)
    title = Column(String, index=True)
    years_experience = Column(String)  # keep flexible for now
    skills_json = Column(Text)
    tools_json = Column(Text)
    industries_json = Column(Text)
    education_json = Column(Text)
    locations_json = Column(Text)      # we’ll use {"current": "..."}
    summary = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    __table_args__ = (UniqueConstraint("email", name="uq_profiles_email"),)

def get_session(db_path: str = "jobs.db"):
    engine = create_engine(f"sqlite:///{db_path}", echo=False, future=True)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()

def save_profile(profile: dict, db_path: str = "jobs.db") -> int:
    """
    Persist a normalized profile dict into SQLite. Returns profile_id.
    Upserts on email (replace latest with new).
    """
    s = get_session(db_path)
    try:
        # simple upsert by email (common MVP choice)
        existing = None
        if profile.get("email"):
            existing = s.query(ProfileRow).filter_by(email=profile["email"]).order_by(ProfileRow.id.desc()).first()

        row = existing or ProfileRow()
        row.name = profile.get("name")
        row.email = profile.get("email")
        row.phone = profile.get("phone")
        row.title = profile.get("title")
        # store lists/objects as JSON
        row.years_experience = str(profile.get("years_experience"))
        row.skills_json = json.dumps(profile.get("skills", []))
        row.tools_json = json.dumps(profile.get("tools", []))
        row.industries_json = json.dumps(profile.get("industries", []))
        row.education_json = json.dumps(profile.get("education", []))
        row.locations_json = json.dumps(profile.get("locations", {"current": None}))
        row.summary = profile.get("summary")

        s.add(row)
        s.commit()
        return row.id
    finally:
        s.close()

def get_latest_profile(db_path: str = "jobs.db") -> dict | None:
    s = get_session(db_path)
    try:
        row = s.query(ProfileRow).order_by(ProfileRow.id.desc()).first()
        if not row:
            return None
        return {
            "id": row.id,
            "name": row.name,
            "email": row.email,
            "phone": row.phone,
            "title": row.title,
            "years_experience": row.years_experience,
            "skills": json.loads(row.skills_json or "[]"),
            "tools": json.loads(row.tools_json or "[]"),
            "industries": json.loads(row.industries_json or "[]"),
            "education": json.loads(row.education_json or "[]"),
            "locations": json.loads(row.locations_json or '{"current": null}'),
            "summary": row.summary,
            "created_at": row.created_at.isoformat(),
        }
    finally:
        s.close()
