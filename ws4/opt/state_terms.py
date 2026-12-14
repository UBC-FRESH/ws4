"""Move terms that price what the resident pages cannot hold.

The resident pages hold per-block feature and product rows, so a target on one of those
accounts is priced by :class:`~ws4.opt.model2_trajectory.StateObjective`. Three families of
objective terms are not per-block sums - spatial penalties, patch size-distribution accounts
and route accounts - and each is implemented here as a :class:`~ws4.opt.model2_trajectory.MoveTerm`
so the fast search can price them without committing a rejected move.

Every term reproduces the operator-registry evaluator's arithmetic; the tests assert that
against the optimizer itself.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any

from ..patch.constraints import core_area_violations, opening_violations
from .objective import flow_penalty, penalty, period_value, priority_total

if TYPE_CHECKING:
    from .engine import Optimizer
    from .model2_trajectory import MoveTerm
    from .objective import Target
    from .patch import PatchModel

Chain = tuple[tuple[str, int], ...]
Change = Mapping[int, Sequence[tuple[str, int]] | None]


def price_targets(
    index: Mapping[tuple[int, str], float], targets: Sequence[Target], years: int
) -> float:
    """Return the total penalty of ``targets`` over an account-value index.

    Parameters
    ----------
    index : mapping of (int, str) to float
        Account values by ``(year, account)``.
    targets : sequence of Target
        The targets this term owns.
    years : int
        The horizon, for flow targets.

    Returns
    -------
    float
        The priority-weighted total, exactly as :func:`ws4.opt.objective.objective` computes it.
    """
    penalties: list[float] = []
    for target in targets:
        if not target.active:
            penalties.append(0.0)
            continue
        if target.flow:
            penalties.append(flow_penalty(index, target, years))
            continue
        penalties.append(penalty(period_value(index, target), target))
    return priority_total(targets, penalties)


def _years_of(chain: Sequence[tuple[str, int]] | None) -> tuple[int, ...]:
    """Return a chain's disturbance years, sorted."""
    if not chain:
        return ()
    return tuple(sorted(int(year) for _treatment, year in chain))


