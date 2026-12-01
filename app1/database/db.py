# C:\Aquacore_Dash\app1\database\db.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_ROOT_DIR = os.path.dirname(_APP_DIR)

DB_PATH = os.path.join(_ROOT_DIR, "Base_de_Datos", "Aquacore_Mig.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

def get_session():
    return Session()