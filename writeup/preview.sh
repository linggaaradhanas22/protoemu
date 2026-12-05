#!/bin/sh
# Render the write-up to PNG pages for a quick visual check.
#   docker run --rm -v "$PWD/writeup:/w" -w /w debian:bookworm-slim sh /w/preview.sh
set -eu

apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends poppler-utils
pdftoppm -r 110 -png protoemu-writeup.pdf page
