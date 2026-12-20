from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Data directories
DATA_DIR = PROJECT_ROOT / "datasets"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Input files
DISPUTES_FILE = RAW_DATA_DIR / "disputes.json"
TRANSACTIONS_FILE = RAW_DATA_DIR / "transactions.json"
POLICY_FILE = RAW_DATA_DIR / "dispute_policy.md"

# Processed policy
POLICY_SUBCLAUSES_FILE = PROCESSED_DATA_DIR / "policy_subclauses.json"

# Output directory
RESULTS_DIR = PROJECT_ROOT / "results"

# LLM configuration
OLLAMA_BASE_URL = "http://localhost:11434"
MODEL_NAME = "gpt-oss:20b"
TEMPERATURE = 0.0