class SpatialPenaltyTerm:
    """Opening-size, green-up and core-area penalties, priced incrementally.

    The penalty is the one :meth:`ws4.opt.engine.Optimizer._spatial_penalty` computes: the
    summed excess opening area, the summed green-up shortfall and the summed core-area
    shortfall, weighted by ``weight``. Opening and core-area are per year, green-up is per
    adjacency edge, so a change re-prices only the years and edges it touches.

    Parameters
    ----------
    block_area : mapping of int to float
        The area of each block, in hectares.
    edges : sequence of (int, int, float)
        The adjacency edges ``(src, dst, shared_length)``.
    weight : float, optional
        The spatial weight the optimizer multiplies the penalty by.
    max_opening_ha : float or None, optional
        The maximum opening size, or None to skip the opening check.
    min_green_up_years : int or None, optional
        The green-up interval, or None to skip the green-up check.
    min_core_area_ha : float or None, optional
        The minimum core area, or None to skip the core-area check.
    core_buffer_m : float or None, optional
        The core-area buffer width, in metres.
    """

    def __init__(
        self,
        *,
        block_area: Mapping[int, float],
        edges: Sequence[tuple[int, int, float]],
        weight: float = 1.0,
        max_opening_ha: float | None = None,
        min_green_up_years: int | None = None,
        min_core_area_ha: float | None = None,
        core_buffer_m: float | None = None,
    ) -> None:
        """Build the term.

        Parameters
        ----------
        block_area : mapping of int to float
            The area of each block, in hectares.
        edges : sequence of (int, int, float)
            The adjacency edges ``(src, dst, shared_length)``.
        weight : float, optional
            The spatial weight the optimizer multiplies the penalty by.
        max_opening_ha : float or None, optional
            The maximum opening size, or None to skip the opening check.
        min_green_up_years : int or None, optional
            The green-up interval, or None to skip the green-up check.
        min_core_area_ha : float or None, optional
            The minimum core area, or None to skip the core-area check.
        core_buffer_m : float or None, optional
            The core-area buffer width, in metres.
        """
        self.block_area = dict(block_area)
        self.weight = float(weight)
        self.max_opening_ha = max_opening_ha
        self.min_green_up_years = min_green_up_years
        self.min_core_area_ha = min_core_area_ha
        self.core_buffer_m = core_buffer_m
        self._edges = list(edges)
        self._edges_by_block: dict[int, list[tuple[int, int, float]]] = {}
        for source, target, length in self._edges:
            self._edges_by_block.setdefault(int(source), []).append((source, target, length))
            self._edges_by_block.setdefault(int(target), []).append((source, target, length))
        self._years_by_block: dict[int, tuple[int, ...]] = {}
        self._blocks_by_year: dict[int, set[int]] = {}
        self._opening: dict[int, float] = {}
        self._core: dict[int, float] = {}
        self._greenup: dict[tuple[int, int], float] = {}
        self._incident: list[tuple[int, int, float]] = []

    # ---- helpers ---------------------------------------------------------
    def _incident_edges(self, disturbed: set[int]) -> list[tuple[int, int, float]]:
        """Return the edges incident to any disturbed block, de-duplicated."""
        seen: set[tuple[int, int, float]] = set()
        for block in disturbed:
            seen.update(self._edges_by_block.get(block, ()))
        return list(seen)

    def _year_opening(self, year: int, blocks: set[int], incident: Sequence[Any]) -> float:
        """Return one year's opening penalty."""
        if self.max_opening_ha is None or not blocks:
            return 0.0
        pairs = [(source, target) for source, target, _length in incident]
        return sum(
            float(str(record["area_ha"])) - self.max_opening_ha
            for record in opening_violations(
                {year: blocks}, pairs, self.block_area, self.max_opening_ha
            )
        )

    def _year_core(self, year: int, blocks: set[int], incident: Sequence[Any]) -> float:
        """Return one year's core-area penalty."""
        if self.min_core_area_ha is None or self.core_buffer_m is None or not blocks:
            return 0.0
        return sum(
            self.min_core_area_ha - float(str(record["area_ha"]))
            for record in core_area_violations(
                {year: blocks},
                incident,
                self.block_area,
                self.core_buffer_m,
                self.min_core_area_ha,
            )
        )

    def _edge_greenup(
        self, source: int, target: int, years: Mapping[int, tuple[int, ...]]
    ) -> float:
        """Return one edge's green-up penalty."""
        if self.min_green_up_years is None:
            return 0.0
        years_source = years.get(source)
        years_target = years.get(target)
        if not years_source or not years_target:
            return 0.0
        gap = min(abs(int(a) - int(b)) for a in years_source for b in years_target)
        return float(self.min_green_up_years - gap) if gap < self.min_green_up_years else 0.0

    def _total(
        self, opening: Mapping[int, float], core: Mapping[int, float], greenup: Mapping[Any, float]
    ) -> float:
        """Return the weighted penalty of the three components."""
        return self.weight * (sum(opening.values()) + sum(core.values()) + sum(greenup.values()))

    # ---- move term -------------------------------------------------------
    def value(self) -> float:
        """Return the current weighted penalty.

        Returns
        -------
        float
            The penalty the current schedule carries.
        """
        return self._total(self._opening, self._core, self._greenup)

    def _candidate(self, changes: Change) -> dict[str, Any]:
        """Return the candidate view a change set implies, without applying it."""
        years_by_block = dict(self._years_by_block)
        blocks_by_year = {year: set(blocks) for year, blocks in self._blocks_by_year.items()}
        entering: set[int] = set()
        leaving: set[int] = set()
        touched_years: set[int] = set()
        for block, chain in changes.items():
            block = int(block)
            previous = years_by_block.get(block, ())
            candidate = _years_of(chain)
            years_by_block[block] = candidate
            for year in set(previous) | set(candidate):
                blocks_by_year.setdefault(year, set())
                blocks_by_year[year].discard(block)
                touched_years.add(year)
            for year in candidate:
                blocks_by_year.setdefault(year, set()).add(block)
            if previous and not candidate:
                leaving.add(block)
            elif candidate and not previous:
                entering.add(block)
        for year in list(blocks_by_year):
            if not blocks_by_year[year]:
                del blocks_by_year[year]
        disturbed = {block for block, years in years_by_block.items() if years}
        return {
            "years_by_block": years_by_block,
            "blocks_by_year": blocks_by_year,
            "disturbed": disturbed,
            "entering": entering,
            "leaving": leaving,
            "touched_years": touched_years,
        }

    def price(self, changes: Change) -> float:
        """Return the penalty if ``changes`` were applied, without applying them.

        Parameters
        ----------
        changes : mapping of int to sequence of (str, int) or None
            The candidate assignment per block; ``None`` clears the block.

        Returns
        -------
        float
            The candidate weighted penalty.
        """
        if not changes:
            return self.value()
        view = self._candidate(changes)
        years_by_block = view["years_by_block"]
        blocks_by_year = view["blocks_by_year"]
        disturbed = view["disturbed"]
        membership_changed = bool(view["entering"] or view["leaving"])
        incident = self._incident_edges(disturbed) if membership_changed else self._incident

        opening = dict(self._opening)
        core = dict(self._core)
        greenup = dict(self._greenup)

        opening_years = set(view["touched_years"])
        core_years = set(view["touched_years"])
        if membership_changed:
            # A block entering or leaving the disturbed set changes which edges the
            # perimeters see, so every year with a patch next to it is re-priced.
            moved = view["entering"] | view["leaving"]
            for block in moved:
                for source, target, _length in self._edges_by_block.get(block, ()):
                    other = target if source == block else source
                    core_years.update(
                        blocks_by_year.get(other, set())
                        and {y for y, members in blocks_by_year.items() if other in members}
                    )
        for year in opening_years:
            opening[year] = self._year_opening(year, blocks_by_year.get(year, set()), incident)
        for year in core_years:
            core[year] = self._year_core(year, blocks_by_year.get(year, set()), incident)

        touched_blocks = {int(block) for block in changes}
        seen: set[tuple[int, int]] = set()
        for block in touched_blocks:
            for source, target, _length in self._edges_by_block.get(block, ()):
                key = (min(int(source), int(target)), max(int(source), int(target)))
                if key in seen:
                    continue
                seen.add(key)
                greenup[key] = self._edge_greenup(key[0], key[1], years_by_block)
        return self._total(opening, core, greenup)

    def reset(self, schedule: Mapping[int, Sequence[tuple[str, int]] | None]) -> None:
        """Set the term to a whole schedule.

        Parameters
        ----------
        schedule : mapping of int to sequence of (str, int) or None
            The schedule to price.
        """
        self._years_by_block = {}
        self._blocks_by_year = {}
        self._opening = {}
        self._core = {}
        self._greenup = {}
        self._incident = []
        for block, chain in schedule.items():
            self.commit({int(block): chain})

    def commit(self, changes: Change) -> None:
        """Apply ``changes`` to the term.

        Parameters
        ----------
        changes : mapping of int to sequence of (str, int) or None
            The accepted assignment per block; ``None`` clears the block.
        """
        if not changes:
            return
        view = self._candidate(changes)
        self._years_by_block = view["years_by_block"]
        self._blocks_by_year = view["blocks_by_year"]
        self._incident = self._incident_edges(view["disturbed"])
        for year in view["touched_years"]:
            self._opening[year] = self._year_opening(
                year, self._blocks_by_year.get(year, set()), self._incident
            )
        # Re-price the years whose perimeters the membership change touches.
        years = set(view["touched_years"])
        if view["entering"] or view["leaving"]:
            for block in view["entering"] | view["leaving"]:
                for source, target, _length in self._edges_by_block.get(block, ()):
                    other = target if source == block else source
                    years.update(
                        year for year, members in self._blocks_by_year.items() if other in members
                    )
        for year in years:
            self._core[year] = self._year_core(
                year, self._blocks_by_year.get(year, set()), self._incident
            )
        for block in {int(block) for block in changes}:
            for source, target, _length in self._edges_by_block.get(block, ()):
                key = (min(int(source), int(target)), max(int(source), int(target)))
                self._greenup[key] = self._edge_greenup(key[0], key[1], self._years_by_block)


