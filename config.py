import os
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR=Path(__file__).resolve().parent
load_dotenv(BASE_DIR/".env")
APP_NAME="LogiTrack Pro"
DB_CONFIG={"host":os.getenv("DB_HOST","localhost"),"port":int(os.getenv("DB_PORT","3306")),
"user":os.getenv("DB_USER","root"),"password":os.getenv("DB_PASSWORD","123456"),
"database":os.getenv("DB_NAME","logistics_db"),"connection_timeout":5}
APP_USERNAME=os.getenv("APP_USERNAME","admin")
APP_PASSWORD=os.getenv("APP_PASSWORD","123")
COLORS={"navy":"#102746","blue":"#1456B8","bg":"#F3F6FB","surface":"#FFFFFF",
"text":"#17243A","muted":"#6C7A90","green":"#159B68","orange":"#E99A22","red":"#D94A50","border":"#DFE6F0"}
