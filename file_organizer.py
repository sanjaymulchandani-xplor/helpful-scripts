import os
import shutil
from pathlib import Path
from collections import defaultdict


FILE_CATEGORIES = {
    "Images": [
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".bmp",
        ".tiff",
        ".svg",
        ".webp",
        ".ico",
        ".heic",
    ],
    "Documents": [
        ".pdf",
        ".doc",
        ".docx",
        ".txt",
        ".rtf",
        ".odt",
        ".pages",
        ".md",
        ".tex",
    ],
    "Spreadsheets": [".xls", ".xlsx", ".csv", ".ods", ".numbers"],
    "Presentations": [".ppt", ".pptx", ".odp", ".key"],
    "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v", ".3gp"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a", ".opus"],
    "Archives": [
        ".zip",
        ".rar",
        ".7z",
        ".tar",
        ".gz",
        ".bz2",
        ".xz",
        ".dmg",
        ".pkg",
        ".deb",
        ".rpm",
    ],
    "Code": [
        ".py",
        ".js",
        ".html",
        ".css",
        ".java",
        ".cpp",
        ".c",
        ".h",
        ".php",
        ".rb",
        ".go",
        ".rs",
        ".swift",
    ],
    "Executables": [".exe", ".msi", ".app", ".deb", ".rpm", ".run", ".bin"],
    "Fonts": [".ttf", ".otf", ".woff", ".woff2", ".eot"],
    "Data": [".json", ".xml", ".yaml", ".yml", ".sql", ".db", ".sqlite"],
    "Design": [".psd", ".ai", ".sketch", ".fig", ".xd", ".indd"],
}


def get_file_category(file_extension):
    file_extension = file_extension.lower()
    for category, extensions in FILE_CATEGORIES.items():
        if file_extension in extensions:
            return category
    return "Others"


def scan_directory(directory_path):
    file_info = defaultdict(list)

    try:
        for item in os.listdir(directory_path):
            item_path = os.path.join(directory_path, item)

            if os.path.isdir(item_path) or item.startswith("."):
                continue

            _, extension = os.path.splitext(item)
            if not extension:
                category = "Others"
            else:
                category = get_file_category(extension)

            file_info[category].append(
                {
                    "name": item,
                    "path": item_path,
                    "extension": extension,
                    "size": os.path.getsize(item_path),
                }
            )

    except PermissionError:
        print(f"Permission denied: Cannot access {directory_path}")
        return None
    except FileNotFoundError:
        print(f"Directory not found: {directory_path}")
        return None

    return file_info


def display_file_summary(file_info):
    if not file_info:
        print("No files found to organize.")
        return False

    total_files = sum(len(files) for files in file_info.values())
    print(f"\nFound {total_files} file(s) to organize:")
    print("=" * 60)

    for category, files in sorted(file_info.items()):
        if files:
            total_size = sum(file["size"] for file in files)
            total_size_mb = total_size / (1024 * 1024)
            print(f"\n{category} ({len(files)} files, {total_size_mb:.2f} MB):")
            print("-" * 40)

            for file in files[:5]:
                size_mb = file["size"] / (1024 * 1024)
                print(f"  • {file['name']} ({size_mb:.2f} MB)")

            if len(files) > 5:
                print(f"  ... and {len(files) - 5} more files")

    print("=" * 60)
    return True


def create_category_folders(base_path, categories):
    created_folders = []

    for category in categories:
        folder_path = os.path.join(base_path, category)
        try:
            os.makedirs(folder_path, exist_ok=True)
            created_folders.append(folder_path)
        except OSError as e:
            print(f"Error creating folder {folder_path}: {e}")

    return created_folders


def move_files(file_info, base_path, dry_run=False):
    moved_count = 0
    failed_count = 0

    for category, files in file_info.items():
        if not files:
            continue

        category_folder = os.path.join(base_path, category)

        print(f"\nProcessing {category}...")

        for file in files:
            source_path = file["path"]
            destination_path = os.path.join(category_folder, file["name"])

            try:
                if dry_run:
                    print(f"  [DRY RUN] Would move: {file['name']} -> {category}/")
                else:
                    if os.path.exists(destination_path):
                        base_name, extension = os.path.splitext(file["name"])
                        counter = 1
                        while os.path.exists(destination_path):
                            new_name = f"{base_name}_{counter}{extension}"
                            destination_path = os.path.join(category_folder, new_name)
                            counter += 1

                    shutil.move(source_path, destination_path)
                    print(f"  ✓ Moved: {file['name']} -> {category}/")

                moved_count += 1

            except (OSError, shutil.Error) as e:
                print(f"  ✗ Failed to move {file['name']}: {e}")
                failed_count += 1

    return moved_count, failed_count


def get_target_directory():
    while True:
        directory = input(
            "\nEnter the directory path to organize (or press Enter for current directory): "
        ).strip()

        if not directory:
            directory = os.getcwd()

        directory = os.path.expanduser(directory)

        if os.path.isdir(directory):
            return directory
        else:
            print(f"Invalid directory: {directory}")
            print("Please enter a valid directory path.")


def get_user_confirmation(file_info):
    print("\nOptions:")
    print("1. Organize files (move to folders)")
    print("2. Dry run (preview what would happen)")
    print("3. Cancel")

    while True:
        choice = input("\nEnter your choice (1/2/3): ").strip()
        if choice == "1":
            return "organize"
        elif choice == "2":
            return "dry_run"
        elif choice == "3":
            return "cancel"
        else:
            print("Please enter 1, 2, or 3")


def main():
    print("File Organizer - Sort files by format")
    print("=" * 40)

    target_directory = get_target_directory()
    print(f"\nTarget directory: {target_directory}")

    print("\nScanning directory...")
    file_info = scan_directory(target_directory)

    if file_info is None:
        return

    if not display_file_summary(file_info):
        return

    action = get_user_confirmation(file_info)

    if action == "cancel":
        print("Operation cancelled.")
        return

    categories = [category for category in file_info.keys() if file_info[category]]
    print(f"\nCreating folders for: {', '.join(categories)}")
    create_category_folders(target_directory, categories)

    dry_run = action == "dry_run"
    if dry_run:
        print("\n=== DRY RUN MODE ===")
    else:
        print("\nOrganizing files...")

    moved_count, failed_count = move_files(file_info, target_directory, dry_run)

    print("\n" + "=" * 50)
    print("SUMMARY:")
    if dry_run:
        print(f"Files that would be moved: {moved_count}")
        print(f"Files that would fail: {failed_count}")
        print("\nRun again without dry run to actually organize files.")
    else:
        print(f"Successfully organized: {moved_count} file(s)")
        if failed_count > 0:
            print(f"Failed to organize: {failed_count} file(s)")
        print(f"\nFiles have been organized in: {target_directory}")


if __name__ == "__main__":
    main()