class CompositeMoveTerm:
    """Several move terms priced as one.

    Parameters
    ----------
    terms : sequence of MoveTerm
        The terms to sum.
    """

    def __init__(self, terms: Sequence[MoveTerm]) -> None:
        """Build the composite.

        Parameters
        ----------
        terms : sequence of MoveTerm
            The terms to sum.
        """
        self.terms = tuple(terms)

    def value(self) -> float:
        """Return the summed current contribution.

        Returns
        -------
        float
            The sum of every term's :meth:`value`.
        """
        return sum(term.value() for term in self.terms)

    def price(self, changes: Change) -> float:
        """Return the summed candidate contribution.

        Parameters
        ----------
        changes : mapping of int to sequence of (str, int) or None
            The candidate assignment per block.

        Returns
        -------
        float
            The sum of every term's :meth:`price`.
        """
        return sum(term.price(changes) for term in self.terms)

    def commit(self, changes: Change) -> None:
        """Apply ``changes`` to every term.

        Parameters
        ----------
        changes : mapping of int to sequence of (str, int) or None
            The accepted assignment per block.
        """
        for term in self.terms:
            term.commit(changes)

    def reset(self, schedule: Mapping[int, Sequence[tuple[str, int]] | None]) -> None:
        """Set every term to a whole schedule.

        Parameters
        ----------
        schedule : mapping of int to sequence of (str, int) or None
            The schedule to price.
        """
        for term in self.terms:
            reset = getattr(term, "reset", None)
            if reset is not None:
                reset(schedule)


