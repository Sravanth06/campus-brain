import os
import io
from groq import Groq
from llama_index.core import SimpleDirectoryReader
import pytesseract
from PIL import Image, ImageOps
import fitz  # This is PyMuPDF

# --- CONFIGURATION ---
# 1. PASTE YOUR GROQ KEY HERE
GROQ_API_KEY = "PASTE_YOUR_KEY_HERE"

# 2. VERIFY YOUR TESSERACT PATH
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

client = Groq(api_key=GROQ_API_KEY)
context_data = ""

def get_text_from_image(image_source):
    """
    Reads text from an image source (file path or image object) using Tesseract.
    """
    try:
        # Check if input is a file path string or an actual Image object
        if isinstance(image_source, str):
            img = Image.open(image_source)
            filename = os.path.basename(image_source)
        else:
            img = image_source # It's already an image object from the PDF
            filename = "PDF Page"

        img = ImageOps.grayscale(img)
        custom_config = r'--psm 6' # Table mode
        
        text = pytesseract.image_to_string(img, config=custom_config)
        
        print(f"   📸 Read {len(text)} characters from {filename}")
        return text
    except Exception as e:
        print(f"   ❌ Failed to read image: {e}")
        return ""

def get_text_from_pdf_ocr(pdf_path):
    """
    Converts PDF pages to images and runs OCR on them.
    """
    text_content = ""
    try:
        # Open the PDF
        doc = fitz.open(pdf_path)
        print(f"   📄 Processing PDF: {os.path.basename(pdf_path)} ({len(doc)} pages)...")
        
        for page_num, page in enumerate(doc):
            # 1. Convert page to an image (Pixmap)
            pix = page.get_pixmap(dpi=300) # High DPI for better OCR
            
            # 2. Convert to format PIL understands
            img_data = pix.tobytes("png")
            img_obj = Image.open(io.BytesIO(img_data))
            
            # 3. Send to OCR
            page_text = get_text_from_image(img_obj)
            text_content += f"\n--- Page {page_num + 1} ---\n{page_text}"
            
        return text_content
    except Exception as e:
        print(f"   ❌ Failed to process PDF {pdf_path}: {e}")
        return ""

def initialize_index():
    global context_data
    context_data = "" 
    
    if os.path.exists("./data") and len(os.listdir("./data")) > 0:
        print("📂 Scanning files...")
        
        # 1. Loop through ALL files manually to decide how to read them
        for filename in os.listdir("./data"):
            file_path = os.path.join("./data", filename)
            
            # CASE A: Images (.png, .jpg)
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                image_text = get_text_from_image(file_path)
                context_data += f"\n\n--- Content from Image: {filename} ---\n{image_text}"
            
            # CASE B: PDFs (Scan them as images!)
            elif filename.lower().endswith('.pdf'):
                pdf_text = get_text_from_pdf_ocr(file_path)
                context_data += f"\n\n--- Content from PDF: {filename} ---\n{pdf_text}"
            
            # CASE C: Text Files (txt, csv, etc.) - Use Standard Loader
            elif filename.lower().endswith(('.txt', '.csv', '.md')):
                try:
                    # We load just this one file
                    docs = SimpleDirectoryReader(input_files=[file_path]).load_data()
                    context_data += f"\n\n--- Content from File: {filename} ---\n{docs[0].text}"
                except:
                    pass

        print("✅ Brain loaded with Images + Scanned PDFs!")
    else:
        print("⚠️ Data folder is empty.")

def get_answer(question: str):
    global context_data
    if not context_data:
        return "Please upload a document first."
    
    safe_context = context_data[:25000]
    
    prompt = f"""
    You are a university assistant. Use the context to answer the question.
    
    CRITICAL INSTRUCTION FOR CITATIONS:
    - The context below contains sections that look like: "--- Content from Image: MyFile.png ---" or "--- Content from PDF: MyFile.pdf ---".
    - If you find the answer in that section, you MUST end your response with:
      [SOURCE: MyFile.pdf] (or whatever the filename is).
    - Do NOT use generic names. Copy the exact filename found in the header lines.
    - Answer as simply and shortly as possible.

    CONTEXT:
    {safe_context}

    QUESTION:
    {question}
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Error with Groq: {str(e)}"

