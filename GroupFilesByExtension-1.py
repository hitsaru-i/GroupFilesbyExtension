import os
import shutil
import platform
import subprocess
from pathlib import Path

# ==========================================================
# CONFIGURATION (edit these paths and credentials)
# ==========================================================

# Input network share (where the incoming files live)
INPUT_SHARE_WIN = r"\\SERVER\InputShare"
INPUT_MOUNT_WIN = "X:"                     # Windows drive

INPUT_SHARE_MAC = "//SERVER/InputShare"
INPUT_MOUNT_MAC = "/Volumes/FilesInput"

INPUT_SHARE_LINUX = "//SERVER/InputShare"
INPUT_MOUNT_LINUX = "/mnt/FilesInput"


# Output network share (destination for sorted files)
OUTPUT_SHARE_WIN = r"\\SERVER\OutputShare"
OUTPUT_MOUNT_WIN = "Y:"

OUTPUT_SHARE_MAC = "//SERVER/OutputShare"
OUTPUT_MOUNT_MAC = "/Volumes/FilesOutput"

OUTPUT_SHARE_LINUX = "//SERVER/OutputShare"
OUTPUT_MOUNT_LINUX = "/mnt/FilesOutput"

# Linux credentials (Windows may use logged-in user)
LINUX_USERNAME = "user"
LINUX_PASSWORD = "password"

# MacOS credentials (if needed)
USER_MAC = "user"
PASS_MAC = "password"
# ==========================================================


# -----------------------------
# MOUNT FUNCTIONS
# -----------------------------
def mount_windows(share, drive_letter):
    """Mount a UNC share to a Windows drive letter."""
    print(f"Mounting Windows share {share} → {drive_letter}")

    # Unmount in case it's already mapped
    subprocess.run(["net", "use", drive_letter, "/delete", "/yes"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    result = subprocess.run(
        ["net", "use", drive_letter, share],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        print("Windows mount FAILED:")
        print(result.stderr)
    else:
        print(f"Mounted successfully: {drive_letter}")


def mount_linux(share, mount_dir):
    """Mount a CIFS share on Linux."""
    print(f"Mounting Linux share {share} → {mount_dir}")

    # Ensure mount directory exists
    os.makedirs(mount_dir, exist_ok=True)

    cmd = [
        "sudo", "mount", "-t", "cifs",
        share,
        mount_dir,
        "-o",
        f"username={LINUX_USERNAME},password={LINUX_PASSWORD}"
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("Linux mount FAILED:")
        print(result.stderr)
    else:
        print(f"Mounted successfully: {mount_dir}")

def mount_macos(share, mount_dir, username, password):
    """Mount an SMB share on macOS."""
    print(f"Mounting macOS share {share} → {mount_dir}")

    os.makedirs(mount_dir, exist_ok=True)

    smb_path = f"//{username}:{password}@{share.lstrip('//')}"

    cmd = ["mount_smbfs", smb_path, mount_dir]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("macOS mount FAILED:")
        print(result.stderr)
    else:
        print(f"Mounted successfully: {mount_dir}")


# -----------------------------
# PLATFORM HANDLING
# -----------------------------
def mount_input():
    if platform.system() == "Windows":
        mount_windows(INPUT_SHARE_WIN, INPUT_MOUNT_WIN)
        return INPUT_MOUNT_WIN
    if platform.system() == "Darwin":
        mount_macos(INPUT_SHARE_MAC, INPUT_MOUNT_MAC, USER_MAC, PASS_MAC)
        return INPUT_MOUNT_MAC
    else:
        mount_linux(INPUT_SHARE_LINUX, INPUT_MOUNT_LINUX)
        return INPUT_MOUNT_LINUX


def mount_output():
    if platform.system() == "Windows":
        mount_windows(OUTPUT_SHARE_WIN, OUTPUT_MOUNT_WIN)
        return OUTPUT_MOUNT_WIN
    if platform.system() == "Darwin":
        mount_macos(OUTPUT_SHARE_MAC, OUTPUT_MOUNT_MAC, USER_MAC, PASS_MAC)
        return OUTPUT_MOUNT_MAC
    else:
        mount_linux(OUTPUT_SHARE_LINUX, OUTPUT_MOUNT_LINUX)
        return OUTPUT_MOUNT_LINUX


# -----------------------------
# FILE PROCESSING
# -----------------------------
def list_all_files(root_path):
    """Return a list of all files under root_path (recursive)."""
    files = []
    for dirpath, dirs, filenames in os.walk(root_path):
        for f in filenames:
            files.append(os.path.join(dirpath, f))
    return files


def get_extension(path):
    """Return extension without dot, OR 'OTHER' if none."""
    ext = Path(path).suffix.lower().replace(".", "dot ")
    return ext if ext else "Miscellaneous"


def get_unique_destination_path(dest_folder, filename):
    """
    Returns a unique file path in dest_folder by appending (1), (2), etc.
    if a file already exists.
    """
    base = Path(filename).stem      # filename without extension
    ext = Path(filename).suffix     # extension including dot
    candidate = os.path.join(dest_folder, filename)

    counter = 1
    while os.path.exists(candidate):
        new_name = f"{base}({counter}){ext}"
        candidate = os.path.join(dest_folder, new_name)
        counter += 1

    return candidate

def sort_file(src_path, output_base):
    """Copy a file into its extension folder, avoiding overwrites."""
    ext = get_extension(src_path)
    dest_folder = os.path.join(output_base, ext)

    # Create destination directory if missing
    os.makedirs(dest_folder, exist_ok=True)

    filename = os.path.basename(src_path)

    # Ask for a unique name (prevents overwriting)
    dest_path = get_unique_destination_path(dest_folder, filename)

    print(f"Copying:  {src_path}")
    print(f"   →      {dest_path}")

    try:
        shutil.copy2(src_path, dest_path)
    except Exception as e:
        print(f"ERROR copying {src_path}: {e}")

def sort_all_files(input_root, output_root):
    """Scan input folder, then move each file to sorted location."""
    file_list = list_all_files(input_root)
    print(f"Found {len(file_list)} files to sort.")

    for f in file_list:
        sort_file(f, output_root)


# -----------------------------
# MAIN SCRIPT
# -----------------------------
def main():
    print("\n=== Mounting input share ===")
    input_path = mount_input()

    print("\n=== Mounting output share ===")
    output_path = mount_output()

    # Confirm paths exist
    if not os.path.isdir(input_path):
        print(f"ERROR: Input path {input_path} does not exist.")
        return

    if not os.path.isdir(output_path):
        print(f"ERROR: Output path {output_path} does not exist.")
        return

    print("\n=== Sorting files ===")
    sort_all_files(input_path, output_path)

    print("\nComplete.\n")


if __name__ == "__main__":
    main()
