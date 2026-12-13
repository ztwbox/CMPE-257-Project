import sys
from pypdf import PdfReader

reader = PdfReader(sys.argv[1])
for page_number, page in enumerate(reader.pages, 1):
    print(f"\n===== PAGE {page_number} =====\n")
    print(page.extract_text() or "")
