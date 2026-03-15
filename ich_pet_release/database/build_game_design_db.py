from pathlib import Path
import shutil


BASE_DIR = Path(__file__).resolve().parent
SOURCE_DB = Path("/Users/yunyun/Desktop/项目/小挑2/ich_pet/database/game_design_db.sqlite")
TARGET_DB = BASE_DIR / "game_design_db.sqlite"


if __name__ == "__main__":
    if not SOURCE_DB.exists():
        raise FileNotFoundError(f"Source database not found: {SOURCE_DB}")
    shutil.copy2(SOURCE_DB, TARGET_DB)
    print(f"Copied database to {TARGET_DB}")
