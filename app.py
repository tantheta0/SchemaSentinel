from fastapi import FastAPI
from fastapi import UploadFile
import pandas as pd

app = FastAPI()

@app.get("/")
def home():
    return {"message": "SchemaSentinel is running"}
@app.post("/upload")
def upload(file: UploadFile):
    data = pd.read_csv(file.file)
    return {"rows": len(data), "columns": list(data.columns)}