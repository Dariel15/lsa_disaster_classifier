from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# -------------------------
# Data models
# -------------------------


@dataclass(frozen=True)
class Volunteer:
    name: str
    contact: str
    categories: List[str]


@dataclass(frozen=True)
class Availability:
    status: str  # "available" | "unavailable"
    current_assignment: Optional[str]  # may be "nan" or empty when unassigned


# -------------------------
# CSV loading helpers
# -------------------------


def resolve_data_dir() -> Path:
    script_dir = Path(__file__).resolve().parent
    root_dir = script_dir.parent
    data_dir = root_dir / "data"
    return data_dir


def load_volunteers(volunteers_csv: Path) -> Dict[str, Volunteer]:
    contact_to_volunteer: Dict[str, Volunteer] = {}
    with volunteers_csv.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            categories_raw = row.get("categories", "")
            categories = [c.strip() for c in categories_raw.split(",") if c.strip()]
            volunteer = Volunteer(
                name=row.get("name", "").strip(),
                contact=row.get("contact", "").strip(),
                categories=categories,
            )
            if volunteer.contact:
                contact_to_volunteer[volunteer.contact] = volunteer
    return contact_to_volunteer


def load_availability(availability_csv: Path) -> Dict[str, Availability]:
    contact_to_availability: Dict[str, Availability] = {}
    with availability_csv.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            status = (row.get("status", "").strip() or "available").lower()
            current_assignment = row.get("current_assignment")
            if current_assignment is not None:
                current_assignment = current_assignment.strip()
                if current_assignment.lower() == "nan" or current_assignment == "":
                    current_assignment = None
            availability = Availability(status=status, current_assignment=current_assignment)
            contact = row.get("contact", "").strip()
            if contact:
                contact_to_availability[contact] = availability
    return contact_to_availability


def load_disaster_mapping(mapping_csv: Path) -> Dict[str, List[str]]:
    disaster_to_types: Dict[str, List[str]] = {}
    with mapping_csv.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            category = row.get("disaster_category", "").strip().lower()
            types_raw = row.get("volunteer_types", "")
            types = [t.strip() for t in types_raw.split(",") if t.strip()]
            if category:
                disaster_to_types[category] = types
    return disaster_to_types


