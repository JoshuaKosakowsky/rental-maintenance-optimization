"""Read and validate workbook inputs for the rental maintenance analysis."""

from __future__ import annotations

import argparse
from collections.abc import Iterator, Mapping
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from sys import float_info
from types import MappingProxyType
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from openpyxl import Workbook, load_workbook
from openpyxl.utils.exceptions import InvalidFileException


class WorkbookDataError(ValueError):
    """An invalid workbook or table entry that the caller can correct."""


@dataclass(frozen=True, slots=True)
class Job:
    hours: float
    house: str | None
    description: str | None
    priority: int | None
    can_defer: bool | None
    deferral_penalty: float | None
    base_job: bool | None


@dataclass(frozen=True, slots=True)
class Contractor:
    regular_hours: float
    max_overtime: float | None
    overtime_surcharge: float | None


@dataclass(frozen=True, slots=True)
class MaintenanceData:
    jobs: Mapping[str, Job]
    contractors: Mapping[str, Contractor]
    quotes_by_job: Mapping[str, Mapping[str, float]]


@dataclass(slots=True)
class _Row:
    sheet: str
    number: int
    values: dict[str, object]

    def error(self, column: str, message: str) -> WorkbookDataError:
        return WorkbookDataError(f"{self.sheet} row {self.number}, {column}: {message}")

    def text(self, column: str) -> str:
        value = self.values.get(column)
        if not isinstance(value, str) or not value.strip():
            raise self.error(column, "expected nonempty text")
        return value.strip()

    def optional_text(self, column: str) -> str | None:
        if self.values.get(column) is None:
            return None
        return self.text(column)

    def nonnegative_number(self, column: str) -> float:
        value = self.values.get(column)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise self.error(column, "expected a finite, nonnegative number")
        if not 0 <= value <= float_info.max:
            raise self.error(column, "expected a finite, nonnegative number")
        return float(value)

    def optional_number(self, column: str) -> float | None:
        if self.values.get(column) is None:
            return None
        return self.nonnegative_number(column)

    def optional_integer(self, column: str) -> int | None:
        value = self.optional_number(column)
        if value is None:
            return None
        if not value.is_integer():
            raise self.error(column, "expected a whole number")
        return int(value)

    def optional_flag(self, column: str) -> bool | None:
        value = self.values.get(column)
        if value is None:
            return None
        if value not in (0, 1):
            raise self.error(column, "expected 0, 1, or an Excel boolean")
        return bool(value)


def _rows(
    workbook: Workbook,
    sheet_name: str,
    required: tuple[str, ...],
    optional: tuple[str, ...] = (),
) -> Iterator[_Row]:
    if sheet_name not in {sheet.title for sheet in workbook.worksheets}:
        raise WorkbookDataError(f"missing worksheet {sheet_name!r}")
    sheet = workbook[sheet_name]
    # Derive the bounds from the actual rows, even when a writer saved stale dimensions.
    sheet.reset_dimensions()
    known = set(required + optional)
    with closing(sheet.iter_rows()) as rows:
        columns = {}
        for index, cell in enumerate(next(rows, ())):
            name = cell.value.strip() if isinstance(cell.value, str) else None
            if name not in known:
                continue
            if cell.data_type != "s":
                raise WorkbookDataError(f"{sheet_name} row 1: expected a text header for {name!r}")
            if name in columns:
                raise WorkbookDataError(f"{sheet_name} row 1: duplicate header {name!r}")
            columns[name] = index
        missing = [name for name in required if name not in columns]
        if missing:
            raise WorkbookDataError(f"{sheet_name} row 1: missing columns {', '.join(missing)}")

        for number, cells in enumerate(rows, start=2):
            values = {}
            for name, index in columns.items():
                if index >= len(cells):
                    continue
                cell = cells[index]
                if cell.data_type in {"e", "f"}:
                    raise WorkbookDataError(
                        f"{sheet_name} row {number}, {name}: expected a value cell"
                    )
                values[name] = cell.value
            if any(value is not None for value in values.values()):
                yield _Row(sheet_name, number, values)


