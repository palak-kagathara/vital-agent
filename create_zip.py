import os
import zipfile

source_dir = r"d:\palak-project\agent-health"
zip_output = r"d:\palak-project\VitalAgent_Project.zip"

# Exclusions
EXCLUDE_DIRS = {'__pycache__', 'node_modules', '.git', '.vscode', 'presentation_assets'}
EXCLUDE_FILES = {
    'VitalAgent_AI_Project_Presentation.pptx',
    'presentation.html',
    'generate_visuals.py',
    'generate_extra_visuals.py',
    'build_presentation.py',
    '.DS_Store'
}
EXCLUDE_EXTS = {'.pyc', '.pyo', '.log'}

print(f"Creating ZIP archive at: {zip_output}")

with zipfile.ZipFile(zip_output, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(source_dir):
        # Exclude directories in-place
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        
        for file in files:
            if file in EXCLUDE_FILES:
                continue
            if any(file.endswith(ext) for ext in EXCLUDE_EXTS):
                continue
            if file.endswith('.zip'):
                continue
                
            abs_path = os.path.join(root, file)
            rel_path = os.path.relpath(abs_path, source_dir)
            # Add into a root folder inside the zip: VitalAgent_Project/
            archive_path = os.path.join("VitalAgent_Project", rel_path)
            zipf.write(abs_path, archive_path)
            print(f"Added: {archive_path}")

print("\nZIP creation complete!")
print("File size:", os.path.getsize(zip_output), "bytes")
