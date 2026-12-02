import io

import pypdfium2


def extract_text_layer(file_bytes: bytes) -> list[str]:
    if not file_bytes.startswith(b"%PDF"):
        return []
    document = pypdfium2.PdfDocument(io.BytesIO(file_bytes))
    try:
        lines = []
        for page_index in range(min(3, len(document))):
            text_page = document[page_index].get_textpage()
            text = text_page.get_text_range()
            for line in text.splitlines():
                line = line.strip()
                if line:
                    lines.append(line)
        return lines
    finally:
        document.close()
