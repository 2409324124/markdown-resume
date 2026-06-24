# Markdown Resume Generator

Convert Markdown resumes to self-contained HTML and PDF files.

This fork is a Python 3 rewrite of the original PHP-based
`there4/markdown-resume`.

## Features

- Multiple templates: `modern`, `blockish`, `unstyled`, `readable`, `swissen`, `roboto`
- HTML generation with Python-Markdown, Jinja2, and inline compiled CSS
- PDF generation with WeasyPrint
- Chinese and English sample resumes
- Single-file HTML output with embedded styles

## Local Usage

Install the Python dependencies in your preferred environment:

```bash
python3 -m pip install -r requirements.txt
```

Generate HTML:

```bash
python3 md2resume html -t modern examples/source/sample.md examples/output/
```

Generate PDF:

```bash
python3 md2resume pdf -t blockish examples/source/sample.md examples/output/
```

List templates:

```bash
python3 md2resume templates
```

Show help:

```bash
python3 md2resume --help
```

## Docker

Build the image:

```bash
docker compose build
```

Run a command:

```bash
docker compose run --rm app html -t modern examples/source/sample.md examples/output/
```

## CLI

```text
Usage: md2resume [OPTIONS] COMMAND [ARGS]...

Commands:
  html       Generate HTML resume from Markdown SOURCE.
  pdf        Generate PDF resume from Markdown SOURCE.
  templates  List available templates.
  version    Show version.
```

## Output Paths

The destination argument can be either a file path or a directory path. Existing
directories and paths without a suffix are treated as directories:

```bash
python3 md2resume html examples/source/sample.md output/
python3 md2resume pdf examples/source/sample.md output/resume.pdf
```

For PDF generation, `--keephtml` writes the intermediate HTML beside the PDF:

```bash
python3 md2resume pdf --keephtml examples/source/sample.md output/resume.pdf
```

## Development

Run the Python regression tests:

```bash
python3 -m pytest
```

The active entry point is `md2resume` / `bin/md2resume`.
