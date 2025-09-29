# How to Create a New Talk

This guide explains how to create a new presentation using this repository's modular Beamer template system.

## Quick Start

**IMPORTANT: All operations must be performed from within the `talks/` directory!**

```bash
# 0. Navigate to the talks directory first!
cd talks/

# 1. Create new branch for your talk
git checkout -b venue-year  # e.g., cambridge-2025

# 2. Edit title page details
# Edit title_page.sty and replace placeholders:
# <+Short Title+> → Short version for footer
# <+Full Title+> → Complete presentation title  
# <+Subtitle+> → Presentation subtitle
# <+Date+> → Presentation date

# 3. Edit main presentation content
# ONLY edit toby_lovick.tex, NOT the .sty files!
# Replace the following placeholders in toby_lovick.tex:
# <+Section 1+>, <+Section 2+> → Your section titles
# <+Frame title+> → Your slide titles
# <+Content+> → Your slide content

# 4. Build presentation
latexmk -pdf toby_lovick.tex

# 5. Commit your changes
git add .
git commit -m "Add presentation for [venue] [year]"
```

## Critical Notes

- **Work Directory**: Always work from within the talks/ folder that contains `toby_lovick.tex` before performing any git operations
- **File Editing**: Edit `toby_lovick.tex` for content, NOT the `.sty` files
- **Style Files**: The `.sty` files contain template configurations and should not be modified for individual talks

## File Structure

```
talks/
├── toby_lovick.tex           # Main presentation template
├── title_page.sty            # Title page configuration
├── toby_lovick_beamer.sty    # Beamer theme and styling
├── toby_lovick.sty           # General packages and commands
├── matplotlibcolors.sty      # Color definitions
├── people/                   # Collaborator photos (.jpg files)
├── logos/                    # Institutional logos (.pdf/.png files)
└── .gitignore               # Build artifacts exclusion
```

## Template Placeholders

### In `title_page.sty`:
- `<+Short Title+>` → Brief title for footer (e.g., "GPU Nested Sampling")
- `<+Full Title+>` → Complete presentation title
- `<+Subtitle+>` → Presentation subtitle (optional)
- `<+Date+>` → Presentation date

### In `toby_lovick.tex`:
- `<+Section 1+>`, `<+Section 2+>` → Your section names
- `<+Frame title+>` → Individual slide titles
- `<+Content+>` → Slide content (text, equations, figures, etc.)

## Common LaTeX Elements

### Colors
Use matplotlib-compatible colors for consistency with plots:
```latex
\bluetext{important text}    % C0 blue
\redtext{alert text}         % C3 red  
\greentext{success text}     % C2 green
\C[4]{purple text}           % C4 purple
```

### Links and Citations
```latex
\arxiv{2301.12345}           % arXiv links
\doi{10.1093/mnras/stab123}  % DOI links
\github{username/repo}        % GitHub links
\email{person@university.edu} % Email links
\tthref{website.com}         % Website links
```

### Adding Collaborator Photos
```latex
\student{photo_filename.jpg}{Person Name}{Institution}
```

### Blocks and Alerts
```latex
\begin{block}{Block Title}
    Standard information block
\end{block}

\begin{alertblock}{Important}
    Alert/warning block in red
\end{alertblock}

\begin{exampleblock}{Example}
    Example block in green
\end{exampleblock}
```

## Building Presentations

### Recommended (handles multiple passes automatically):
```bash
latexmk -pdf toby_lovick.tex
```

### Manual (run twice for proper references):
```bash
pdflatex toby_lovick.tex
pdflatex toby_lovick.tex
```

### Clean build files:
```bash
latexmk -C toby_lovick.tex
```

## Branch Workflow

Each presentation should have its own branch:

1. **Main branch**: Contains template and shared assets
2. **Talk branches**: Named as `venue-year` (e.g., `oxford-2025`, `conference-2025`)
3. **Per-talk customization**: Edit placeholders for each specific presentation

## Tips

- Keep the main branch clean with just the template
- Use descriptive branch names: `venue-year` or `conference-year`
- Commit frequently while developing your talk
- Test build early and often with `latexmk -pdf toby_lovick.tex`
- Use `git status` to see which files you've modified
- The PDF output is gitignored, so won't be tracked in version control

## Example Workflow

```bash
# Create talk for Cambridge seminar
git checkout -b cambridge-seminar-2025

# Edit title_page.sty
sed -i 's/<+Short Title+>/Bayesian Methods/g' title_page.sty
sed -i 's/<+Full Title+>/Advanced Bayesian Methods in Cosmology/g' title_page.sty
sed -i 's/<+Subtitle+>/A GPU-Accelerated Approach/g' title_page.sty
sed -i 's/<+Date+>/March 15, 2025/g' title_page.sty

# Edit content in toby_lovick.tex (replace placeholders with actual content)

# Build and test
latexmk -pdf toby_lovick.tex

# Commit
git add .
git commit -m "Add Cambridge seminar presentation March 2025"
```

## Troubleshooting

- **Build fails**: Check LaTeX log files for missing packages or syntax errors
- **Missing photos**: Ensure `.jpg` files exist in `people/` directory
- **Color issues**: Make sure `matplotlibcolors.sty` is loaded
- **Fonts look wrong**: Try installing `lmodern` LaTeX package
- **References broken**: Run `pdflatex` twice or use `latexmk`
