#!/usr/bin/env bash

set -euo pipefail

# Find the latest semantic version tag
latest_tag=$(
    git tag --list 'v[0-9]*.[0-9]*.[0-9]*' \
    --sort=-version:refname |
    head -n 1
)

# Initial version if no tag exists
if [[ -z "$latest_tag" ]]; then
    echo "v0.1.0"
    exit 0
fi

# Extract current version
version="${latest_tag#v}"

IFS='.' read -r major minor patch <<< "$version"

# Read commits since the latest tag
commits=$(git log "${latest_tag}..HEAD" --format='%s%n%b')

# Determine version increment
if echo "$commits" | grep -Eq 'BREAKING CHANGE:|^[a-zA-Z]+(\([^)]+\))?!:'; then
    major=$((major + 1))
    minor=0
    patch=0

elif echo "$commits" | grep -Eq '^feat(\([^)]+\))?:'; then
    minor=$((minor + 1))
    patch=0

elif echo "$commits" | grep -Eq '^fix(\([^)]+\))?:'; then
    patch=$((patch + 1))

else
    # No release needed
    echo ""
    exit 0
fi

echo "v${major}.${minor}.${patch}"