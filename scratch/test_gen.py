import sys
import os
# Add current directory to path so we can import src
sys.path.append(os.getcwd())

from src.generator import Generator

def test_generator():
    print("Initializing Generator...")
    gen = Generator()
    
    dummy_query = "brick"
    dummy_chunks = [
        {
            "text": "The brick should conform to IS 1077:1992. This is a common requirement for building materials.",
            "page_num": 10,
            "clause": "3.1"
        },
        {
            "text": "According to NBC, use IS 2185 for hollow blocks. This ensures structural integrity.",
            "page_num": 15,
            "clause": "4.2"
        }
    ]
    
    print("Calling generate_response...")
    result = gen.generate_response("test_id", dummy_query, dummy_chunks)
    print("Result received!")
    print(result)

if __name__ == "__main__":
    test_generator()
