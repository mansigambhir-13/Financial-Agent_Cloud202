"""
Quick setup test for Financial Advisory Agent
"""

import os
import sys
from pathlib import Path

print("=" * 60)
print("Financial Advisory Agent - Setup Test")
print("=" * 60)

# Test 1: Check Python version
print(f"\n[OK] Python version: {sys.version}")

# Test 2: Check environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print(f"[OK] OpenAI API Key loaded: {api_key[:10]}...")
    else:
        print("[ERROR] OpenAI API Key not found in .env")
except Exception as e:
    print(f"[ERROR] Error loading .env: {e}")

# Test 3: Check core imports
print("\nChecking core imports...")

try:
    import streamlit
    print("[OK] Streamlit imported successfully")
except ImportError as e:
    print(f"[ERROR] Streamlit import failed: {e}")

try:
    import langchain
    print("[OK] LangChain imported successfully")
except ImportError as e:
    print(f"[ERROR] LangChain import failed: {e}")

try:
    from langchain_openai import ChatOpenAI
    print("[OK] LangChain-OpenAI imported successfully")
except ImportError as e:
    print(f"[ERROR] LangChain-OpenAI import failed: {e}")

try:
    import pandas
    print("[OK] Pandas imported successfully")
except ImportError as e:
    print(f"[ERROR] Pandas import failed: {e}")

try:
    import numpy
    print("[OK] NumPy imported successfully")
except ImportError as e:
    print(f"[ERROR] NumPy import failed: {e}")

# Test 4: Check if source files exist
print("\nChecking source files...")

src_files = [
    "src/agent/core.py",
    "src/agent/tools.py",
    "src/guardrails/compliance.py",
    "src/guardrails/content_filter.py",
    "src/knowledge_base/retriever.py",
    "src/models/schemas.py",
    "src/utils/config.py",
    "src/utils/logger.py",
    "app.py"
]

for file in src_files:
    if Path(file).exists():
        print(f"[OK] {file} exists")
    else:
        print(f"[ERROR] {file} missing")

# Test 5: Simple API test
print("\nTesting OpenAI connection...")
try:
    from langchain_openai import ChatOpenAI
    
    # Initialize with minimal settings
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0,
        max_tokens=50
    )
    
    # Try a simple query
    response = llm.invoke("Say 'Financial Agent Ready' if you can read this")
    print(f"[OK] OpenAI API connection successful")
    print(f"  Response: {response.content[:100]}")
except Exception as e:
    print(f"[ERROR] OpenAI API test failed: {e}")
    print("  This is normal if you haven't set up the API key yet")

print("\n" + "=" * 60)
print("Setup test complete!")
print("\nTo run the main application:")
print("  streamlit run app.py")
print("=" * 60)