import os
import io
from groq import Groq
from llama_index.core import SimpleDirectoryReader
import pytesseract
from PIL import Image, ImageOps
import fitz  # PyMuPDF

# --- CONFIGURATION ---
# 1. PASTE YOUR GROQ KEY HERE
GROQ_API_KEY = "api-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX"

# 2. VERIFY YOUR TESSERACT PATH
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

client = Groq(api_key=GROQ_API_KEY)

# --- GLOBAL MEMORY ---
context_data = ""           # Stores the actual text
processed_files = set()     # Stores names of files we have already read

def get_text_from_image(image_source):
    """ Reads text from an image source using Tesseract. """
    try:
        if isinstance(image_source, str):
            img = Image.open(image_source)
            filename = os.path.basename(image_source)
        else:
            img = image_source 
            filename = "PDF Page"

        img = ImageOps.grayscale(img)
        custom_config = r'--psm 6' 
        text = pytesseract.image_to_string(img, config=custom_config)
        return text
    except Exception as e:
        print(f"   ❌ Failed to read image: {e}")
        return ""

def get_text_from_pdf_ocr(pdf_path):
    """ Converts PDF pages to images and runs OCR on them. """
    text_content = ""
    try:
        doc = fitz.open(pdf_path)
        for page_num, page in enumerate(doc):
            pix = page.get_pixmap(dpi=300) 
            img_data = pix.tobytes("png")
            img_obj = Image.open(io.BytesIO(img_data))
            page_text = get_text_from_image(img_obj)
            text_content += f"\n--- Page {page_num + 1} ---\n{page_text}"
        return text_content
    except Exception as e:
        print(f"   ❌ Failed to process PDF {pdf_path}: {e}")
        return ""

def update_index():
    """ 
    SMART SCANNER: Only reads files that are NOT in the 'processed_files' set.
    """
    global context_data, processed_files
    
    if not os.path.exists("./data"):
        print("⚠️ Data folder missing.")
        return

    # Get list of current files in folder
    current_files = set(os.listdir("./data"))
    
    # Calculate which files are new
    new_files = current_files - processed_files
    
    if not new_files:
        # No new files? Do nothing. Instant return.
        return 

    print(f"📂 Found {len(new_files)} new files. Scanning...")

    for filename in new_files:
        file_path = os.path.join("./data", filename)
        file_text = ""
        
        try:
            # CASE A: Images
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                print(f"   📸 Processing New Image: {filename}")
                file_text = get_text_from_image(file_path)
                context_data += f"\n\n--- Content from Image: {filename} ---\n{file_text}"
            
            # CASE B: PDFs
            elif filename.lower().endswith('.pdf'):
                print(f"   📄 Processing New PDF: {filename}")
                file_text = get_text_from_pdf_ocr(file_path)
                context_data += f"\n\n--- Content from PDF: {filename} ---\n{file_text}"
            
            # CASE C: Text Files (The one your bot makes)
            elif filename.lower().endswith(('.txt', '.csv', '.md')):
                print(f"   📝 Processing New Text: {filename}")
                with open(file_path, "r", encoding="utf-8") as f:
                    file_text = f.read()
                context_data += f"\n\n--- Content from File: {filename} ---\n{file_text}"

            # Mark as processed so we don't read it again
            processed_files.add(filename)
            
        except Exception as e:
            print(f"   ❌ Error reading {filename}: {e}")

    print("✅ Memory Updated!")

def get_answer(question: str):
    global context_data
    
    # 1. Quick check for new files (Fast!)
    update_index()
    
    if not context_data:
        return "Please upload a document first."
    
    # 2. Truncate to avoid token limits
    safe_context = context_data[:25000]
    
    prompt = f"""
    You are a university assistant. Use the context to answer the question.
    
    CRITICAL INSTRUCTION FOR CITATIONS:
    - If you use information from a file, end the sentence with [SOURCE: filename.ext].
    - Example: The exam is cancelled [SOURCE: notice.txt].
    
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