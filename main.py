from fastapi import FastAPI, HTTPException
from analysis import analyze, zones
from database import SessionLocal, engine
from models import Base, Test
from auth import User, get_password_hash, verify_password
from reportlab.pdfgen import canvas

app = FastAPI()

# crea tabelle
Base.metadata.create_all(bind=engine)
User.metadata.create_all(bind=engine)

# -------------------------
# AUTH
# -------------------------

@app.post("/register")
def register_user(data: dict):
    db = SessionLocal()
    if db.query(User).filter(User.email == data["email"]).first():
        db.close()
        raise HTTPException(status_code=400, detail="Utente già esistente")
    user = User(
        email=data["email"],
        hashed_password=get_password_hash(data["password"])
    )
    db.add(user)
    db.commit()
    db.close()
    return {"msg": "Registrazione avvenuta"}

@app.post("/login")
def login_user(data: dict):
    db = SessionLocal()
    user = db.query(User).filter(User.email == data["email"]).first()
    db.close()
    if not user or not verify_password(data["password"], user.hashed_password):
        raise HTTPException(status_code=400, detail="Credenziali errate")
    return {"msg": "Login riuscito"}

# -------------------------
# ANALISI
# -------------------------

@app.post("/analyze")
def run_analysis(data: dict):
    results = analyze(data["data"])
    z = zones(results[0], results[1])

    db = SessionLocal()
    new_test = Test(
        user=data["user"],
        lt1=results[0],
        lt2=results[1],
        dmax=results[2]
    )
    db.add(new_test)
    db.commit()
    db.close()

    return {
        "lt1": results[0],
        "lt2": results[1],
        "dmax": results[2],
        "zones": z
    }

# -------------------------
# STORICO
# -------------------------

@app.get("/tests/{user}")
def get_tests(user: str):
    db = SessionLocal()
    tests = db.query(Test).filter(Test.user == user).all()
    db.close()
    return tests

# -------------------------
# PDF
# -------------------------

@app.get("/pdf/{user}")
def generate_pdf(user: str):
    file = f"{user}_report.pdf"
    c = canvas.Canvas(file)

    c.drawString(100, 750, f"Report {user}")

    db = SessionLocal()
    tests = db.query(Test).filter(Test.user == user).all()

    y = 700
    for t in tests:
        c.drawString(100, y, f"LT1:{t.lt1} LT2:{t.lt2} Dmax:{t.dmax}")
        y -= 20

    db.close()
    c.save()

    return {"file": file}
