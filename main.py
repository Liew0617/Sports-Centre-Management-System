import sys
sys.dont_write_bytecode = True  # Keep the project folder free of __pycache__ files.

"""Application launcher. All application logic is organized in separate modules."""
from app import start_application


if __name__ == "__main__":
    start_application()