def _load_jobs(workbook: Workbook) -> dict[str, Job]:
    jobs = {}
    optional = ("House", "Description", "Priority", "CanDefer", "DeferralPenalty", "BaseJob")
    for row in _rows(workbook, "Jobs", ("Job", "Hours"), optional):
        job = row.text("Job")
        if job in jobs:
            raise row.error("Job", f"duplicate job {job!r}")
        hours = row.nonnegative_number("Hours")
        if hours == 0:
            raise row.error("Hours", "expected more than zero labor hours")
        jobs[job] = Job(
            hours=hours,
            house=row.optional_text("House"),
            description=row.optional_text("Description"),
            priority=row.optional_integer("Priority"),
            can_defer=row.optional_flag("CanDefer"),
            deferral_penalty=row.optional_number("DeferralPenalty"),
            base_job=row.optional_flag("BaseJob"),
        )
    return jobs


def _load_contractors(workbook: Workbook) -> dict[str, Contractor]:
    contractors = {}
    required = ("Contractor", "RegularHours")
    optional = ("MaxOvertime", "OvertimeSurcharge")
    for row in _rows(workbook, "Contractors", required, optional):
        contractor = row.text("Contractor")
        if contractor in contractors:
            raise row.error("Contractor", f"duplicate contractor {contractor!r}")
        contractors[contractor] = Contractor(
            regular_hours=row.nonnegative_number("RegularHours"),
            max_overtime=row.optional_number("MaxOvertime"),
            overtime_surcharge=row.optional_number("OvertimeSurcharge"),
        )
    return contractors


def _load_quotes(
    workbook: Workbook, jobs: Mapping[str, Job], contractors: Mapping[str, Contractor]
) -> dict[str, Mapping[str, float]]:
    quotes: dict[str, dict[str, float]] = {}
    for row in _rows(workbook, "Quotes", ("Job", "Contractor", "Cost")):
        job = row.text("Job")
        contractor = row.text("Contractor")
        if job not in jobs:
            raise row.error("Job", f"unknown job {job!r}")
        if contractor not in contractors:
            raise row.error("Contractor", f"unknown contractor {contractor!r}")
        options = quotes.setdefault(job, {})
        if contractor in options:
            raise row.error("Contractor", f"duplicate quote for {job!r} and {contractor!r}")
        options[contractor] = row.nonnegative_number("Cost")
    return {job: MappingProxyType(options) for job, options in quotes.items()}


def load_workbook_data(path: str | Path) -> MaintenanceData:
    """Read the workbook selected by the caller and index its quoted job-contractor pairs."""
    path = Path(path)
    base_dir = Path.cwd().resolve()
    resolved_path = path.resolve()
    try:
        resolved_path.relative_to(base_dir)
    except ValueError as error:
        raise WorkbookDataError(f"{path}: path must be within {base_dir}") from error
    if resolved_path.suffix.lower() != ".xlsx":
        raise WorkbookDataError(f"{resolved_path}: expected an .xlsx workbook")
    try:
        with resolved_path.open("rb") as source:
            workbook = load_workbook(source, read_only=True, keep_links=False)
            with closing(workbook):
                jobs = _load_jobs(workbook)
                contractors = _load_contractors(workbook)
                quotes = _load_quotes(workbook, jobs, contractors)
    except WorkbookDataError as error:
        raise WorkbookDataError(f"{resolved_path}: {error}") from error
    except (BadZipFile, InvalidFileException, KeyError, OSError, ParseError, ValueError) as error:
        raise WorkbookDataError(f"{resolved_path}: could not read workbook ({error})") from error
    return MaintenanceData(
        jobs=MappingProxyType(jobs),
        contractors=MappingProxyType(contractors),
        quotes_by_job=MappingProxyType(quotes),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a rental maintenance input workbook.")
    parser.add_argument("workbook", type=Path)
    args = parser.parse_args()
    try:
        data = load_workbook_data(args.workbook)
    except WorkbookDataError as error:
        parser.error(str(error))
    quote_count = sum(len(options) for options in data.quotes_by_job.values())
    print(f"{len(data.jobs):,} jobs, {len(data.contractors):,} contractors, {quote_count:,} quotes")
    print(f"{len(data.jobs) - len(data.quotes_by_job):,} jobs with no quotes")


if __name__ == "__main__":
    main()
