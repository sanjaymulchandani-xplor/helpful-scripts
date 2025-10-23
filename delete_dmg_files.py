import os
import glob
from pathlib import Path


def get_downloads_folder():
    home = Path.home()
    downloads_folder = home / "Downloads"
    return downloads_folder


def find_dmg_files(downloads_folder):
    dmg_pattern = os.path.join(downloads_folder, "*.dmg")
    dmg_files = glob.glob(dmg_pattern)
    return dmg_files


def display_files(dmg_files):
    if not dmg_files:
        print("No .dmg files found in the Downloads folder.")
        return False

    print(f"Found {len(dmg_files)} .dmg file(s) in Downloads folder:")
    print("-" * 50)
    for i, file_path in enumerate(dmg_files, 1):
        file_name = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
        file_size_mb = file_size / (1024 * 1024)  # Convert to MB
        print(f"{i}. {file_name} ({file_size_mb:.2f} MB)")
    print("-" * 50)
    return True


def get_user_confirmation():
    while True:
        response = input("Do you want to delete these files? (y/n): ").lower().strip()
        if response in ["y", "yes"]:
            return True
        elif response in ["n", "no"]:
            return False
        else:
            print("Please enter 'y' or 'n'")


def delete_files(dmg_files):
    deleted_count = 0
    failed_count = 0

    for file_path in dmg_files:
        try:
            os.remove(file_path)
            print(f"✓ Deleted: {os.path.basename(file_path)}")
            deleted_count += 1
        except OSError as e:
            print(f"✗ Failed to delete {os.path.basename(file_path)}: {e}")
            failed_count += 1

    print("\nSummary:")
    print(f"Successfully deleted: {deleted_count} file(s)")
    if failed_count > 0:
        print(f"Failed to delete: {failed_count} file(s)")


def main():
    print("DMG File Cleaner for Downloads Folder")
    print("=" * 40)

    downloads_folder = get_downloads_folder()

    if not downloads_folder.exists():
        print(f"Error: Downloads folder not found at {downloads_folder}")
        return

    print(f"Scanning Downloads folder: {downloads_folder}")

    dmg_files = find_dmg_files(str(downloads_folder))

    if not display_files(dmg_files):
        return

    if not get_user_confirmation():
        print("Operation cancelled.")
        return

    print("\nDeleting files...")
    delete_files(dmg_files)
    print("\nOperation completed!")


if __name__ == "__main__":
    main()
