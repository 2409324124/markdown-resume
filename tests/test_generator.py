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


def test_compile_css_orders_base_screen_pdf_last(tmp_path):
    template = tmp_path / "templates" / "ordered" / "css"
    template.mkdir(parents=True)
    (template.parent / "index.html").write_text(
        "<html><head><style>{{ style }}</style></head><body>{{ resume }}</body></html>",
        encoding="utf-8",
    )
    (template / "pdf.css").write_text(".pdf-order { z-index: 4; }", encoding="utf-8")
    (template / "normalize.css").write_text(
        ".normalize-order { z-index: 1; }", encoding="utf-8"
    )
    (template / "resume.css").write_text(".resume-order { z-index: 2; }", encoding="utf-8")
    (template / "screen.css").write_text(".screen-order { z-index: 3; }", encoding="utf-8")

    css = ResumeGenerator(tmp_path).compile_css("ordered")

    assert css.index(".normalize-order") < css.index(".resume-order")
    assert css.index(".resume-order") < css.index(".screen-order")
    assert css.index(".screen-order") < css.index(".pdf-order")


def test_compact_cn_template_is_available_and_renders_sample():
    generator = ResumeGenerator(PROJECT_ROOT)

    assert any(item.startswith("compact-cn:") for item in generator.list_templates())

    html = generator.generate_html(SAMPLE_MD, template_name="compact-cn")
    assert "<title>Craig Davis | Senior PHP Developer, UX Director</title>" in html
    assert 'class="resume-shell"' in html
