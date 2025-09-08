import re
from enum import Enum
from htmlnode import LeafNode, ParentNode


class TextType(Enum):
    TEXT = 1
    BOLD = 2
    ITALIC = 3
    CODE = 4
    LINK = 5
    IMAGE = 6


class BlockType(Enum):
    PARAGRAPH = 1
    HEADING = 2
    CODE = 3
    QUOTE = 4
    UNORDERED_LIST = 5
    ORDERED_LIST = 6


class TextNode:
    def __init__(self, text, text_type, url=None):
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self, other):
        return (
            self.text == other.text
            and self.text_type == other.text_type
            and self.url == other.url
        )

    def __repr__(self):
        return f"TextNode({self.text}, {self.text_type}, {self.url})"


def split_nodes_delimiter(old_nodes, delimiter, text_type):
    """
    Split text nodes based on a delimiter and convert matching text to specified text type.
    
    Args:
        old_nodes: List of TextNode objects
        delimiter: String delimiter to split on (e.g., "`", "**", "_")
        text_type: TextType enum value for the matched text
    
    Returns:
        List of TextNode objects with split text
    """
    new_nodes = []
    
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            # If it's not a text node, keep it as is
            new_nodes.append(node)
            continue
            
        # Split the text by delimiter
        parts = node.text.split(delimiter)
        
        # If there's an odd number of parts, it means there are unmatched delimiters
        if len(parts) % 2 == 0:
            raise ValueError(f"Invalid markdown: unmatched delimiter '{delimiter}'")
        
        # Process the parts
        for i, part in enumerate(parts):
            if part == "":
                continue
                
            if i % 2 == 0:
                # Even indices are regular text
                new_nodes.append(TextNode(part, TextType.TEXT))
            else:
                # Odd indices are the delimited text
                new_nodes.append(TextNode(part, text_type))
    
    return new_nodes


def extract_markdown_images(text):
    """
    Extract markdown images from text and return list of tuples (alt_text, url).
    
    Args:
        text: Raw markdown text
    
    Returns:
        List of tuples containing (alt_text, url) for each markdown image
    """
    pattern = r"!\[(.*?)\]\((.*?)\)"
    matches = re.findall(pattern, text)
    return matches


def extract_markdown_links(text):
    """
    Extract markdown links from text and return list of tuples (anchor_text, url).
    
    Args:
        text: Raw markdown text
    
    Returns:
        List of tuples containing (anchor_text, url) for each markdown link
    """
    pattern = r"(?<!!)\[(.*?)\]\((.*?)\)"
    matches = re.findall(pattern, text)
    return matches


def split_nodes_image(old_nodes):
    """
    Split text nodes that contain markdown images into separate nodes.
    
    Args:
        old_nodes: List of TextNode objects
    
    Returns:
        List of TextNode objects with images split into separate IMAGE type nodes
    """
    new_nodes = []
    
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            # If it's not a text node, keep it as is
            new_nodes.append(node)
            continue
            
        # Extract images from the text
        images = extract_markdown_images(node.text)
        
        if not images:
            # No images found, keep the original node
            new_nodes.append(node)
            continue
            
        # Split the text around images
        text = node.text
        current_pos = 0
        
        for alt_text, url in images:
            # Find the image pattern in the text
            image_pattern = f"![{alt_text}]({url})"
            image_start = text.find(image_pattern, current_pos)
            
            if image_start == -1:
                continue
                
            # Add text before the image
            if image_start > current_pos:
                before_text = text[current_pos:image_start]
                if before_text:
                    new_nodes.append(TextNode(before_text, TextType.TEXT))
            
            # Add the image node
            new_nodes.append(TextNode(alt_text, TextType.IMAGE, url))
            
            # Update position to after the image
            current_pos = image_start + len(image_pattern)
        
        # Add any remaining text after the last image
        if current_pos < len(text):
            remaining_text = text[current_pos:]
            if remaining_text:
                new_nodes.append(TextNode(remaining_text, TextType.TEXT))
    
    return new_nodes


