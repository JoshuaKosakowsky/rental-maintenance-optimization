import re
import subprocess
import sys
from zipfile import ZipFile

import pytest
from openpyxl import Workbook

from rental_maintenance.data import WorkbookDataError, load_workbook_data


@pytest.fixture
def workbook() -> Workbook:
    workbook = Workbook()
    jobs = workbook.active
    jobs.title = "Jobs"
    jobs.append(["Hours", "Job", "BaseJob", "CanDefer", "Priority", "DeferralPenalty", "Extra"])
    jobs.append([1.5, " repair-1 ", 1, False, 2, 0, "=1+1"])
    jobs.append([])
    jobs.append([3, "repair-8", 0, True, 8, 7])
    jobs.append([2, "repair-9"])
    contractors = workbook.create_sheet("Contractors")
    contractors.append(["RegularHours", "Contractor", "MaxOvertime"])
    contractors.append([20, "HVAC"])
    contractors.append([0, "Unavailable", 0])
    quotes = workbook.create_sheet("Quotes")
    quotes.append(["Contractor", "Cost", "Job"])
    quotes.append(["HVAC", 45.75, "repair-1"])
    quotes.append(["Unavailable", 0, "repair-8"])
    return workbook


def test_loads_rows_by_header_and_indexes_only_actual_quotes(workbook, tmp_path):
    path = tmp_path / "inputs.xlsx"
    workbook.save(path)

    data = load_workbook_data(path)

    assert list(data.jobs) == ["repair-1", "repair-8", "repair-9"]
    assert data.jobs["repair-1"].hours == 1.5
    assert data.jobs["repair-1"].priority == 2
    assert data.jobs["repair-1"].can_defer is False
    assert data.jobs["repair-8"].base_job is False
    assert data.jobs["repair-8"].deferral_penalty == 7
    assert data.jobs["repair-9"].base_job is None
    assert data.contractors["HVAC"].max_overtime is None
    assert data.contractors["Unavailable"].regular_hours == 0
    assert data.contractors["Unavailable"].max_overtime == 0
    assert data.quotes_by_job == {"repair-1": {"HVAC": 45.75}, "repair-8": {"Unavailable": 0.0}}
    with pytest.raises(TypeError):
        data.quotes_by_job["repair-1"]["HVAC"] = 16


@pytest.mark.parametrize(
    ("sheet", "cell", "value", "message"),
    [
        ("Jobs", "A1", "Duration", r"Jobs row 1: missing columns Hours"),
        ("Jobs", "C1", " Job ", r"Jobs row 1: duplicate header 'Job'"),
        ("Jobs", "B4", "repair-1", r"Jobs row 4, Job: duplicate job 'repair-1'"),
        ("Jobs", "A4", 0, r"Jobs row 4, Hours: expected more than zero"),
        ("Jobs", "A4", "=2+2", r"Jobs row 4, Hours: expected a value cell"),
        ("Jobs", "B4", "#N/A", r"Jobs row 4, Job: expected a value cell"),
        ("Jobs", "C4", 2, r"Jobs row 4, BaseJob: expected 0, 1"),
        ("Jobs", "E4", 1.5, r"Jobs row 4, Priority: expected a whole number"),
        ("Contractors", "B3", "HVAC", r"Contractors row 3, Contractor: duplicate contractor"),
        ("Contractors", "A3", True, r"Contractors row 3, RegularHours: expected a finite"),
        ("Quotes", "C3", "missing", r"Quotes row 3, Job: unknown job 'missing'"),
        ("Quotes", "A3", "missing", r"Quotes row 3, Contractor: unknown contractor 'missing'"),
        ("Quotes", "B3", -1, r"Quotes row 3, Cost: expected a finite"),
    ],
)
def test_reports_invalid_cell_with_sheet_and_physical_row(
    workbook, tmp_path, sheet, cell, value, message
):
    workbook[sheet][cell] = value
    path = tmp_path / "invalid.xlsx"
    workbook.save(path)

    with pytest.raises(WorkbookDataError, match=message):
        load_workbook_data(path)


def test_rejects_duplicate_quote_pair(workbook, tmp_path):
    workbook["Quotes"].append(["HVAC", 23, "repair-1"])
    path = tmp_path / "duplicate-quote.xlsx"
    workbook.save(path)

    with pytest.raises(WorkbookDataError, match=r"Quotes row 4, Contractor: duplicate quote"):
        load_workbook_data(path)


def test_rejects_missing_sheet(workbook, tmp_path):
    del workbook["Quotes"]
    path = tmp_path / "missing-sheet.xlsx"
    workbook.save(path)

    with pytest.raises(WorkbookDataError, match=r"missing worksheet 'Quotes'"):
        load_workbook_data(path)


def test_loads_rows_after_stale_worksheet_dimensions(workbook, tmp_path):
    original = tmp_path / "original.xlsx"
    path = tmp_path / "stale-dimensions.xlsx"
    workbook.save(original)
    with ZipFile(original) as source, ZipFile(path, "w") as output:
        for name in source.namelist():
            contents = source.read(name)
            if name == "xl/worksheets/sheet1.xml":
                contents, count = re.subn(
                    rb'<dimension ref="[^"]+"', b'<dimension ref="A1:B2"', contents
                )
                assert count == 1
            output.writestr(name, contents)

    assert load_workbook_data(path).jobs["repair-9"].hours == 2


def test_reports_an_unreadable_workbook(tmp_path):
    path = tmp_path / "corrupt.xlsx"
    path.write_text("not a workbook")

    with pytest.raises(WorkbookDataError, match=r"corrupt.xlsx: could not read workbook"):
        load_workbook_data(path)


@pytest.mark.parametrize("external", [False, True], ids=["relative", "absolute-external"])
def test_cli_reads_selected_workbook_without_modifying_it(tmp_path, workbook, external):
    working_dir = tmp_path / "project"
    working_dir.mkdir()
    folder = tmp_path if external else working_dir
    selected = folder / "weekly repairs.xlsx"
    workbook.save(selected)
    original = selected.read_bytes()

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "rental_maintenance.data",
            str(selected) if external else selected.name,
        ],
        cwd=working_dir,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [
        "3 jobs, 2 contractors, 2 quotes",
        "1 jobs with no quotes",
    ]
    assert selected.read_bytes() == original
