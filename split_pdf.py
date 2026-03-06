import os
import re
from pypdf import PdfReader, PdfWriter

def extract_lastname_and_tin(page):
    """Extract last name and TIN from a PDF page."""
    text = page.extract_text()
    
    # Find last name (before the comma in employee name - all caps name pattern)
    lastname = None
    # Look for pattern like "ALBA, JOEL NATOR" after newline
    name_match = re.search(r'\n([A-Z][A-Z\s\-\.]+),\s+[A-Z]', text)
    if name_match:
        lastname = name_match.group(1).strip()
    
    # Find TIN - appears after date pattern "01/0112/31" followed by 12 digits
    tin = None
    # Pattern: MM/DDMM/DD followed by 12-digit TIN
    tin_match = re.search(r'\d{2}/\d{2}\d{2}/\d{2}(\d{12})', text)
    if tin_match:
        tin = tin_match.group(1)
    
    # Clean lastname - remove any extra spaces
    if lastname:
        lastname = re.sub(r'\s+', ' ', lastname).strip()
    
    return lastname, tin

def split_pdf(input_path, output_base_folder=None):
    """Split a PDF file into separate single-page PDFs."""
    if output_base_folder is None:
        output_base_folder = os.path.join(os.path.dirname(input_path), "split_output")
    
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    
    # Create folder for this PDF
    pdf_folder = os.path.join(output_base_folder, base_name)
    os.makedirs(pdf_folder, exist_ok=True)
    
    # Copy original PDF to the folder
    import shutil
    original_copy_path = os.path.join(pdf_folder, os.path.basename(input_path))
    shutil.copy2(input_path, original_copy_path)
    
    reader = PdfReader(input_path)
    total_pages = len(reader.pages)
    
    print(f"Processing: {input_path}")
    print(f"Total pages: {total_pages}")
    
    for page_num in range(total_pages):
        page = reader.pages[page_num]
        writer = PdfWriter()
        writer.add_page(page)
        
        # Extract lastname and TIN from page
        lastname, tin = extract_lastname_and_tin(page)
        
        # Create filename: LASTNAME_TIN_12312025.pdf
        if lastname and tin:
            output_filename = f"{lastname}_{tin}_12312025.pdf"
        else:
            # Fallback if extraction fails
            output_filename = f"{base_name}_page_{page_num + 1}.pdf"
            print(f"  WARNING: Could not extract data from page {page_num + 1}")
        
        output_path = os.path.join(pdf_folder, output_filename)
        
        # Handle duplicate filenames
        counter = 1
        original_output_path = output_path
        while os.path.exists(output_path):
            name, ext = os.path.splitext(original_output_path)
            output_path = f"{name}_{counter}{ext}"
            counter += 1
        
        with open(output_path, "wb") as output_file:
            writer.write(output_file)
        
        print(f"  Created: {os.path.basename(output_path)}")
    
    print(f"Done! {total_pages} pages + original saved to: {pdf_folder}")
    return total_pages

def split_all_pdfs_in_folder(input_folder, output_folder=None):
    """Split all PDFs in a folder."""
    if output_folder is None:
        output_folder = os.path.join(input_folder, "split_output")
    
    pdf_files = [f for f in os.listdir(input_folder) if f.lower().endswith('.pdf')]
    
    print(f"Found {len(pdf_files)} PDF files")
    
    total_extracted = 0
    for pdf_file in pdf_files:
        input_path = os.path.join(input_folder, pdf_file)
        total_extracted += split_pdf(input_path, output_folder)
    
    print(f"\nTotal pages extracted: {total_extracted}")

if __name__ == "__main__":
    data_folder = os.path.join(os.path.dirname(__file__), "data")
    
    # Option 1: Split a single PDF
    # split_pdf(r"C:\Users\DELL\Desktop\filename_automation\data\2025-001 - 18 employees.pdf")
    
    # Option 2: Split all PDFs in the data folder
    split_all_pdfs_in_folder(data_folder)
