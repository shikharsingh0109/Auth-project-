import os
import subprocess
import sys


def main() -> None:
    if os.environ.get("VERCEL_ENV") != "production":
        print("Skipping production database migrations for this deployment.")
        return

    subprocess.run(
        [sys.executable, "manage.py", "migrate", "--noinput"],
        check=True,
    )


if __name__ == "__main__":
    main()
