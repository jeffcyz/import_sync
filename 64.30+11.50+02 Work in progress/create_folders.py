"""Recreate the SEC EDGAR directory tree in the current working directory."""
import os
from pathlib import Path

SOURCE = Path(r"D:\60-69 Work + Career\64 Employers\64.30 Citibank\64.30+30-39 Projects\64.30+32 IC\64.30+32.14 sec_edgar")


def fail(error):
    raise error


def create_folders(source):
    source = source.resolve(strict=True)
    destination = Path.cwd().resolve()
    if source == destination:
        return 0

    count = 0
    for root, dirs, _ in os.walk(source, onerror=fail):
        parent = Path(root)
        for name in dirs.copy():
            folder = parent / name
            if folder == destination:
                dirs.remove(name)
                continue
            # Recreate linked folders as empty directories to avoid cycles.
            if folder.is_symlink() or os.path.isjunction(folder):
                dirs.remove(name)
            target = destination / folder.relative_to(source)
            if target.is_symlink() or os.path.isjunction(target):
                raise OSError(f"Destination contains a directory link: {target}")
            try:
                target.mkdir()
            except FileExistsError:
                if not target.is_dir():
                    raise
            else:
                count += 1
    return count


if __name__ == "__main__":
    print(f"Created {create_folders(SOURCE)} folders in {Path.cwd()}")
