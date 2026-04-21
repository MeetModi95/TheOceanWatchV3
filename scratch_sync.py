import filecmp
import os
import shutil

ignore = ['venv', '__pycache__', '.git', '.vscode', 'node_modules', '.idea']

def sync_dirs(src, dst):
    dc = filecmp.dircmp(src, dst, ignore=ignore)
    
    # 1. Copy files unique to src (left_only)
    for f in dc.left_only:
        src_file = os.path.join(src, f)
        dst_file = os.path.join(dst, f)
        if os.path.isfile(src_file):
            print(f"Copying missing file: {src_file} -> {dst_file}")
            shutil.copy2(src_file, dst_file)
        elif os.path.isdir(src_file):
            print(f"Copying missing directory: {src_file} -> {dst_file}")
            shutil.copytree(src_file, dst_file)
            
    # 2. Overwrite files that differ (diff_files)
    for f in dc.diff_files:
        src_file = os.path.join(src, f)
        dst_file = os.path.join(dst, f)
        print(f"Overwriting differing file: {src_file} -> {dst_file}")
        shutil.copy2(src_file, dst_file)
        
    # 3. Recurse into common directories
    for sd in dc.common_dirs:
        if sd in ignore:
            continue
        sync_dirs(os.path.join(src, sd), os.path.join(dst, sd))

if __name__ == '__main__':
    src = r'C:\Users\Meet Modi\Downloads\Meet Dashboard 2_BACKUP\Meet Dashboard 2 backup'
    dst = r'C:\Users\Meet Modi\Downloads\Meet Dashboard 2'
    print(f"Syncing from:\n{src}\nTo:\n{dst}\n")
    sync_dirs(src, dst)
    print("\nSync completed. Files differing in content, and files unique to the backup have been copied.")
