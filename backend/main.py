from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import shutil
import os
import brain
import uvicorn

app = FastAPI()

# --- 1. ENABLE CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. STARTUP EVENT (UPDATED) ---
@app.on_event("startup")
async def startup_event():
    # We changed the name in brain.py to 'update_index'
    brain.update_index() 

# --- 3. API ENDPOINTS ---
@app.get("/")
def read_root():
    return {"status": "Campus Brain is Online 🚀"}

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not os.path.exists("./data"):
        os.makedirs("./data")
        
    file_location = f"./data/{file.filename}"
    with open(file_location, "wb+") as file_object:
        shutil.copyfileobj(file.file, file_object)
    
    # Trigger the smart scan immediately after upload
    brain.update_index()
    return {"info": f"file '{file.filename}' saved at '{file_location}'"}

@app.get("/search")
def search(query: str):
    answer = brain.get_answer(query)
    return {"answer": answer}

# --- 4. SERVE FILES ---
if not os.path.exists("./data"):
    os.makedirs("./data")
app.mount("/files", StaticFiles(directory="./data"), name="files")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)