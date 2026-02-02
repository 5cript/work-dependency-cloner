#!/usr/bin/env python3
"""
dependency-cloner.py

Simple CLI to collect Git dependency URLs from the work_dependencies.json
and clone them into a target directory.
"""

import json
import sys
import argparse
from pathlib import Path
from typing import List
import git as GitPython

class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Clone Git dependencies specified in a JSON file."
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="Path to the JSON file containing dependency URLs.",
    )
    parser.add_argument(
        "--target",
        type=Path,
        help="Directory where the dependencies will be cloned.",
    )
    parser.add_argument(
        "--update",
        default=False,
        action='store_true',
        help="Update existing repositories if they already exist in the target directory.",
    )
    return parser.parse_args()

def validate_args(args: argparse.Namespace) -> int:
    if not args.config.is_file():
        print(f"Error: {args.config} is not a valid file.")
        return 1
    #if target dir is not supplied fail
    if not args.target:
        print("Error: Target directory not supplied.")
        return 1
    if args.target.is_file():
        print(f"Error: {args.target} is a file, expected a directory.")
        return 1
    if not args.target.exists():
        args.target.mkdir(parents=True)
    # if dir still not exists fail:
    if not args.target.exists():
        print(f"Error: Could not create target directory {args.target}.")
        return 1
    return 0

def parse_work_dependencies(config_file: Path):
    with open(config_file, 'r') as f:
        data = json.load(f)
    if 'sources' not in data:
        raise ValueError("Invalid work_dependencies.json format: 'sources' key not found.")
    return data['sources']

def is_ancestor(repo: GitPython.Repo, rev: str, branch: str) -> bool:
    """Check if rev is an ancestor of branch in the given repository."""
    try:
        merge_base = repo.git.merge_base(rev, branch)
        return merge_base == rev
    except GitPython.GitCommandError as e:
        print(f"Git command error: {e}")
        return False

def is_ahead(repo: GitPython.Repo, rev: str) -> int:
    """Check if the current HEAD is ahead of the given rev."""
    try:
        ahead_count = repo.git.rev_list('--count', f'{rev}..HEAD')
        return int(ahead_count)
    except GitPython.GitCommandError as e:
        print(f"Git command error: {e}")
        return False

def is_outdated(repo: GitPython.Repo, rev: str, name: str) -> bool:
    current_rev = repo.head.commit.hexsha
    return current_rev != rev

def checkout_dependencies(sources: List[dict], target: Path, update: bool):
    for source in sources:
        url = source.get("url")
        rev = source.get("rev")
        # for validation if the rev is on the branch
        branch = source.get("branch")
        name = source.get("name")

        if not url:
            raise ValueError("Source entry missing 'url' field.")
        if not rev:
            raise ValueError("Source entry missing 'rev' field.")
        if not name:
            raise ValueError("Source entry missing 'name' field.")

        repo_path = target / name
        repo = GitPython.Repo(repo_path)
        if repo_path.exists():
            if update:
                print(f"Updating existing repository {name}...")
                repo.remotes.origin.fetch()
                repo.git.checkout(rev)
            else:
                ahead_by = is_ahead(repo, rev)
                if ahead_by > 0:
                    print(f"{bcolors.WARNING}{name}{bcolors.ENDC} is ahead of revision {rev} by {ahead_by} commits.")
                elif is_outdated(repo, rev, name):
                    actual_rev = GitPython.Repo(repo_path).head.commit.hexsha
                    print(f"{bcolors.FAIL}{name}{bcolors.ENDC} is outdated! (not at revision {rev}, but instead at {actual_rev}).")
                else:
                    print(f"{bcolors.OKGREEN}{name}{bcolors.ENDC} is up to date.")
        else:
            print(f"Cloning repository {name} from {url}...")
            repo = GitPython.Repo.clone_from(url, repo_path)
            repo.git.checkout(rev)
            if branch and not is_ancestor(repo, rev, branch):
                raise ValueError(f"Revision {rev} is not on branch {branch} for repository {name}.")

def main():
    args = parse_arguments()
    if validate_args(args) != 0:
        print("Argument validation failed.")
        return 1
    try:
        sources = parse_work_dependencies(args.config)
    except ValueError as e:
        print(f"Error parsing dependencies file: {e}")
        return 1
    checkout_dependencies(sources, args.target, args.update)
    return 0

if __name__ == "__main__":
    sys.exit(main())