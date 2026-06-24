"""Core resume generation pipeline: Markdown -> HTML/PDF."""

import os
import sys
import tempfile
from pathlib import Path
from typing import Optional, Tuple

import markdown as md_lib
from bs4 import BeautifulSoup
from jinja2 import Environment, BaseLoader, select_autoescape
from markupsafe import Markup
from weasyprint import HTML as WeasyHTML


class ResumeGenerator:
    def __init__(self, base_dir: Optional[Path] = None):
        if base_dir is None:
            base_dir = Path(__file__).resolve().parent.parent
        self.base_dir = Path(base_dir)

    @property
    def templates_dir(self) -> Path:
        return self.base_dir / 'templates'

    def list_templates(self) -> list[str]:
        templates = []
        for d in sorted(self.templates_dir.iterdir()):
            if d.is_dir() and (d / 'index.html').exists():
                desc = ''
                desc_file = d / 'description.txt'
                if desc_file.exists():
                    desc = desc_file.read_text(encoding='utf-8').strip()
                templates.append(f"{d.name}: {desc}")
        return templates

    def compile_css(self, template_name: str) -> str:
        """Compile LESS and CSS files from a template into a single CSS string."""
        css_dir = self.templates_dir / template_name / 'css'
        if not css_dir.is_dir():
            return ''

        elements_less = css_dir / 'elements.less'
        mixins = ''
        if elements_less.exists():
            mixins = elements_less.read_text(encoding='utf-8')

        css_files = sorted(css_dir.iterdir(), key=self._css_sort_key)
        result_parts = []

        for f in css_files:
            if f.suffix not in ('.css', '.less'):
                continue
            content = f.read_text(encoding='utf-8')
            if f.suffix == '.less' or f.name == 'elements.less':
                # Compile LESS -> CSS
                compiled = self._compile_less(content)
                if f.name != 'elements.less':
                    result_parts.append(compiled)
            else:
                # Plain CSS but may contain LESS-like nesting (e.g., &:after)
                # Try compiling as LESS; if it fails, use raw
                try:
                    compiled = self._compile_less(mixins + '\n' + content)
                    result_parts.append(compiled)
                except Exception:
                    result_parts.append(content)

        return '\n'.join(result_parts)

    @staticmethod
    def _css_sort_key(path: Path) -> tuple[int, str]:
        order = {
            'elements.less': 0,
            'normalize.css': 1,
            'resume.css': 2,
            'resume.less': 2,
            'screen.css': 3,
            'screen.less': 3,
            'pdf.css': 4,
            'pdf.less': 4,
        }
        return order.get(path.name, 10), path.name

    @staticmethod
    def _compile_less(less_source: str) -> str:
        """Compile LESS source to CSS."""
        import lesscpy
        from io import StringIO
        # lesscpy v0.15 uses different API
        if hasattr(lesscpy, 'compile'):
            return lesscpy.compile(StringIO(less_source), minify=False)
        else:
            from lesscpy import LessCompiler
            compiler = LessCompiler()
            return compiler.compile(StringIO(less_source), minify=False)

    def compile_links(self, template_name: str) -> str:
        """Collect all link files from a template's links/ directory."""
        links_dir = self.templates_dir / template_name / 'links'
        if not links_dir.is_dir():
            return ''
        parts = []
        for f in sorted(links_dir.iterdir()):
            if f.is_file():
                parts.append(f.read_text(encoding='utf-8').strip())
        return '\n'.join(parts)

    @staticmethod
    def _resolve_output_path(output_path: Path, md_path: Path, extension: str) -> Path:
        """Resolve a destination argument to an output file path."""
        if output_path.is_dir() or output_path.suffix == '':
            return output_path / f"{md_path.stem}.{extension}"
        return output_path

    def parse_markdown(self, md_path: Path) -> Tuple[str, str]:
        """Parse a markdown file, returning (html_body, title)."""
        content = md_path.read_text(encoding='utf-8')

        # Python-Markdown with extra extensions (matching MarkdownExtra)
        md = md_lib.Markdown(extensions=['extra', 'smarty'])
        html_body = md.convert(content)

        # Extract title from h1/h2
        soup = BeautifulSoup(html_body, 'html.parser')
        h1 = soup.find('h1')
        h2 = soup.find('h2')
        h1_text = h1.get_text().strip() if h1 else ''
        h2_text = h2.get_text().strip() if h2 else ''

        if h1_text and h2_text:
            title = f"{h1_text} | {h2_text}"
        elif h1_text:
            title = h1_text
        elif h2_text:
            title = h2_text
        else:
            title = 'Resume'

        return html_body, title

    def generate_html(
        self,
        md_path: Path,
        template_name: str = 'modern',
        output_path: Optional[Path] = None,
        refresh: bool = False,
        refresh_rate: int = 2,
    ) -> str:
        """Generate HTML resume from markdown file.

        Returns the rendered HTML string. Writes to output_path if provided.
        """
        # Resolve template
        template_html = self.templates_dir / template_name / 'index.html'
        if not template_html.exists():
            raise ValueError(f"Template '{template_name}' not found at {template_html}")

        # Parse markdown
        resume_html, title = self.parse_markdown(md_path)

        # Compile CSS and links
        style = self.compile_css(template_name)
        links = self.compile_links(template_name)

        # Render Jinja2 template
        template_source = template_html.read_text(encoding='utf-8')
        env = Environment(
            loader=BaseLoader(),
            autoescape=select_autoescape(['html', 'xml']),
        )
        template = env.from_string(template_source)

        rendered = template.render(
            title=title,
            style=Markup(style),
            links=Markup(links),
            resume=Markup(resume_html),
            header=Markup(''),   # reserved for template extension
            footer=Markup(''),   # reserved for template extension
            reload=refresh,
            refresh_rate=refresh_rate,
        )

        if output_path:
            output_path = self._resolve_output_path(output_path, md_path, 'html')
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(rendered, encoding='utf-8')
            print(f"Wrote html resume to: {output_path}", file=sys.stderr)

        return rendered

    def generate_pdf(
        self,
        md_path: Path,
        template_name: str = 'modern',
        output_path: Optional[Path] = None,
        html_only: bool = False,
        keep_html: bool = False,
    ) -> Optional[bytes]:
        """Generate PDF resume from markdown file.

        Returns PDF bytes if output_path is not set. Writes to output_path if provided.
        """
        # Generate HTML first
        html_content = self.generate_html(
            md_path=md_path,
            template_name=template_name,
            output_path=None,
        )

        # Add 'pdf' class to body for PDF-specific styling
        soup = BeautifulSoup(html_content, 'html.parser')
        body = soup.find('body')
        if body:
            existing = body.get('class', [])
            if isinstance(existing, str):
                existing = [existing]
            body['class'] = existing + ['pdf']
        html_content = str(soup)

        if html_only:
            if output_path:
                output_path = self._resolve_output_path(output_path, md_path, 'html')
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(html_content, encoding='utf-8')
                print(f"Wrote html resume to: {output_path}", file=sys.stderr)
            return None

        pdf_output_path = (
            self._resolve_output_path(output_path, md_path, 'pdf') if output_path else None
        )
        html_output_path = None
        if keep_html and pdf_output_path:
            html_output_path = pdf_output_path.with_suffix('.html')
            html_output_path.parent.mkdir(parents=True, exist_ok=True)
            html_output_path.write_text(html_content, encoding='utf-8')
            print(f"Wrote html resume to: {html_output_path}", file=sys.stderr)

        # Generate PDF with weasyprint
        if html_output_path:
            tmp_path = str(html_output_path)
        else:
            with tempfile.NamedTemporaryFile(
                suffix='.html', mode='w', encoding='utf-8', delete=False
            ) as tmp:
                tmp.write(html_content)
                tmp_path = tmp.name

        try:
            pdf_bytes = WeasyHTML(filename=tmp_path).write_pdf()

            if pdf_output_path:
                pdf_output_path.parent.mkdir(parents=True, exist_ok=True)
                pdf_output_path.write_bytes(pdf_bytes)
                print(f"Wrote pdf resume to: {pdf_output_path}", file=sys.stderr)
                return None

            return pdf_bytes

        finally:
            if not html_output_path:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
