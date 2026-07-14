from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base, SessionLocal
from routers import interactions, chat
import models  # noqa: F401 – ensures models are registered before create_all


def seed_data():
    """Seed demo HCPs and materials if the DB is empty."""
    db = SessionLocal()
    try:
        if db.query(models.HCP).count() == 0:
            demo_hcps = [
                models.HCP(name="Dr. Sarah Smith", specialty="Cardiologist", clinic="City Heart Clinic", email="ssmith@cityheart.com", phone="555-0101", territory="North"),
                models.HCP(name="Dr. James Patel", specialty="Oncologist", clinic="Regional Cancer Center", email="jpatel@rcc.com", phone="555-0102", territory="South"),
                models.HCP(name="Dr. Lisa Chen", specialty="Neurologist", clinic="Metro Neuro Institute", email="lchen@mni.com", phone="555-0103", territory="East"),
            ]
            db.add_all(demo_hcps)

        if db.query(models.Material).count() == 0:
            demo_materials = [
                models.Material(name="Product X Efficacy Brochure", category="brochure", product="Product X", description="Clinical efficacy data for Product X"),
                models.Material(name="Product X Sample Pack", category="sample", product="Product X", description="30-day sample supply"),
                models.Material(name="CardioGuard Clinical Study", category="study", product="CardioGuard", description="Phase III RCT results"),
                models.Material(name="NeuroMax Detail Aid", category="detail aid", product="NeuroMax", description="Visual aid for neurologist visits"),
                models.Material(name="OncoPrime Brochure", category="brochure", product="OncoPrime", description="Mechanism of action overview"),
            ]
            db.add_all(demo_materials)

        db.commit()
    finally:
        db.close()


def create_app() -> FastAPI:
    Base.metadata.create_all(bind=engine)

    app = FastAPI(
        title="CRM HCP Module API",
        description="AI-First CRM for pharmaceutical field representatives",
        version="1.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(interactions.router)
    app.include_router(chat.router)

    @app.on_event("startup")
    async def startup():
        seed_data()

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
