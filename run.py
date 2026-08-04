"""PyInstaller entry point. Kept at repo root so the bundled exe's default
name matches the CLI (research-assistant.exe) regardless of package layout.
"""
from research_assistant.cli import main

if __name__ == "__main__":
    main()
