from __future__ import annotations

import argparse
from typing import NoReturn

from agent_social.core.simulation import SimulationResult, build_default_simulation


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a simple multi-agent social network simulation.",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=5,
        help="Number of simulation steps to execute.",
    )
    parser.add_argument(
        "--agents",
        type=int,
        default=5,
        help="Number of autonomous agents in the simulation.",
    )
    return parser.parse_args()


def run() -> SimulationResult:
    args = parse_args()
    simulation = build_default_simulation(agent_count=args.agents)
    result = simulation.run(steps=args.steps)

    print(f"Simulation finished after {result.steps} steps.")
    print(f"Total messages created: {result.total_messages}")
    for agent_id, count in sorted(result.messages_per_agent.items()):
        print(f"- {agent_id}: {count} messages")

    return result


def main() -> NoReturn:
    run()


if __name__ == "__main__":
    main()

