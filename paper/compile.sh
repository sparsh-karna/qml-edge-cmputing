#!/bin/bash

# LaTeX Compilation Script for Quantum Load Balancing Paper
# This script compiles the paper with proper bibliography handling

echo "================================================"
echo "Compiling: Quantum Load Balancing Paper"
echo "================================================"
echo ""

# Find pdflatex (check common locations)
PDFLATEX=""
if command -v pdflatex &> /dev/null; then
    PDFLATEX="pdflatex"
elif [ -f "/usr/local/texlive/2025basic/bin/universal-darwin/pdflatex" ]; then
    PDFLATEX="/usr/local/texlive/2025basic/bin/universal-darwin/pdflatex"
elif [ -f "/Library/TeX/texbin/pdflatex" ]; then
    PDFLATEX="/Library/TeX/texbin/pdflatex"
else
    echo "Error: pdflatex not found. Please install a LaTeX distribution."
    echo ""
    echo "macOS:   brew install --cask mactex"
    echo "Ubuntu:  sudo apt-get install texlive-full"
    echo "Windows: Install MiKTeX from https://miktex.org/"
    exit 1
fi

echo "Using pdflatex: $PDFLATEX"
echo ""

# Set the main file
MAIN_FILE="main"

echo "Step 1/4: First pdflatex compilation..."
$PDFLATEX -interaction=nonstopmode "${MAIN_FILE}.tex" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Error in first pdflatex compilation. Running with output..."
    $PDFLATEX -interaction=nonstopmode "${MAIN_FILE}.tex"
    exit 1
fi
echo "✓ First compilation complete"

echo ""
echo "Step 2/4: Running bibtex..."
bibtex "${MAIN_FILE}" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Warning: bibtex had issues (this is often OK)"
fi
echo "✓ Bibliography processed"

echo ""
echo "Step 3/4: Second pdflatex compilation..."
$PDFLATEX -interaction=nonstopmode "${MAIN_FILE}.tex" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Error in second pdflatex compilation. Running with output..."
    $PDFLATEX -interaction=nonstopmode "${MAIN_FILE}.tex"
    exit 1
fi
echo "✓ Second compilation complete"

echo ""
echo "Step 4/4: Final pdflatex compilation..."
$PDFLATEX -interaction=nonstopmode "${MAIN_FILE}.tex" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Error in final pdflatex compilation. Running with output..."
    $PDFLATEX -interaction=nonstopmode "${MAIN_FILE}.tex"
    exit 1
fi
echo "✓ Final compilation complete"

echo ""
echo "================================================"
echo "SUCCESS: Paper compiled successfully!"
echo "================================================"
echo ""
echo "Output file: ${MAIN_FILE}.pdf"
echo ""

# Clean up auxiliary files (optional)
read -p "Clean up auxiliary files? (y/n) " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    rm -f *.aux *.log *.out *.toc *.bbl *.blg *.synctex.gz
    echo "✓ Auxiliary files cleaned"
fi

echo ""
echo "To view the paper:"
echo "  macOS:   open ${MAIN_FILE}.pdf"
echo "  Linux:   xdg-open ${MAIN_FILE}.pdf"
echo "  Windows: start ${MAIN_FILE}.pdf"
echo ""
