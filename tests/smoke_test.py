# tests/smoke_test.py
from src.multi_incident_handler import MultiIncidentHandler

def format_incident(result: dict) -> str:
    return (
        f"ID={result['incident_id']}, "
        f"category={result['category']}, "
        f"confidence={result['confidence']:.2%}, "
        f"volunteers={len(result['assigned_volunteers'])}"
    )

def run_case(label: str, text: str, counter: int = 1):
    handler = MultiIncidentHandler()
    results, new_counter, error_message = handler.process_multiple_incidents(text, counter)
    if results is None:
        print(f"[{label}] ERR: {error_message}")
        return new_counter
    if len(results) == 1:
        print(f"[{label}] OK (single): {format_incident(results[0])}")
    else:
        cats = ", ".join(r['category'] for r in results)
        print(f"[{label}] OK (multi {len(results)}): {cats}")
        for i, r in enumerate(results, 1):
            print(f"  - {i}: {format_incident(r)}")
    return new_counter

def main():
    counter = 1
    # Single-incident: Filipino
    counter = run_case("single_filipino", "may sunog sa bahay", counter)
    # Single-incident: English
    counter = run_case("single_english", "there is a fire in the building", counter)
    # Multi-incident: Filipino
    counter = run_case("multi_filipino", "may sunog sa building at may baha sa kabilang street", counter)
    # Multi-incident: English
    counter = run_case("multi_english", "fire in building and stabbing in street", counter)
    # Non-disaster inputs
    counter = run_case("nondis_casual1", "ang cute ko", counter)
    counter = run_case("nondis_casual2", "weehh", counter)
    # Edge: short / greeting
    counter = run_case("edge_short", "hi", counter)

if __name__ == "__main__":
    main()