class RouteAccountTerm:
    """Route accounts priced from per-block deltas.

    The optimizer's route values are a sum of per-block deltas for the additive account
    kinds, so a change re-prices only the blocks it touches. Delivery targets, opened-road
    sets, per-segment (build and maintain) accounts and duplicate accounts are not per-block
    sums and are reported as blockers by :func:`build_state_terms`.

    Parameters
    ----------
    optimizer : Optimizer
        The optimizer whose route model and per-block deltas are reused.
    targets : sequence of Target
        Every target; the term owns the route-account ones.
    years : int
        The horizon, for flow targets.
    """

    def __init__(self, *, optimizer: Optimizer, targets: Sequence[Target], years: int) -> None:
        """Build the term.

        Parameters
        ----------
        optimizer : Optimizer
            The optimizer whose route model and per-block deltas are reused.
        targets : sequence of Target
            Every target; the term owns the route-account ones.
        years : int
            The horizon, for flow targets.
        """
        _model, route_accounts, _duplicates = optimizer.route()
        self._optimizer = optimizer
        self.years = int(years)
        self._accounts = {str(account.account) for account in route_accounts}
        self.owned = tuple(target for target in targets if str(target.account) in self._accounts)
        self._schedule: dict[int, Chain] = {}
        self._cells: dict[tuple[int, str], float] = {}

    def _delta(
        self, block: int, chain: Sequence[tuple[str, int]] | None
    ) -> dict[tuple[int, str], float]:
        """Return one block's route-account delta."""
        if not chain:
            return {}
        return self._optimizer._block_route_delta(int(block), tuple(chain))

    def value(self) -> float:
        """Return the penalty of the owned targets for the current schedule.

        Returns
        -------
        float
            The route-account penalty.
        """
        return price_targets(self._cells, self.owned, self.years)

    def price(self, changes: Change) -> float:
        """Return the penalty if ``changes`` were applied, without applying them.

        Parameters
        ----------
        changes : mapping of int to sequence of (str, int) or None
            The candidate assignment per block.

        Returns
        -------
        float
            The candidate route-account penalty.
        """
        cells = dict(self._cells)
        for block, chain in changes.items():
            block = int(block)
            for cell, value in self._delta(block, self._schedule.get(block)).items():
                cells[cell] = cells.get(cell, 0.0) - value
            for cell, value in self._delta(block, chain).items():
                cells[cell] = cells.get(cell, 0.0) + value
        return price_targets(cells, self.owned, self.years)

    def commit(self, changes: Change) -> None:
        """Apply ``changes`` to the term.

        Parameters
        ----------
        changes : mapping of int to sequence of (str, int) or None
            The accepted assignment per block.
        """
        for block, chain in changes.items():
            block = int(block)
            for cell, value in self._delta(block, self._schedule.get(block)).items():
                self._cells[cell] = self._cells.get(cell, 0.0) - value
            for cell, value in self._delta(block, chain).items():
                self._cells[cell] = self._cells.get(cell, 0.0) + value
            if chain is None:
                self._schedule.pop(block, None)
            else:
                self._schedule[block] = tuple((str(t), int(y)) for t, y in chain)

    def reset(self, schedule: Mapping[int, Sequence[tuple[str, int]] | None]) -> None:
        """Set the term to a whole schedule.

        Parameters
        ----------
        schedule : mapping of int to sequence of (str, int) or None
            The schedule to price.
        """
        self._schedule = {}
        self._cells = {}
        for block, chain in schedule.items():
            self.commit({int(block): chain})


