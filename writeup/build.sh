#!/bin/sh
# Build the write-up inside a Debian container.
# Run from the repository root:
#   docker run --rm -v "$PWD/writeup:/w" -w /w debian:bookworm-slim sh /w/build.sh
set -eu

apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
    texlive-latex-recommended \
    texlive-pictures \
    texlive-fonts-recommended \
    texlive-latex-extra \
    latexmk \
    lmodern

exec latexmk -pdf -interaction=nonstopmode -halt-on-error protoemu-writeup.tex
