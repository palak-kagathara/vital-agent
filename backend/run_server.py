import uvicorn
import os
import sys
import mimetypes

# Fix Windows registry MIME type mapping
mimetypes.init()
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("=" * 60)
    print("  VitalAgent — Agentic Health & Lifestyle Intelligence")
    print("  100% Free / Open-Source Architecture ($0 / Month)")
    print("=" * 60)
    print("  • Web Application: http://localhost:8000")
    print("  • API Documentation: http://localhost:8000/docs")
    print("=" * 60)
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
