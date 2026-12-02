"""MobiHet in this repo is the official MobiHet of ../experiment (owner 28/11/2026): L4 without logit adjustment.

The MobiHet method files are byte-identical to ../experiment (methods/mobihet_l4_base.py here is methods/mobihet.py there),
and scripts/run_mixed_fl.py's MOBIHET_HP equals ../experiment scripts/build_l4_fl.py MOBIHET_HP (L4 hp + la_mode=off).
../experiment tests/test_mobihet_ablation.py test_mobihet_is_l4_without_la proves la_mode=off == L4 with la_shift zeroed.
"""
import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIVE_K = ROOT.parent / "experiment"
SAME = {"methods/mobihet_budget.py": "methods/mobihet_budget.py", "methods/mobihet_l4_base.py": "methods/mobihet.py",
        "methods/mobihet_l4.py": "methods/mobihet_l4.py", "methods/mobihet_next.py": None,
        "methods/mobihet_mixed_l4.py": "methods/mobihet_mixed_l4.py", "methods/mobihet_compute.py": "methods/mobihet_compute.py"}


def hp_list(path, name):
    tree = ast.parse(path.read_text())
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            values[node.targets[0].id] = node.value
    value = values[name]
    items = []
    for element in value.elts:
        if isinstance(element, ast.Starred):
            items += hp_list(path, element.value.id)
        else:
            items.append(ast.literal_eval(element))
    return items


@pytest.mark.skipif(not FIVE_K.is_dir(), reason="../experiment not checked out")
def test_method_files_match_experiment():
    for here, there in SAME.items():
        if there is None:                                   # only the base-class import path differs
            a, b = (ROOT / here).read_text(), (FIVE_K / here).read_text()
            assert a.replace("methods.mobihet_l4_base", "methods.mobihet") == b, here
        else:
            assert (ROOT / here).read_bytes() == (FIVE_K / there).read_bytes(), here


@pytest.mark.skipif(not FIVE_K.is_dir(), reason="../experiment not checked out")
def test_hp_matches_experiment():
    ours = hp_list(ROOT / "scripts/run_mixed_fl.py", "MOBIHET_HP")
    assert ours == hp_list(FIVE_K / "scripts/build_l4_fl.py", "MOBIHET_HP")
    assert ours[-1] == "la_mode=off"


def test_method_name():
    from scripts.build_10k_plan import MIXED_METHODS
    assert "mobihet" in MIXED_METHODS and "mobihet_l4" not in MIXED_METHODS
