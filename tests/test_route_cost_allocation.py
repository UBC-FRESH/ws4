"""Tests for route-cost allocation accounts."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from ws4.roads.accounts import (
    RouteAccount,
    RouteCostLedger,
    load_route_config,
    load_route_cost_allocation,
)
from ws4.roads.network import RouteNetwork


def _network() -> RouteNetwork:
    """Build a network with two blocks linked to one destination."""
    segments = pd.DataFrame(
        {
            "from_vertex": [1],
            "to_vertex": [2],
            "length_m": [1000.0],
            "haul_cost": [0.1],
            "build_cost": [5000.0],
            "maintain_cost": [2000.0],
        }
    )
    destinations = pd.DataFrame(
        {"dest_id": ["destination.mill_A"], "vertex_id": [2]}
    )
    linkages = pd.DataFrame({"block_id": [1, 2], "vertex_id": [1, 1]})
    return RouteNetwork.from_tables(segments, destinations, linkages)


def test_allocated_build_and_maintain_are_charged_per_block() -> None:
    """Build is once per block; maintain is charged on each routed year."""
    network = _network()
    allocation = {
        (1, "destination.mill_A"): (1000.0, 100.0, 0.1),
        (2, "destination.mill_A"): (500.0, 50.0, 0.2),
    }
    ledger = RouteCostLedger(network, cost_allocation=allocation)
    route = network.route(1, "destination.mill_A")
    assert route is not None
    ledger.record(0, 1, "product.Yield", 100.0, "destination.mill_A", route)
    ledger.record(1, 2, "product.Yield", 50.0, "destination.mill_A", route)
    # a second product for block 1 in the same year must not charge build twice
    ledger.record(0, 1, "product.Pulp", 25.0, "destination.mill_A", route)

    accounts = ledger.account_values(
        [
            RouteAccount("destination.mill_A", "allocated_build", "route.build"),
            RouteAccount("destination.mill_A", "allocated_maintain", "route.maintain"),
            RouteAccount("destination.mill_A", "allocated_haul", "route.haul"),
        ]
    )
    values = {
        (int(row.offset), str(row.account)): float(row.value)
        for row in accounts.itertuples(index=False)
    }
    # build is a fixed block cost, charged once
    assert values[(0, "route.build")] == 1000.0
    assert values[(1, "route.build")] == 500.0
    # maintain is the fixed annual block cost, charged once per routed year
    assert values[(0, "route.maintain")] == 100.0
    assert values[(1, "route.maintain")] == 50.0
    # block 1 haul: 125 * 0.1; block 2: 50 * 0.2
    assert abs(values[(0, "route.haul")] - 12.5) < 1e-12
    assert abs(values[(1, "route.haul")] - 10.0) < 1e-12

    table = ledger.allocation_table()
    assert set(table["block_id"]) == {1, 2}
    assert table.loc[table["block_id"] == 1, "volume_m3"].iloc[0] == 125.0
    assert table.loc[table["block_id"] == 1, "build_cost"].iloc[0] == 1000.0
    assert table.loc[table["block_id"] == 1, "maintain_cost"].iloc[0] == 100.0


def test_route_cost_allocation_loads_from_a_table(tmp_path: Path) -> None:
    """The allocation table is read into (block, destination) rates."""
    path = tmp_path / "allocation.csv"
    pd.DataFrame(
        {
            "block_id": [1, 2],
            "destination": ["destination.mill_A", "destination.mill_A"],
            "build_cost_cad": [1000.0, 500.0],
            "maintain_cost_cad": [100.0, 50.0],
            "haul_cost_per_m3": [0.1, 0.2],
        }
    ).to_csv(path, index=False)
    rates = load_route_cost_allocation(path)
    assert rates[(1, "destination.mill_A")] == (1000.0, 100.0, 0.1)
    assert rates[(2, "destination.mill_A")] == (500.0, 50.0, 0.2)


def test_route_config_uses_allocated_accounts(tmp_path: Path) -> None:
    """A route config can point at an allocation table and use allocated account kinds."""
    (tmp_path / "segments.csv").write_text(
        "from_vertex,to_vertex,length_m,haul_cost,build_cost,maintain_cost\n"
        "1,2,1000.0,0.1,5000.0,2000.0\n",
        encoding="utf-8",
    )
    (tmp_path / "destinations.csv").write_text(
        "dest_id,vertex_id\ndestination.mill_A,2\n", encoding="utf-8"
    )
    (tmp_path / "linkages.csv").write_text(
        "block_id,vertex_id\n1,1\n", encoding="utf-8"
    )
    (tmp_path / "allocation.csv").write_text(
        "block_id,destination,build_cost_cad,maintain_cost_cad,haul_cost_per_m3\n"
        "1,destination.mill_A,1000.0,100.0,0.1\n",
        encoding="utf-8",
    )
    config_path = tmp_path / "route.yaml"
    config_path.write_text(
        "route:\n"
        "  segments: segments.csv\n"
        "  destinations: destinations.csv\n"
        "  linkages: linkages.csv\n"
        "  cost_allocation: allocation.csv\n"
        "route_accounts:\n"
        "  - {destination: destination.mill_A, kind: allocated_build, account: route.build}\n",
        encoding="utf-8",
    )
    config = load_route_config(config_path)
    assert config.model.cost_allocation[(1, "destination.mill_A")] == (1000.0, 100.0, 0.1)
    assert config.route_accounts[0].kind == "allocated_build"

    ledger = RouteCostLedger(
        config.model.network, cost_allocation=config.model.cost_allocation
    )
    route = config.model.network.route(1, "destination.mill_A")
    assert route is not None
    ledger.record(0, 1, "product.Yield", 10.0, "destination.mill_A", route)
    ledger.write(tmp_path)
    written = pd.read_csv(tmp_path / "route_allocation_values.csv")
    assert written["build_cost"].iloc[0] == 1000.0
