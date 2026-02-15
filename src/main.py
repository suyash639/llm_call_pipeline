import json
from pathlib import Path
from loguru import logger
from pydantic import ValidationError
from src.schema import CallAudit
from src.llm_client import LLMClient


DATA_DIR = Path("data")
OUTPUT_DIR = Path("outputs")
LOG_DIR = Path("logs")

OUTPUT_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


logger.add(LOG_DIR / "pipeline.log", rotation="1 MB")


llm_client = LLMClient()

def load_data():
    data_path = DATA_DIR / "sample_calls.json"
    if not data_path.exists():
        logger.error(f"Data file not found at {data_path}")
        return []
    with open(data_path, "r") as f:
        return json.load(f)

def save_output(audit: CallAudit, path: Path):
    with open(path, "w") as f:
        f.write(audit.model_dump_json(indent=2))
    logger.info(f"Saved output for {audit.call_id}")

def process_call(call: dict):
    call_id = call.get('call_id')


    if not call_id:
        logger.error("Skipping a record because 'call_id' is missing.")
        return

    output_path = OUTPUT_DIR / f"{call_id}.json"


    if output_path.exists():
        logger.info(f"Skipping {call_id} (already exists)")
        return

    logger.info(f"Processing {call_id}...")

    retries = 0
    max_retries = 3

    while retries < max_retries:
        try:

            response_str = llm_client.generate_audit(call['transcript'], call_id_context=call_id)


            data = json.loads(response_str)


            if data.get("call_id") != call_id:
                logger.warning(f"AI returned wrong ID ({data.get('call_id')}). Auto-correcting to {call_id}.")
                data["call_id"] = call_id
            # ------------------------------------------------


            audit = CallAudit(**data)


            save_output(audit, output_path)
            return

        except json.JSONDecodeError:
            logger.warning(f"Attempt {retries + 1}: Invalid JSON received.")
        except ValidationError as e:
            logger.warning(f"Attempt {retries + 1}: Schema validation failed: {e}")
        except Exception as e:
            logger.warning(f"Attempt {retries + 1}: Unexpected error: {e}")

        retries += 1

    logger.error(f"Failed to process {call_id} after {max_retries} attempts.")

def main():
    calls = load_data()
    logger.info(f"Loaded {len(calls)} calls to process.")

    for call in calls:

        process_call(call)

if __name__ == "__main__":
    main()