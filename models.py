from sqlalchemy import Column, Integer, Float, String
from database import Base

class Test(Base):
    __tablename__ = "tests"

    id = Column(Integer, primary_key=True, index=True)
    user = Column(String)
    lt1 = Column(Float)
    lt2 = Column(Float)
    dmax = Column(Float)
