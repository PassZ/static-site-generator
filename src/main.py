import os
import shutil
import sys
from textnode import TextType, TextNode, markdown_to_html_node, extract_title


def copy_static_files(source_dir, dest_dir):
    """
    Recursively copy all contents from source directory to destination directory.
    First deletes all contents of destination directory to ensure clean copy.
    
    Args:
        source_dir: Source directory path
        dest_dir: Destination directory path
    """
    # Check if source directory exists
    if not os.path.exists(source_dir):
        print(f"Error: Source directory '{source_dir}' does not exist")
        return
    
    # Delete destination directory if it exists
    if os.path.exists(dest_dir):
        print(f"Deleting existing destination directory: {dest_dir}")
        shutil.rmtree(dest_dir)
    
    # Create destination directory
    print(f"Creating destination directory: {dest_dir}")
    os.mkdir(dest_dir)
    
    # Copy all files and directories recursively
    copy_recursive(source_dir, dest_dir)


def copy_recursive(source_path, dest_path):
    """
    Recursively copy files and directories from source to destination.
    
    Args:
        source_path: Current source path
        dest_path: Current destination path
    """
    # Get list of items in source directory
    items = os.listdir(source_path)
    
    for item in items:
        source_item_path = os.path.join(source_path, item)
        dest_item_path = os.path.join(dest_path, item)
        
        if os.path.isfile(source_item_path):
            # Copy file
            print(f"Copying file: {source_item_path} -> {dest_item_path}")
            shutil.copy(source_item_path, dest_item_path)
        elif os.path.isdir(source_item_path):
            # Create directory and copy contents recursively
            print(f"Creating directory: {dest_item_path}")
            os.mkdir(dest_item_path)
            copy_recursive(source_item_path, dest_item_path)


def generate_page(from_path, template_path, dest_path, basepath="/"):
    """
    Generate an HTML page from a markdown file using a template.
    
    Args:
        from_path: Path to the markdown file
        template_path: Path to the HTML template file
        dest_path: Path where the generated HTML file should be saved
        basepath: Base path for the site (default: "/")
    """
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    
    # Read the markdown file
    with open(from_path, 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # Read the template file
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
    
    # Convert markdown to HTML
    html_node = markdown_to_html_node(markdown_content)
    html_content = html_node.to_html()
    
    # Extract title from markdown
    title = extract_title(markdown_content)
    
    # Replace placeholders in template
    final_html = template_content.replace("{{ Title }}", title)
    final_html = final_html.replace("{{ Content }}", html_content)
    
    # Replace href="/ and src="/ with basepath
    final_html = final_html.replace('href="/', f'href="{basepath}')
    final_html = final_html.replace('src="/', f'src="{basepath}')
    
    # Create destination directory if it doesn't exist
    dest_dir = os.path.dirname(dest_path)
    if dest_dir and not os.path.exists(dest_dir):
        os.makedirs(dest_dir)
    
    # Write the final HTML file
    with open(dest_path, 'w', encoding='utf-8') as f:
        f.write(final_html)


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath="/"):
    """
    Recursively crawl the content directory and generate HTML pages for all markdown files.
    
    Args:
        dir_path_content: Path to the content directory
        template_path: Path to the HTML template file
        dest_dir_path: Path to the destination directory (public)
        basepath: Base path for the site (default: "/")
    """
    # Check if content directory exists
    if not os.path.exists(dir_path_content):
        print(f"Error: Content directory '{dir_path_content}' does not exist")
        return
    
    # Get all items in the content directory
    items = os.listdir(dir_path_content)
    
    for item in items:
        content_item_path = os.path.join(dir_path_content, item)
        
        if os.path.isfile(content_item_path):
            # Check if it's a markdown file
            if item.endswith('.md'):
                # Generate destination path by replacing .md with .html
                # and maintaining the same directory structure relative to content
                relative_path = os.path.relpath(content_item_path, "content")
                dest_relative_path = relative_path.replace('.md', '.html')
                dest_path = os.path.join(dest_dir_path, dest_relative_path)
                
                # Generate the page
                generate_page(content_item_path, template_path, dest_path, basepath)
        
        elif os.path.isdir(content_item_path):
            # Recursively process subdirectories
            generate_pages_recursive(content_item_path, template_path, dest_dir_path, basepath)


def main():
    print("Starting static site generation...")
    
    # Get basepath from CLI arguments, default to "/"
    basepath = "/"
    if len(sys.argv) > 1:
        basepath = sys.argv[1]
    
    print(f"Using basepath: {basepath}")
    
    # Define paths
    static_dir = "static"
    public_dir = "docs"
    content_dir = "content"
    template_path = "template.html"
    
    # Delete anything in the docs directory
    if os.path.exists(public_dir):
        print(f"Deleting existing {public_dir} directory...")
        shutil.rmtree(public_dir)
    
    # Copy all static files from static to docs
    print("Copying static files...")
    copy_static_files(static_dir, public_dir)
    
    # Generate pages for all markdown files in content directory
    print("Generating HTML pages...")
    generate_pages_recursive(content_dir, template_path, public_dir, basepath)
    
    print("Static site generation completed!")
    print(f"Site generated in {public_dir} directory")


if __name__ == "__main__":
    main()
