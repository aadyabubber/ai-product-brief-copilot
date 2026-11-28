import pymupdf  # PyMuPDF: reads PDF files

MAX_CHARS = 500


def load_chunks(pdf_path):
    chunks = []
    doc = pymupdf.open(pdf_path)
    for page_number, page in enumerate(doc, start=1):
        text = page.get_text()
         # TODO 1: split the text into paragraphs. Paragraphs are separated by blank line.
        paragraphs = []
        for block in page.get_text("blocks"):
            paragraphs.append(block[4]) # position 4 is the text in the tuple of blocks 
        # TODO 2: combine paragraphs into one chunk until it reaches MAX_CHARS, then start a new chunk.
        current = ""
        for paragraph in paragraphs:
            clean = paragraph.strip()
            if clean == "":
                continue
            if current == "":
                current = clean
            elif len(current) + 1 + len(clean) > MAX_CHARS:
                chunks.append({"text": current, "page": page_number})  # save the finished chunk; this is the same line as TODO 3
                current = clean
            else:
                current = current + " " + clean
        # TODO 3: add each finished chunk to the list as {"text": ..., "page": page_number}.
        if current != "":
            chunks.append({"text": current, "page": page_number})  # save the last chunk for this page
    return chunks


if __name__ == "__main__":
    result = load_chunks("data/product_brief.pdf")
    print(len(result), "chunks")
    for c in result[:3]:
        print(c["page"], c["text"][:80])