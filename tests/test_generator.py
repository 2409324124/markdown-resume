from pathlib import Path

from src.generator import ResumeGenerator


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_MD = PROJECT_ROOT / "examples" / "source" / "sample.md"


def test_html_destination_without_suffix_is_treated_as_directory(tmp_path):
    destination = tmp_path / "site"

    ResumeGenerator(PROJECT_ROOT).generate_html(SAMPLE_MD, output_path=destination)

    output = destination / "sample.html"
    assert output.exists()
    assert "<title>Craig Davis | Senior PHP Developer, UX Director</title>" in (
        output.read_text(encoding="utf-8")
    )


def test_keephtml_writes_intermediate_html_next_to_pdf(tmp_path):
    pdf_path = tmp_path / "resume.pdf"

    ResumeGenerator(PROJECT_ROOT).generate_pdf(
        SAMPLE_MD,
        output_path=pdf_path,
        keep_html=True,
    )

    html_path = tmp_path / "resume.html"
    assert pdf_path.exists()
    assert html_path.exists()
    assert '<body class="pdf">' in html_path.read_text(encoding="utf-8")
