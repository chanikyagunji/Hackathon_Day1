import os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW, CLEAN, REPORTS, SQLDIR = (os.path.join(ROOT, d) for d in ("data/raw", "data/clean", "reports", "sql"))
for d in (CLEAN, REPORTS): os.makedirs(d, exist_ok=True)

# ---- change these for your machine (or set the environment variables) ----
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "root")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
DB_NAME = "Retail_Sales_DWH"
# DB_URL=sqlite:///test.db lets you try the pipeline without MySQL
DB_URL = os.getenv("DB_URL", f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{DB_NAME}")
SERVER_URL = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/"

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")
CITY_MAP = {"bombay": "Mumbai", "mumbai": "Mumbai", "bangalore": "Bengaluru", "bengaluru": "Bengaluru",
            "new delhi": "Delhi", "delhi": "Delhi", "chennai": "Chennai", "madras": "Chennai", "hyderabad": "Hyderabad"}
STATE_MAP = {"tn": "Tamil Nadu", "tamil nadu": "Tamil Nadu", "mh": "Maharashtra", "maharashtra": "Maharashtra",
             "ka": "Karnataka", "karnataka": "Karnataka", "ts": "Telangana", "telangana": "Telangana", "delhi": "Delhi", "dl": "Delhi"}
CITY_TO_STATE = {"Chennai": "Tamil Nadu", "Mumbai": "Maharashtra", "Bengaluru": "Karnataka", "Hyderabad": "Telangana", "Delhi": "Delhi"}
