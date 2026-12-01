
from pathlib import Path


# AIBS repository root
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Central local storage
VAULT_ROOT = PROJECT_ROOT / "vault"

# Import storage locations
IMPORT_PDF_DIR = VAULT_ROOT / "imports" / "pdfs"
IMPORT_MANIFEST_DIR = VAULT_ROOT / "imports" / "manifests"
