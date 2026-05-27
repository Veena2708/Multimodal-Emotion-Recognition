import zipfile, os
root = r'C:\Users\gveen\OneDrive\Pictures\Desktop\project'
zip_path = r'C:\Users\gveen\OneDrive\Pictures\Desktop\Multimodal-Emotion-Recognition_submission.zip'
excludes = ['.git', 'node_modules', '__pycache__', '.DS_Store', os.path.join('frontend','node_modules'), os.path.join('frontend','dist')]
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
    for dirpath, dirnames, filenames in os.walk(root):
        # skip excluded dirs
        rel_dir = os.path.relpath(dirpath, root)
        if rel_dir == '.':
            rel_dir = ''
        skip = False
        for ex in excludes:
            if ex in dirpath or rel_dir.startswith(ex):
                skip = True
                break
        if skip:
            continue
        for fname in filenames:
            if fname.endswith('.pyc'):
                continue
            fullpath = os.path.join(dirpath, fname)
            rel = os.path.relpath(fullpath, root)
            z.write(fullpath, rel)
print('Created:', zip_path)