class PatchAccountTerm:
    """Patch size-distribution accounts, priced through the incremental patch model.

    The patch model already keeps per-group, per-year states and stages a move so it can be
    reverted, so this term prices a candidate by staging it, reading the cells, and
    reverting.

    Parameters
    ----------
    model : PatchModel
        The optimizer's patch model, already reset to the starting schedule.
    targets : sequence of Target
        Every target; the term owns the patch-account ones.
    years : int
        The horizon, for flow targets.
    """

    def __init__(self, *, model: PatchModel, targets: Sequence[Target], years: int) -> None:
        """Build the term.

        Parameters
        ----------
        model : PatchModel
            The optimizer's patch model, already reset to the starting schedule.
        targets : sequence of Target
            Every target; the term owns the patch-account ones.
        years : int
            The horizon, for flow targets.
        """
        self.model = model
        self.years = int(years)
        names = {str(account.name) for account in model.accounts}
        self.owned = tuple(
            target
            for target in targets
            if str(target.account) in names or str(target.account).startswith("patch.")
        )

    def _candidate(self, changes: Change) -> tuple[list[int], dict[int, Chain]]:
        """Return the changed blocks and the schedule they imply."""
        candidate = dict(self.model.assignments)
        changed: list[int] = []
        for block, chain in changes.items():
            block = int(block)
            changed.append(block)
            if chain is None:
                candidate.pop(block, None)
            else:
                candidate[block] = tuple((str(t), int(y)) for t, y in chain)
        return changed, candidate

    def value(self) -> float:
        """Return the penalty of the owned targets for the current schedule.

        Returns
        -------
        float
            The patch-account penalty.
        """
        return price_targets(self.model.cell_map(), self.owned, self.years)

    def price(self, changes: Change) -> float:
        """Return the penalty if ``changes`` were applied, without applying them.

        Parameters
        ----------
        changes : mapping of int to sequence of (str, int) or None
            The candidate assignment per block.

        Returns
        -------
        float
            The candidate patch-account penalty.
        """
        if not changes:
            return self.value()
        changed, candidate = self._candidate(changes)
        before = self.model.cell_map()
        delta = self.model.pending(changed, candidate)
        cells = dict(before)
        for cell, value in delta.items():
            cells[cell] = cells.get(cell, 0.0) + value
        self.model.revert()
        return price_targets(cells, self.owned, self.years)

    def commit(self, changes: Change) -> None:
        """Apply ``changes`` to the term.

        Parameters
        ----------
        changes : mapping of int to sequence of (str, int) or None
            The accepted assignment per block.
        """
        if not changes:
            return
        changed, candidate = self._candidate(changes)
        self.model.pending(changed, candidate)
        self.model.commit(changed, candidate)

    def reset(self, schedule: Mapping[int, Sequence[tuple[str, int]] | None]) -> None:
        """Set the term to a whole schedule.

        Parameters
        ----------
        schedule : mapping of int to sequence of (str, int) or None
            The schedule to price.
        """
        self.model.reset(
            {
                int(block): tuple((str(t), int(y)) for t, y in chain)
                for block, chain in schedule.items()
                if chain
            }
        )


def build_state_terms(
    optimizer: Optimizer, targets: Sequence[Target], *, years: int
) -> tuple[CompositeMoveTerm | None, list[str]]:
    """Build the move terms a state run needs, and name the options that block one.

    Parameters
    ----------
    optimizer : Optimizer
        The optimizer configured for the run.
    targets : sequence of Target
        Every target of the run.
    years : int
        The horizon.

    Returns
    -------
    tuple of (CompositeMoveTerm or None, list of str)
        The terms to price alongside the resident pages, and the option names that still
        require the operator-registry engine.
    """
    terms: list[MoveTerm] = []
    blockers: list[str] = []

    cfg = optimizer.cfg
    spatial_active = not cfg.allow_spatial_override and (
        cfg.max_opening_ha is not None
        or cfg.min_green_up_years is not None
        or cfg.min_core_area_ha is not None
    )
    if spatial_active:
        if not cfg.topology_path:
            blockers.append("topology")
        else:
            terms.append(
                SpatialPenaltyTerm(
                    block_area=optimizer._block_area(),
                    edges=optimizer._graph(),
                    weight=cfg.spatial_weight,
                    max_opening_ha=cfg.max_opening_ha,
                    min_green_up_years=cfg.min_green_up_years,
                    min_core_area_ha=cfg.min_core_area_ha,
                    core_buffer_m=cfg.core_buffer_m,
                )
            )

    patch = optimizer.patch_model()
    if patch is not None:
        terms.append(PatchAccountTerm(model=patch, targets=targets, years=years))

    model, route_accounts, duplicates = optimizer.route()
    if model is not None and route_accounts:
        per_segment = any(str(account.kind) in {"build", "maintain"} for account in route_accounts)
        if model.delivery or model.network.opened is not None or per_segment or duplicates:
            blockers.append("route_config")
        else:
            terms.append(RouteAccountTerm(optimizer=optimizer, targets=targets, years=years))

    return (CompositeMoveTerm(terms) if terms else None), sorted(set(blockers))
