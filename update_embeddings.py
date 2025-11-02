# from langchain_community.document_loaders import TextLoader, PyPDFLoader, CSVLoader
# from langchain.text_splitter import RecursiveCharacterTextSplitter, MarkdownHeaderTextSplitter
# from langchain_community.embeddings import SentenceTransformerEmbeddings
# from langchain_community.vectorstores import FAISS
# import os

# # Flexible document loading
# def load_document(file_path):
#     """Load a document based on its file extension"""
#     _, ext = os.path.splitext(file_path)
#     ext = ext.lower()

#     try:
#         if ext == '.txt':
#             loader = TextLoader(file_path, encoding="utf-8")
#         elif ext == '.pdf':
#             loader = PyPDFLoader(file_path)
#         elif ext == '.csv':
#             loader = CSVLoader(file_path)
#         else:
#             print(f"Unsupported file type: {ext}")
#             return None

#         return loader.load()
#     except Exception as e:
#         print(f"Error loading document: {e}")
#         return None

# # Specify file path
# file_path = "./pdf/CU-Admission-Procedure-2025.txt"

# documents = load_document(file_path)
# if not documents:
#     print("Failed to load document. Exiting.")
#     exit(1)

# print(f"Loaded document '{file_path}' with {len(documents)} pages")

# # Adaptive chunking
# header_splitter = MarkdownHeaderTextSplitter(
#     headers_to_split_on=[
#         ("#", "header1"),
#         ("##", "header2"),
#         ("###", "header3"),
#         ("####", "header4"),
#         ("#####", "header5"),
#     ]
# )

# try:
#     markdown_docs = []
#     for doc in documents:
#         header_splits = header_splitter.split_text(doc.page_content)
#         for split in header_splits:
#             split.metadata.update(doc.metadata)
#             markdown_docs.append(split)

#     if len(markdown_docs) > 1:
#         print(f"Split document by headers into {len(markdown_docs)} sections")
#         chunks = markdown_docs
#     else:
#         raise ValueError("Header splitting produced too few chunks")
# except:
#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=1200,
#         chunk_overlap=250
#     )
#     chunks = splitter.split_documents(documents)
#     print(f"Split into {len(chunks)} chunks by character")

# if len(chunks) < 5:
#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=1000,
#         chunk_overlap=200
#     )
#     chunks = splitter.split_documents(chunks)
#     print(f"Further split into {len(chunks)} chunks")

# print(f"Final document split: {len(chunks)} chunks")

# # Add metadata
# for i, chunk in enumerate(chunks):
#     chunk.metadata["chunk_id"] = i

# # Create embeddings
# embeddings = SentenceTransformerEmbeddings(model_name="all-mpnet-base-v2")

# db = FAISS.from_documents(chunks, embeddings)
# db.save_local("faiss_index")

# print("FAISS index updated successfully.")