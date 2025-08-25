"""
Simple launcher for the Financial Advisory Agent
This handles the Streamlit app launch properly
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    print("=" * 60)
    print("Financial Advisory Agent - Launcher")
    print("=" * 60)
    
    # Check if .env exists
    if not Path(".env").exists():
        print("\n[WARNING] .env file not found!")
        print("The app needs the OpenAI API key to work properly.")
        print("Your .env file has been created with the API key.")
    else:
        print("\n[OK] .env file found")
    
    # Try to import required packages
    try:
        import streamlit
        print("[OK] Streamlit is installed")
    except ImportError:
        print("[ERROR] Streamlit not installed. Installing now...")
        subprocess.run([sys.executable, "-m", "pip", "install", "streamlit"])
    
    try:
        import langchain
        print("[OK] LangChain is installed")
    except ImportError:
        print("[ERROR] LangChain not installed. Installing now...")
        subprocess.run([sys.executable, "-m", "pip", "install", "langchain", "langchain-openai", "langchain-community"])
    
    # Check if app.py exists
    if not Path("app.py").exists():
        print("[ERROR] app.py not found!")
        return
    
    print("\n" + "=" * 60)
    print("Starting Financial Advisory Agent...")
    print("=" * 60)
    print("\nThe app will open in your browser automatically.")
    print("If it doesn't, navigate to: http://localhost:8501")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60 + "\n")
    
    # Run streamlit
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n\nShutting down Financial Advisory Agent...")
        print("Thank you for using the app!")
    except Exception as e:
        print(f"\n[ERROR] Failed to start app: {e}")
        print("\nTry running directly with:")
        print("  streamlit run app.py")

if __name__ == "__main__":
    main()