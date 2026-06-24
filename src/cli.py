"""CLI interface for markdown-resume."""

import sys
from pathlib import Path

import click

from .generator import ResumeGenerator


@click.group()
@click.pass_context
def cli(ctx):
    ctx.ensure_object(dict)
    ctx.obj['gen'] = ResumeGenerator()


@cli.command()
@click.pass_context
@click.argument('source', type=click.Path(exists=True))
@click.argument('destination', type=click.Path(), required=False)
@click.option('--template', '-t', default='modern', help='Template name')
@click.option('--refresh', '-r', is_flag=True, help='Enable auto-refresh meta tag')
@click.option('--refresh-rate', default=2, help='Refresh interval in seconds')
def html(ctx, source, destination, template, refresh, refresh_rate):
    """Generate HTML resume from Markdown SOURCE.

    DESTINATION is the output file or directory. Defaults to current directory.
    """
    gen: ResumeGenerator = ctx.obj['gen']
    md_path = Path(source).resolve()
    out = Path(destination).resolve() if destination else Path.cwd()
    try:
        gen.generate_html(
            md_path=md_path,
            template_name=template,
            output_path=out,
            refresh=refresh,
            refresh_rate=refresh_rate,
        )
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.pass_context
@click.argument('source', type=click.Path(exists=True))
@click.argument('destination', type=click.Path(), required=False)
@click.option('--template', '-t', default='modern', help='Template name')
@click.option('--htmlonly', is_flag=True, help='Generate HTML only, no PDF')
@click.option('--keephtml', is_flag=True, help='Keep intermediate HTML file')
def pdf(ctx, source, destination, template, htmlonly, keephtml):
    """Generate PDF resume from Markdown SOURCE.

    DESTINATION is the output file or directory. Defaults to current directory.
    """
    gen: ResumeGenerator = ctx.obj['gen']
    md_path = Path(source).resolve()
    out = Path(destination).resolve() if destination else Path.cwd()
    try:
        gen.generate_pdf(
            md_path=md_path,
            template_name=template,
            output_path=out,
            html_only=htmlonly,
            keep_html=keephtml,
        )
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.pass_context
def templates(ctx):
    """List available templates."""
    gen: ResumeGenerator = ctx.obj['gen']
    for t in gen.list_templates():
        click.echo(t)


@cli.command()
def version():
    """Show version."""
    click.echo("md2resume v2.0.0")
