
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


# =====================================================
# 1. PROVIDE THE HANDBOOK TEXT
# =====================================================
# This is our original document.
# We want to divide it into smaller chunks.

handbook = (
    "Late assignments lose 10% of marks per day. "
    "Students must keep 75% attendance to sit the final exam. "
    "The library opens at 8 AM on weekdays. "
    "The school bus leaves at 7:30 AM."
)


# =====================================================
# 2. CREATE TEXT SPLITTER
# =====================================================
# RecursiveCharacterTextSplitter divides large text
# into smaller chunks while trying to preserve meaning.

splitter = RecursiveCharacterTextSplitter(

    chunk_size=60,       # Maximum target chunk size in characters

    chunk_overlap=0,     # No repeated text between chunks

    separators=[". ", " "],  # First try sentence boundaries,
                             # then spaces if necessary

    keep_separator="end"     # Keep separator at the end
)


# =====================================================
# 3. SPLIT THE HANDBOOK INTO CHUNKS
# =====================================================
# split_text() takes the original text
# and returns a list of smaller text chunks.

chunks = splitter.split_text(handbook)


# =====================================================
# 4. CONVERT CHUNKS INTO DOCUMENT OBJECTS
# =====================================================
# Each chunk becomes a LangChain Document.
#
# page_content = actual text
# metadata = additional information about the chunk

docs = [
    Document(
        page_content=c,
        metadata={
            "source": "handbook.txt",
            "chunk": i
        }
    )
    for i, c in enumerate(chunks)
]


# =====================================================
# 5. DISPLAY DOCUMENTS
# =====================================================
# Print each chunk with its metadata.

for d in docs:
    print(d.metadata, "|", d.page_content)
