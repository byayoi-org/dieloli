import os
import csv
from itertools import islice
from pathlib import Path
import cache_control

premise_path = os.path.join("..","premise.csv")
state_machine_path = os.path.join("..","state_machine.csv")
needs_hierarchy_path = os.path.join("..", "NeedsHierarchy.csv")


def load_config():
    """载入配置文件"""
    with open(premise_path, encoding="utf-8") as now_file:
        now_read = csv.DictReader(now_file)
        for i in now_read:
            cache_control.premise_data[i["cid"]] = i["premise"]
            cache_control.premise_type_data.setdefault(i["premise_type"], set())
            cache_control.premise_type_data[i["premise_type"]].add(i["cid"])
    species_path = Path(__file__).resolve().parents[2] / "data" / "csv" / "Species.csv"
    with species_path.open(encoding="utf-8") as now_file:
        species_names = {row["cid"]: row["name"] for row in islice(csv.DictReader(now_file), 4, None)}
    with open(state_machine_path, encoding="utf-8") as now_file:
        now_read = csv.DictReader(now_file)
        for i in now_read:
            species = i.get("species", "human")
            cache_control.state_machine_species[i["cid"]] = species
            cache_control.state_machine_data[i["cid"]] = i["state_machine"]
            key = (species_names.get(species, species), i["state_machine_type"])
            cache_control.state_machine_type_data.setdefault(key, set()).add(i["cid"])
    with open(needs_hierarchy_path, encoding="utf-8") as now_file:
        now_read = csv.DictReader(now_file)
        for i in now_read:
            cache_control.needs_hierarchy_data[int(i["cid"])] = i["name"]