def split_nodes_link(old_nodes):
    """
    Split text nodes that contain markdown links into separate nodes.
    
    Args:
        old_nodes: List of TextNode objects
    
    Returns:
        List of TextNode objects with links split into separate LINK type nodes
    """
    new_nodes = []
    
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            # If it's not a text node, keep it as is
            new_nodes.append(node)
            continue
            
        # Extract links from the text
        links = extract_markdown_links(node.text)
        
        if not links:
            # No links found, keep the original node
            new_nodes.append(node)
            continue
            
        # Split the text around links
        text = node.text
        current_pos = 0
        
        for anchor_text, url in links:
            # Find the link pattern in the text
            link_pattern = f"[{anchor_text}]({url})"
            link_start = text.find(link_pattern, current_pos)
            
            if link_start == -1:
                continue
                
            # Add text before the link
            if link_start > current_pos:
                before_text = text[current_pos:link_start]
                if before_text:
                    new_nodes.append(TextNode(before_text, TextType.TEXT))
            
            # Add the link node
            new_nodes.append(TextNode(anchor_text, TextType.LINK, url))
            
            # Update position to after the link
            current_pos = link_start + len(link_pattern)
        
        # Add any remaining text after the last link
        if current_pos < len(text):
            remaining_text = text[current_pos:]
            if remaining_text:
                new_nodes.append(TextNode(remaining_text, TextType.TEXT))
    
    return new_nodes


def text_to_textnodes(text):
    """
    Convert markdown text to a list of TextNode objects.
    
    Processes the text through multiple splitting functions to handle:
    - Bold text (**)
    - Italic text (_)
    - Code blocks (`)
    - Images (![alt](url))
    - Links ([text](url))
    
    Args:
        text: Raw markdown text
    
    Returns:
        List of TextNode objects representing the parsed markdown
    """
    # Start with a single text node
    nodes = [TextNode(text, TextType.TEXT)]
    
    # Process images first (they have the most specific syntax)
    nodes = split_nodes_image(nodes)
    
    # Then process links
    nodes = split_nodes_link(nodes)
    
    # Process bold text (**)
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    
    # Process italic text (_)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    
    # Process code blocks (`)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    
    return nodes


def markdown_to_blocks(markdown):
    """
    Split a markdown document into individual blocks.
    
    Args:
        markdown: Raw markdown string representing a full document
    
    Returns:
        List of block strings with leading/trailing whitespace removed
    """
    # Split on double newlines to separate blocks
    blocks = markdown.split("\n\n")
    
    # Strip whitespace from each block and filter out empty blocks
    cleaned_blocks = []
    for block in blocks:
        stripped_block = block.strip()
        if stripped_block:  # Only add non-empty blocks
            cleaned_blocks.append(stripped_block)
    
    return cleaned_blocks


def block_to_block_type(block):
    """
    Determine the type of a markdown block.
    
    Args:
        block: A single block of markdown text (already stripped of leading/trailing whitespace)
    
    Returns:
        BlockType enum representing the type of block
    """
    lines = block.split('\n')
    
    # Check for headings (1-6 # characters followed by space)
    if re.match(r'^#{1,6} ', block):
        return BlockType.HEADING
    
    # Check for code blocks (starts and ends with 3 backticks)
    if block.startswith('```') and block.endswith('```') and len(block) >= 6:
        return BlockType.CODE
    
    # Check for quote blocks (every line starts with >)
    if all(line.startswith('>') for line in lines):
        return BlockType.QUOTE
    
    # Check for unordered list blocks (every line starts with - followed by space)
    if all(re.match(r'^- ', line) for line in lines):
        return BlockType.UNORDERED_LIST
    
    # Check for ordered list blocks (every line starts with number. followed by space)
    if all(re.match(r'^\d+\. ', line) for line in lines):
        # Verify that numbers start at 1 and increment by 1
        numbers = []
        for line in lines:
            match = re.match(r'^(\d+)\. ', line)
            if match:
                numbers.append(int(match.group(1)))
        
        # Check if numbers start at 1 and increment by 1
        if numbers == list(range(1, len(numbers) + 1)):
            return BlockType.ORDERED_LIST
    
    # If none of the above conditions are met, it's a paragraph
    return BlockType.PARAGRAPH


def text_to_children(text):
    """
    Convert text with inline markdown to a list of HTMLNode children.
    
    Args:
        text: Text that may contain inline markdown
    
    Returns:
        List of HTMLNode objects representing the inline markdown
    """
    # Replace newlines with spaces for proper paragraph formatting
    text = text.replace('\n', ' ')
    text_nodes = text_to_textnodes(text)
    html_nodes = []
    for text_node in text_nodes:
        html_nodes.append(text_node_to_html_node(text_node))
    return html_nodes