def load_or_init_trust(trust_csv: Path, contact_to_volunteer: Dict[str, Volunteer]) -> Dict[str, float]:
    if trust_csv.exists():
        contact_to_trust: Dict[str, float] = {}
        with trust_csv.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                contact = row.get("contact", "").strip()
                try:
                    trust = float(row.get("trust_score", "0.6"))
                except ValueError:
                    trust = 0.6
                if contact:
                    contact_to_trust[contact] = max(0.0, min(1.0, trust))
        # backfill any missing contacts with default 0.6
        for contact in contact_to_volunteer:
            contact_to_trust.setdefault(contact, 0.6)
        return contact_to_trust

    # initialize file with defaults
    trust_csv.parent.mkdir(parents=True, exist_ok=True)
    with trust_csv.open("w", newline="", encoding="utf-8") as f:
        fieldnames = ["name", "contact", "trust_score"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for volunteer in contact_to_volunteer.values():
            writer.writerow({
                "name": volunteer.name,
                "contact": volunteer.contact,
                "trust_score": 0.6,
            })
    return {contact: 0.6 for contact in contact_to_volunteer.keys()}


# -------------------------
# SWAM and EFTT core logic
# -------------------------


def compute_skill_match_score(volunteer_types_required: List[str], volunteer_categories: List[str]) -> float:
    if not volunteer_types_required:
        return 0.0
    required = set([t.lower() for t in volunteer_types_required])
    have = set([c.lower() for c in volunteer_categories])
    overlap = required.intersection(have)
    return len(overlap) / float(len(required))


def compute_willingness_score(availability: Optional[Availability]) -> float:
    if availability is None:
        return 0.5  # unknown, neutral
    status = (availability.status or "").lower()
    # Highest willingness when available and not currently assigned
    if status == "available" and availability.current_assignment is None:
        return 1.0
    # Available but currently assigned to something else
    if status == "available" and availability.current_assignment is not None:
        return 0.6
    # Unavailable but unassigned
    if status == "unavailable" and availability.current_assignment is None:
        return 0.2
    # Unavailable and assigned (likely busy)
    return 0.1


def compute_swam_score(
    volunteer_types_required: List[str],
    volunteer_categories: List[str],
    availability: Optional[Availability],
    weight_skill: float = 0.7,
    weight_willingness: float = 0.3,
) -> float:
    skill_score = compute_skill_match_score(volunteer_types_required, volunteer_categories)
    willingness_score = compute_willingness_score(availability)
    # normalize weights
    w_sum = max(1e-9, weight_skill + weight_willingness)
    weight_skill /= w_sum
    weight_willingness /= w_sum
    return weight_skill * skill_score + weight_willingness * willingness_score


def estimate_earliest_finish_minutes(
    base_duration_minutes: float,
    trust_score: float,
) -> float:
    # Simple model: higher trust implies higher effective speed
    # Effective speed multiplier in [0.5, 1.5] when trust in [0.0, 1.0]
    multiplier = 0.5 + trust_score
    multiplier = max(0.1, min(2.0, multiplier))
    return base_duration_minutes / multiplier


def rank_volunteers(
    incident_category: str,
    base_duration_minutes: float,
    contact_to_volunteer: Dict[str, Volunteer],
    contact_to_availability: Dict[str, Availability],
    disaster_to_types: Dict[str, List[str]],
    contact_to_trust: Dict[str, float],
    weight_skill: float,
    weight_willingness: float,
) -> Tuple[List[Tuple[Volunteer, float]], List[Tuple[Volunteer, float]], List[Tuple[Volunteer, Tuple[float, float]]]]:
    required_types = disaster_to_types.get(incident_category.lower(), [])

    swam_scores: List[Tuple[Volunteer, float]] = []
    eftt_scores: List[Tuple[Volunteer, float]] = []

    for contact, volunteer in contact_to_volunteer.items():
        availability = contact_to_availability.get(contact)
        trust = contact_to_trust.get(contact, 0.6)

        swam = compute_swam_score(
            volunteer_types_required=required_types,
            volunteer_categories=volunteer.categories,
            availability=availability,
            weight_skill=weight_skill,
            weight_willingness=weight_willingness,
        )
        eftt = estimate_earliest_finish_minutes(base_duration_minutes, trust)

        swam_scores.append((volunteer, swam))
        eftt_scores.append((volunteer, eftt))

    # Sorters
    swam_sorted = sorted(swam_scores, key=lambda x: x[1], reverse=True)
    eftt_sorted = sorted(eftt_scores, key=lambda x: x[1])

    # Combined: prioritize SWAM, break ties by EFTT (earlier is better)
    eftt_lookup = {v.contact: eftt for v, eftt in eftt_sorted}
    combined: List[Tuple[Volunteer, Tuple[float, float]]] = [
        (v, (swam, eftt_lookup.get(v.contact, float("inf")))) for v, swam in swam_sorted
    ]
    combined_sorted = sorted(
        combined,
        key=lambda item: (-(item[1][0]), item[1][1]),  # sort by SWAM desc, EFTT asc
    )

    return swam_sorted, eftt_sorted, combined_sorted


def export_rankings(
    out_csv: Path,
    swam_sorted: List[Tuple[Volunteer, float]],
    eftt_sorted: List[Tuple[Volunteer, float]],
    combined_sorted: List[Tuple[Volunteer, Tuple[float, float]]],
    top_n: int,
) -> None:
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "rank",
            "name",
            "contact",
            "categories",
            "swam_score",
            "eftt_minutes",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        eftt_lookup = {v.contact: eftt for v, eftt in eftt_sorted}
        for idx, (volunteer, (swam, _)) in enumerate(combined_sorted[:top_n], start=1):
            writer.writerow({
                "rank": idx,
                "name": volunteer.name,
                "contact": volunteer.contact,
                "categories": ", ".join(volunteer.categories),
                "swam_score": round(swam, 4),
                "eftt_minutes": round(eftt_lookup.get(volunteer.contact, -1.0), 1),
            })


def main() -> None:
    parser = argparse.ArgumentParser(
        description="SWAM (Skill & Willingness) and EFTT (Earliest Finish based on Trust) ranking"
    )
    parser.add_argument("--incident", required=True, help="Incident/disaster category key (e.g., 'stabbing', 'flood')")
    parser.add_argument("--duration", type=float, default=60.0, help="Estimated task duration in minutes")
    parser.add_argument("--top", type=int, default=10, help="How many results to show")
    parser.add_argument("--print", dest="print_mode", choices=["combined", "swam", "eftt"], default="combined",
                        help="Which ranking to print to console")
    parser.add_argument("--export", type=str, default="", help="Optional path to export a CSV of the combined ranking")
    parser.add_argument("--w_skill", type=float, default=0.7, help="SWAM weight for skill match (default 0.7)")
    parser.add_argument("--w_will", type=float, default=0.3, help="SWAM weight for willingness (default 0.3)")

    args = parser.parse_args()

    data_dir = resolve_data_dir()
    volunteers_csv = data_dir / "volunteers.csv"
    availability_csv = data_dir / "volunteer_availability.csv"
    mapping_csv = data_dir / "disaster_volunteer_mapping.csv"
    trust_csv = data_dir / "volunteer_trust.csv"

    contact_to_volunteer = load_volunteers(volunteers_csv)
    contact_to_availability = load_availability(availability_csv)
    disaster_to_types = load_disaster_mapping(mapping_csv)
    contact_to_trust = load_or_init_trust(trust_csv, contact_to_volunteer)

    swam_sorted, eftt_sorted, combined_sorted = rank_volunteers(
        incident_category=args.incident,
        base_duration_minutes=args.duration,
        contact_to_volunteer=contact_to_volunteer,
        contact_to_availability=contact_to_availability,
        disaster_to_types=disaster_to_types,
        contact_to_trust=contact_to_trust,
        weight_skill=args.w_skill,
        weight_willingness=args.w_will,
    )

    # If --top <= 0, include all volunteers
    top_n = len(combined_sorted) if args.top <= 0 else max(1, args.top)

    def print_swam():
        print("SWAM ranking (top {}):".format(top_n))
        for idx, (v, score) in enumerate(swam_sorted[:top_n], start=1):
            print(f"{idx:>2}. {v.name} <{v.contact}> | SWAM={score:.4f} | cats={', '.join(v.categories)}")

    def print_eftt():
        print("EFTT ranking (earliest finish first, top {}):".format(top_n))
        for idx, (v, minutes) in enumerate(eftt_sorted[:top_n], start=1):
            print(f"{idx:>2}. {v.name} <{v.contact}> | EFTT={minutes:.1f} min | cats={', '.join(v.categories)}")

    def print_combined():
        eftt_lookup = {v.contact: eftt for v, eftt in eftt_sorted}
        print("Combined ranking (SWAM desc, EFTT asc) top {}:".format(top_n))
        for idx, (v, (swam, _)) in enumerate(combined_sorted[:top_n], start=1):
            print(
                f"{idx:>2}. {v.name} <{v.contact}> | SWAM={swam:.4f} | EFTT={eftt_lookup.get(v.contact, -1):.1f} min | cats={', '.join(v.categories)}"
            )

    if args.print_mode == "swam":
        print_swam()
    elif args.print_mode == "eftt":
        print_eftt()
    else:
        print_combined()

    # Determine export target: default to general filenames if not specified
    default_name = "rankings_full.csv" if args.top <= 0 else "ranking.csv"
    export_path: Path
    if args.export:
        candidate = Path(args.export)
        export_path = candidate / default_name if candidate.is_dir() else candidate
    else:
        export_path = data_dir / default_name

    export_rankings(export_path, swam_sorted, eftt_sorted, combined_sorted, top_n)
    print(f"Exported combined ranking to {export_path}")


if __name__ == "__main__":
    main()


