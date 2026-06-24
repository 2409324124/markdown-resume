from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_dockerfile_uses_python_cli_entrypoint():
    dockerfile = (PROJECT_ROOT / "Dockerfile").read_text(encoding="utf-8")

    assert "FROM python:" in dockerfile
    assert 'ENTRYPOINT ["md2resume"]' in dockerfile
    assert 'CMD ["--help"]' in dockerfile
    assert "XDG_CACHE_HOME=/tmp/.cache" in dockerfile
    assert "composer" not in dockerfile.lower()
    assert "wkhtmltopdf" not in dockerfile.lower()


def test_compose_runs_the_cli_image():
    compose = (PROJECT_ROOT / "docker-compose.yml").read_text(encoding="utf-8")

    assert "image: markdown-resume:local" in compose
    assert "entrypoint:" not in compose
    assert ".:/resume" in compose


def test_readme_documents_docker_html_and_pdf_commands():
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")

    assert "docker compose build" in readme
    assert "docker compose run --rm app html" in readme
    assert "docker compose run --rm app pdf" in readme
