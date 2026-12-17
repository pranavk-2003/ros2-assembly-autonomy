# Recipe-Driven Robotic Assembly

A simulated UR5e picks and places two parts, then approaches their joint. Two JSON recipes
change the workpiece geometry and target poses while the same Python code plans, executes
and verifies each step.

[![UR5e moving a part in Gazebo beside the corresponding RViz planning scene](docs/media/assembly_preview.jpg)](docs/media/assembly_demo.mp4)

**[Watch the 77-second demo](docs/media/assembly_demo.mp4)** · Gazebo on the left, RViz on the right

## Run both recipes without ROS

Use Python 3.10+ from the repository root. The headless runner uses mock planning, execution
and scene adapters. Each recipe should complete 13 steps and write a JSON Lines trace in `logs/`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
python -m assembly_core.cli --recipe recipes/variant_a.json
python -m assembly_core.cli --recipe recipes/variant_b.json
```

## Test a perception failure

Run the same recipe with two observations. The first corrects the pose of `member_B` once
and recomputes the targets. The second falls below the 0.90 confidence threshold and exceeds
the translation and rotation limits. The runner reports `operator_paused` and exits with
code 1 before executing a step.

```bash
python -m assembly_core.cli --recipe recipes/variant_b.json \
  --correction recipes/perception_correction.json
python -m assembly_core.cli --recipe recipes/variant_b.json \
  --correction recipes/failure_injection.json
```

The [recovery tests](tests/test_fsm_behaviour.py) also exercise collision handling, failed
pick verification and controller errors. The [variant tests](tests/test_variant_equivalence.py)
check that changing only the recipe produces different motion targets.

## Run the UR5e in Gazebo

Use a ROS 2 Jazzy shell with Gazebo, MoveIt 2, MoveItPy, ros2_control, the ROS–Gazebo
bridges and the UR and Robotiq packages installed. The launch file loads a UR5e with a
Robotiq 2F-85 gripper. Run it from the repository root with the Python dependencies available.

```bash
source /opt/ros/jazzy/setup.bash
ros2 launch launch/demo_gazebo_ur.launch.py \
  recipe:=recipes/variant_a.json planner:=moveit
```

For GPU planning, set `CUROBO_PYTHON` to the Python executable in your cuRobo environment
with PyYAML installed and use `planner:=curobo`. The [bridge](src/assembly_ros/curobo_bridge.py)
sends JSON requests to a [separate process](scripts/curobo_plan_server.py), keeping the
planner's Python 3.11 environment separate from ROS 2 Jazzy's Python 3.12 environment.

## How the pieces fit together

| Directory | Responsibility |
| --- | --- |
| [recipes/](recipes/) | Part poses, approach vectors, obstacles, constraints and example observations |
| [src/assembly_core/](src/assembly_core/) | Validates recipes, computes waypoints and runs the state machine and recovery policy |
| [src/assembly_ros/](src/assembly_ros/) | Connects the planner, planning scene, gripper and trajectory controllers to ROS 2 |
| [src/assembly_sim/](src/assembly_sim/) | Provides mock adapters and repeatable fault injection |
| [launch/](launch/) and [config/](config/) | Configure the Panda and UR5e simulation stacks |

This project began as a robotics take-home assessment. The [MoveIt 2 integration notes](docs/moveit2_integration_notes.md)
document an earlier simulated pick, a collision during retreat and the resulting recovery sequence.
