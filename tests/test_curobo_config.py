"""Exercise the UR5e path resolution without a GPU or a ROS installation."""
from pathlib import Path

import yaml

from assembly_ros.robot_profile import UR
from scripts.curobo_plan_server import robot_config


def test_ur5e_assets_resolve_outside_the_repo(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    original = Path(UR.curobo_robot_yml)
    with robot_config(str(original)) as resolved:
        assets = yaml.safe_load(Path(resolved).read_text(encoding="utf-8"))["kinematics"]
        assert Path(assets["asset_root_path"]) == original.parent
        urdf = Path(assets["urdf_path"])
        assert urdf == original.with_suffix(".urdf")
        assert urdf.is_file()
    assert not Path(resolved).exists()


def test_builtin_robot_name_passes_through():
    with robot_config("ur10e.yml") as resolved:
        assert resolved == "ur10e.yml"
