from docx import Document
import io

def create_docx_from_text(text: str) -> io.BytesIO:
    """
    Creates a .docx file in memory from a string of text.
    """
    document = Document()
    document.add_paragraph(text)
    
    file_stream = io.BytesIO()
    document.save(file_stream)
    file_stream.seek(0)
    
    return file_stream
