#!/bin/bash

# Quick Compile Script - Uses explicit paths for TeX Live 2025 basic

echo "Quick LaTeX Compilation for TeX Live 2025 basic"
echo ""

# Set explicit path to pdflatex
PDFLATEX="/usr/local/texlive/2025basic/bin/universal-darwin/pdflatex"
BIBTEX="/usr/local/texlive/2025basic/bin/universal-darwin/bibtex"

# Check if it exists
if [ ! -f "$PDFLATEX" ]; then
    echo "Error: pdflatex not found at $PDFLATEX"
    echo "Trying alternate location..."
    PDFLATEX="/Library/TeX/texbin/pdflatex"
    BIBTEX="/Library/TeX/texbin/bibtex"
fi

if [ ! -f "$PDFLATEX" ]; then
    echo "Error: Cannot find pdflatex. Please check your TeX installation."
    exit 1
fi

echo "Using: $PDFLATEX"
echo ""

# Compile
echo "Step 1: First compilation..."
$PDFLATEX -interaction=nonstopmode main.tex

echo ""
echo "Step 2: Bibliography..."
$BIBTEX main 2>&1 | grep -v "Warning"

echo ""
echo "Step 3: Second compilation..."
$PDFLATEX -interaction=nonstopmode main.tex > /dev/null

echo ""
echo "Step 4: Final compilation..."
$PDFLATEX -interaction=nonstopmode main.tex > /dev/null

echo ""
if [ -f "main.pdf" ]; then
    echo "✓ SUCCESS! PDF created: main.pdf"
    echo ""
    echo "File size: $(ls -lh main.pdf | awk '{print $5}')"
else
    echo "✗ ERROR: PDF not created. Check output above for errors."
fi
