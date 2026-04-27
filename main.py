import io
from fastapi import FastAPI, File, UploadFile, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Item(BaseModel):
    text: str = None
    is_done: bool = False


class MessagePayload(BaseModel):
    message: str

items = []

# curl -X GET "http://127.0.0.1:8000"
@app.get("/")
def root():
    return {"Hello":"World"}

# curl -X POST -H "Content-Type: application/json" -d "{\"text\":\"apple\"}" "http://127.0.0.1:8000/items"
# [{"text":"apple","is_done":false}]
# curl -X POST -H "Content-Type: application/json" "http://127.0.0.1:8000/items?item=orange"
@app.post("/items")
def create_item(item : Item):
    items.append(item)
    return items

# curl -X GET "http://127.0.0.1:8000/items/1"
@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    if item_id < len(items):
        item = items[item_id]
        return item
    else:
        raise HTTPException(status_code=404, detail="Item not found")

# curl -X GET "http://127.0.0.1:8000/items?limit=1
# curl -X GET "http://127.0.0.1:8000/items"
@app.get("/items", response_model=list[Item])
def list_item(limit: int = 10):
    return items[0: limit]

# C:\Users\NandhaKumarU\Downloads
# curl -X POST -F "file=@C:\Users\NandhaKumarU\Desktop\test.txt" http://127.0.0.1:8000/upload
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()
    pdf_stream = io.BytesIO(content)
    reader = PdfReader(pdf_stream)
    extracted_text = ""
    for page in reader.pages:
        extracted_text += page.extract_text() + "\n"
    # text = content.decode("utf-8", errors="ignore")
    return {"filename": file.filename, "text":extracted_text.strip()}


@app.post('/message')
def handle_message(payload: MessagePayload):
    # FastAPI automatically parses the JSON body into 'payload'
    user_message = payload.message
    
    # Returning a dict automatically converts to JSON (no jsonify needed)
    return {
        "status": "success",
        "reply": f"Processed: {user_message}"
    }

# python -m uvicorn main:app --reload

# python -m uvicorn main:app --reload