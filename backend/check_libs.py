import importlib

libs = ["fastapi", "uvicorn", "multipart", "pdfplumber", "docx", "nltk",
        "numpy", "pandas", "sklearn", "joblib", "sqlalchemy", "psycopg2", "dotenv"]

for lib in libs:
    try:
        importlib.import_module(lib)
        print("OK      ", lib)
    except Exception as e:
        print("BLOCKED ", lib, "->", str(e)[:80])