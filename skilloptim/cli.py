#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Copyright (c) 2025 mizma <omoikane@path-works.net>
# All rights reserved.

"""Main CLI Setup and Entrypoint."""

from __future__ import absolute_import, division, print_function

# Import the main click library
import click
# Import the sub-command implementations
from .skilloptim import skilloptim
# Import the version information
from skilloptim.version import __version__

CONTEXT_SETTINGS = dict(help_option_names=['-h', '--help'])
@click.group(context_settings=CONTEXT_SETTINGS)
@click.version_option(version=__version__)
def cli():
    """cli tool: Skill Optimization simulator cli tool."""
    pass

@cli.command()
@click.argument('ARG')
@click.option(
    '--flag', '-f', is_flag=True,
    help='some flag option'
    )
@click.option(
    '--config', '-c', default="./skilloptim.yml",
    type=click.Path(exists=False, dir_okay=False, writable=True, resolve_path=True),
    metavar='<cfg>',
    help='Configuration File (default: skilloptim.yml)'
    )
@click.option(
    '--fmt', '-f', default="defaultvalue", type=str,
    metavar='<fmt>',
    help='string option'
    )
@click.option(
    '--verbose', '-v', is_flag=True,
    help='output in verbose mode'
    )
def subcmd1(**kwargs):
    """sample subcmd"""
    skilloptim.cmd(kwargs)
    pass

@cli.command()
@click.argument('ARG')
@click.option(
    '--message', '-m', multiple=True,
    help='some flag option'
    )
@click.option(
    '--config', '-c', default="./skilloptim.yml",
    type=click.Path(exists=False, dir_okay=False, writable=True, resolve_path=True),
    metavar='<cfg>',
    help='Configuration File (default: skilloptim.yml)'
    )
@click.option(
    '--choice', '-c', type=click.Choice(['choice1', 'choice2']),
    help='choice option'
    )
@click.option(
    '--verbose', '-v', count=True,
    help='output in verbose mode'
    )
def subcmd2(**kwargs):
    """sample subcmd"""
    #skilloptim.cmd2(kwargs)
    print(kwargs)
    pass

# Entry point
def main():
    """Main script."""
    cli()

if __name__ == '__main__':
    main()