def block_to_html_node(block, block_type):
    """
    Convert a single markdown block to an HTMLNode.
    
    Args:
        block: The markdown block text
        block_type: The BlockType enum value
    
    Returns:
        HTMLNode representing the block
    """
    if block_type == BlockType.PARAGRAPH:
        return ParentNode("p", text_to_children(block))
    
    elif block_type == BlockType.HEADING:
        # Extract heading level from the number of # characters
        heading_level = len(block.split()[0])
        heading_text = block[heading_level + 1:]  # Remove # and space
        return ParentNode(f"h{heading_level}", text_to_children(heading_text))
    
    elif block_type == BlockType.CODE:
        # Code blocks should not have inline markdown parsing
        code_text = block[3:-3]  # Remove opening and closing ```
        # Remove leading newline if present
        if code_text.startswith('\n'):
            code_text = code_text[1:]
        return ParentNode("pre", [ParentNode("code", [LeafNode(None, code_text)])])
    
    elif block_type == BlockType.QUOTE:
        # Remove > from each line and join with newlines
        quote_lines = []
        for line in block.split('\n'):
            quote_lines.append(line[1:].lstrip())  # Remove > character and leading space
        quote_text = '\n'.join(quote_lines)
        # For quotes, preserve newlines by not using text_to_children
        text_nodes = text_to_textnodes(quote_text)
        html_nodes = []
        for text_node in text_nodes:
            html_nodes.append(text_node_to_html_node(text_node))
        return ParentNode("blockquote", html_nodes)
    
    elif block_type == BlockType.UNORDERED_LIST:
        # Create list items
        list_items = []
        for line in block.split('\n'):
            item_text = line[2:]  # Remove - and space
            list_items.append(ParentNode("li", text_to_children(item_text)))
        return ParentNode("ul", list_items)
    
    elif block_type == BlockType.ORDERED_LIST:
        # Create list items
        list_items = []
        for line in block.split('\n'):
            # Remove number. and space
            item_text = re.sub(r'^\d+\. ', '', line)
            list_items.append(ParentNode("li", text_to_children(item_text)))
        return ParentNode("ol", list_items)
    
    else:
        raise Exception(f"Unknown block type: {block_type}")


def markdown_to_html_node(markdown):
    """
    Convert a full markdown document to a single parent HTMLNode.
    
    Args:
        markdown: Raw markdown string representing a full document
    
    Returns:
        ParentNode containing all the converted blocks as children
    """
    blocks = markdown_to_blocks(markdown)
    html_nodes = []
    
    for block in blocks:
        block_type = block_to_block_type(block)
        html_node = block_to_html_node(block, block_type)
        html_nodes.append(html_node)
    
    return ParentNode("div", html_nodes)


def extract_title(markdown):
    """
    Extract the title from a markdown document.
    Looks for the first h1 header (line starting with a single #).
    
    Args:
        markdown: Raw markdown string
    
    Returns:
        String title with # and whitespace stripped
    
    Raises:
        ValueError: If no h1 header is found
    """
    lines = markdown.split('\n')
    
    for line in lines:
        stripped_line = line.strip()
        if stripped_line.startswith('# ') and not stripped_line.startswith('##'):
            # Found h1 header, return title without # and whitespace
            return stripped_line[1:].strip()
    
    # No h1 header found
    raise ValueError("No h1 header found in markdown")


def text_node_to_html_node(text_node):
    if text_node.text_type == TextType.TEXT:
        return LeafNode(tag=None, value=text_node.text)
    elif text_node.text_type == TextType.BOLD:
        return LeafNode(tag="b", value=text_node.text)
    elif text_node.text_type == TextType.ITALIC:
        return LeafNode(tag="i", value=text_node.text)
    elif text_node.text_type == TextType.CODE:
        return LeafNode(tag="code", value=text_node.text)
    elif text_node.text_type == TextType.LINK:
        return LeafNode(tag="a", value=text_node.text, props={"href": text_node.url})
    elif text_node.text_type == TextType.IMAGE:
        # Images are self-closing tags, so we create a special LeafNode with empty value
        return LeafNode(
            tag="img", value="", props={"src": text_node.url, "alt": text_node.text}
        )
    else:
        raise Exception(f"Unknown text type: {text_node.text_type}")
