# Static Site Generator

A Python-based static site generator that converts Markdown files into a fully functional website with recursive page generation, configurable base paths, and GitHub Pages deployment support.

## 🚀 Features

- **Recursive Markdown Processing**: Automatically discovers and converts all `.md` files in nested directories
- **Template-Based Generation**: Uses HTML templates for consistent page structure
- **Configurable Base Paths**: Supports different base URLs for local development vs. production deployment
- **Static Asset Management**: Copies CSS, images, and other static files to the output directory
- **GitHub Pages Ready**: Built-in support for GitHub Pages deployment with proper URL handling
- **Clean Architecture**: Modular design with separate concerns for parsing, generation, and file management

## 🏗️ Architecture

The project consists of several key components:

- **`src/main.py`**: Main entry point with CLI argument support
- **`src/textnode.py`**: Markdown parsing and HTML node generation
- **`src/htmlnode.py`**: HTML node structure and rendering
- **`template.html`**: Base HTML template for all generated pages
- **`build.sh`**: Production build script for GitHub Pages deployment

## 📁 Project Structure

```
static-site-generator/
├── content/                 # Source Markdown files
│   ├── index.md            # Homepage
│   ├── blog/               # Blog posts
│   │   ├── glorfindel/
│   │   ├── majesty/
│   │   └── tom/
│   └── contact/             # Contact page
├── static/                 # Static assets
│   ├── images/             # Image files
│   └── index.css           # Stylesheet
├── docs/                   # Generated site (GitHub Pages)
├── src/                    # Python source code
│   ├── main.py             # Main generator logic
│   ├── textnode.py         # Markdown parsing
│   └── htmlnode.py         # HTML generation
├── template.html           # HTML template
├── build.sh               # Production build script
└── test.sh                # Test runner
```

## 🛠️ Usage

### Local Development

```bash
# Generate site for local testing (uses "/" as base path)
python3 src/main.py

# Serve locally
cd docs && python3 -m http.server 8888
```

### Production Deployment

```bash
# Build for GitHub Pages deployment
./build.sh

# The build script automatically uses "/static-site-generator/" as base path
# and generates the site in the docs/ directory
```

## 🧪 Testing

The project includes comprehensive unit tests covering:

- Markdown parsing and HTML conversion
- Text node processing and rendering
- HTML node structure and attributes
- Template processing and placeholder replacement

```bash
# Run all tests
python3 -m unittest discover -s src
```

## 🌐 Live Demo

The generated site is live at: [https://PassZ.github.io/static-site-generator/](https://PassZ.github.io/static-site-generator/)

## 🔧 Technical Implementation

### Markdown Processing
- Custom markdown parser that handles headers, lists, links, images, code blocks, and inline formatting
- Converts markdown syntax to HTML nodes with proper nesting and attributes
- Supports both inline and block-level elements

### Template System
- Uses placeholder replacement (`{{ Title }}`, `{{ Content }}`)
- Automatically extracts page titles from markdown headers
- Handles base path configuration for different deployment environments

### File Management
- Recursive directory traversal for content discovery
- Maintains directory structure in output
- Handles static asset copying with proper path preservation

## 🚀 Deployment

This project is configured for automatic deployment to GitHub Pages:

1. **Build Process**: The `build.sh` script generates the site with the correct base path
2. **Output Directory**: Files are generated in the `docs/` directory
3. **GitHub Pages**: Configured to serve from the `docs/` directory on the main branch
4. **URL Handling**: All internal links and asset paths are properly configured for the GitHub Pages URL structure

## 🎯 Key Achievements

- **Modular Design**: Clean separation of concerns with dedicated modules for parsing, generation, and file management
- **Scalable Architecture**: Recursive processing allows for unlimited nested content structure
- **Production Ready**: Full support for different deployment environments with configurable base paths
- **Comprehensive Testing**: 190+ unit tests ensuring reliability and correctness
- **Professional Output**: Generates clean, semantic HTML with proper structure and accessibility

## 📝 Sample Content

The repository includes sample blog content about J.R.R. Tolkien's Middle-earth, demonstrating:

- Multi-page site structure
- Nested directory organization
- Image handling and linking
- Cross-page navigation
- Rich markdown formatting

This project showcases proficiency in Python development, web technologies, build automation, and deployment practices suitable for modern web development workflows.