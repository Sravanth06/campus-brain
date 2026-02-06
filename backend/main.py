from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import shutil
import os
from brain import initialize_index, get_answer
#############################
#############################
app = FastAPI()

# This creates a magic URL: http://localhost:8000/files/image.png
app.mount("/files", StaticFiles(directory="data"), name="files")

# Allow the frontend to talk to us (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create a folder to store uploaded files if it doesn't exist
os.makedirs("./data", exist_ok=True)

# Startup event: Load the brain when server starts
@app.on_event("startup")
def startup_event():
    initialize_index()

@app.get("/")
def home():
    return {"message": "Campus Brain Backend is Running!"}

# --- UPLOAD ENDPOINT ---
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # 1. Save the file to the ./data folder
    file_path = f"./data/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 2. Reload the brain to include this new file
    initialize_index()
    
    return {"status": "success", "filename": file.filename, "message": "File processed!"}

# --- SEARCH ENDPOINT ---
@app.get("/search")
def search(query: str):
    # 1. Ask the brain
    answer = get_answer(query)
    return {"question": query, "answer": answer}