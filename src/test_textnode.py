import unittest

from textnode import TextNode, TextType, BlockType, split_nodes_delimiter, extract_markdown_images, extract_markdown_links, split_nodes_image, split_nodes_link, text_to_textnodes, markdown_to_blocks, block_to_block_type, markdown_to_html_node, extract_title


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD, None)
        node2 = TextNode("This is a text node", TextType.BOLD, None)
        self.assertEqual(node, node2)

    def test_ne(self):
        node = TextNode("This is a text node", TextType.BOLD, None)
        node2 = TextNode("This is a text node", TextType.ITALIC, None)
        self.assertNotEqual(node, node2)

    # test url property is None
    def test_url(self):
        node = TextNode("URL is None", TextType.LINK, None)
        self.assertIsNone(node.url)


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_split_code_delimiter(self):
        """Test splitting text with code delimiters (`)"""
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        
        expected = [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" word", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_split_bold_delimiter(self):
        """Test splitting text with bold delimiters (**)"""
        node = TextNode("This is **bold** text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_split_italic_delimiter(self):
        """Test splitting text with italic delimiters (_)"""
        node = TextNode("This is _italic_ text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_multiple_delimiters(self):
        """Test text with multiple delimiters of the same type"""
        node = TextNode("This has `code1` and `code2` blocks", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        
        expected = [
            TextNode("This has ", TextType.TEXT),
            TextNode("code1", TextType.CODE),
            TextNode(" and ", TextType.TEXT),
            TextNode("code2", TextType.CODE),
            TextNode(" blocks", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_no_delimiters(self):
        """Test text with no delimiters"""
        node = TextNode("This is plain text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        
        expected = [TextNode("This is plain text", TextType.TEXT)]
        self.assertEqual(new_nodes, expected)

    def test_delimiter_at_start(self):
        """Test delimiter at the beginning of text"""
        node = TextNode("`code` at start", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        
        expected = [
            TextNode("code", TextType.CODE),
            TextNode(" at start", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_delimiter_at_end(self):
        """Test delimiter at the end of text"""
        node = TextNode("text with `code`", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        
        expected = [
            TextNode("text with ", TextType.TEXT),
            TextNode("code", TextType.CODE),
        ]
        self.assertEqual(new_nodes, expected)

    def test_only_delimited_text(self):
        """Test text that is only delimited content"""
        node = TextNode("`code`", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        
        expected = [TextNode("code", TextType.CODE)]
        self.assertEqual(new_nodes, expected)

    def test_empty_strings_ignored(self):
        """Test that empty strings between delimiters are ignored"""
        node = TextNode("text``more text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        
        expected = [
            TextNode("text", TextType.TEXT),
            TextNode("more text", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_non_text_nodes_preserved(self):
        """Test that non-text nodes are preserved unchanged"""
        text_node = TextNode("This has `code`", TextType.TEXT)
        bold_node = TextNode("This is bold", TextType.BOLD)
        new_nodes = split_nodes_delimiter([text_node, bold_node], "`", TextType.CODE)
        
        expected = [
            TextNode("This has ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode("This is bold", TextType.BOLD),
        ]
        self.assertEqual(new_nodes, expected)

    def test_unmatched_delimiter_error(self):
        """Test that unmatched delimiters raise ValueError"""
        node = TextNode("This has `unmatched delimiter", TextType.TEXT)
        
        with self.assertRaises(ValueError) as context:
            split_nodes_delimiter([node], "`", TextType.CODE)
        
        self.assertIn("unmatched delimiter", str(context.exception))

    def test_empty_input_list(self):
        """Test empty input list"""
        new_nodes = split_nodes_delimiter([], "`", TextType.CODE)
        self.assertEqual(new_nodes, [])

    def test_complex_markdown_example(self):
        """Test a more complex example with multiple types"""
        node = TextNode("This is **bold** and `code` and _italic_", TextType.TEXT)
        
        # First split for bold
        nodes_after_bold = split_nodes_delimiter([node], "**", TextType.BOLD)
        
        # Then split for code
        nodes_after_code = split_nodes_delimiter(nodes_after_bold, "`", TextType.CODE)
        
        # Finally split for italic
        final_nodes = split_nodes_delimiter(nodes_after_code, "_", TextType.ITALIC)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" and ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode(" and ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
        ]
        self.assertEqual(final_nodes, expected)


class TestExtractMarkdownImages(unittest.TestCase):
    def test_extract_markdown_images(self):
        """Test extracting markdown images from text"""
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_multiple_images(self):
        """Test extracting multiple markdown images"""
        text = "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        matches = extract_markdown_images(text)
        expected = [
            ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
            ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg")
        ]
        self.assertListEqual(expected, matches)

    def test_extract_no_images(self):
        """Test text with no images"""
        text = "This is plain text with no images"
        matches = extract_markdown_images(text)
        self.assertListEqual([], matches)

    def test_extract_image_with_spaces_in_alt(self):
        """Test image with spaces in alt text"""
        text = "Here's an ![alt text with spaces](https://example.com/image.jpg)"
        matches = extract_markdown_images(text)
        expected = [("alt text with spaces", "https://example.com/image.jpg")]
        self.assertListEqual(expected, matches)

    def test_extract_image_with_special_chars_in_url(self):
        """Test image with special characters in URL"""
        text = "Image ![test](https://example.com/path/to/image.jpg?param=value&other=123)"
        matches = extract_markdown_images(text)
        expected = [("test", "https://example.com/path/to/image.jpg?param=value&other=123")]
        self.assertListEqual(expected, matches)

    def test_extract_image_with_empty_alt(self):
        """Test image with empty alt text"""
        text = "Image ![](https://example.com/image.jpg)"
        matches = extract_markdown_images(text)
        expected = [("", "https://example.com/image.jpg")]
        self.assertListEqual(expected, matches)

    def test_extract_image_mixed_with_links(self):
        """Test extracting images when text also contains links"""
        text = "This has ![image](https://example.com/img.jpg) and [link](https://example.com)"
        matches = extract_markdown_images(text)
        expected = [("image", "https://example.com/img.jpg")]
        self.assertListEqual(expected, matches)

    def test_extract_image_with_nested_brackets(self):
        """Test image with nested brackets in alt text"""
        text = "Image ![alt [with] brackets](https://example.com/image.jpg)"
        matches = extract_markdown_images(text)
        expected = [("alt [with] brackets", "https://example.com/image.jpg")]
        self.assertListEqual(expected, matches)


class TestExtractMarkdownLinks(unittest.TestCase):
    def test_extract_markdown_links(self):
        """Test extracting markdown links from text"""
        text = "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        matches = extract_markdown_links(text)
        expected = [
            ("to boot dev", "https://www.boot.dev"),
            ("to youtube", "https://www.youtube.com/@bootdotdev")
        ]
        self.assertListEqual(expected, matches)

    def test_extract_single_link(self):
        """Test extracting a single markdown link"""
        text = "Check out [this link](https://example.com)"
        matches = extract_markdown_links(text)
        expected = [("this link", "https://example.com")]
        self.assertListEqual(expected, matches)

    def test_extract_no_links(self):
        """Test text with no links"""
        text = "This is plain text with no links"
        matches = extract_markdown_links(text)
        self.assertListEqual([], matches)

    def test_extract_link_with_spaces_in_anchor(self):
        """Test link with spaces in anchor text"""
        text = "Here's a [link with spaces](https://example.com)"
        matches = extract_markdown_links(text)
        expected = [("link with spaces", "https://example.com")]
        self.assertListEqual(expected, matches)

    def test_extract_link_with_special_chars_in_url(self):
        """Test link with special characters in URL"""
        text = "Link [test](https://example.com/path/to/page.html?param=value&other=123)"
        matches = extract_markdown_links(text)
        expected = [("test", "https://example.com/path/to/page.html?param=value&other=123")]
        self.assertListEqual(expected, matches)

    def test_extract_link_with_empty_anchor(self):
        """Test link with empty anchor text"""
        text = "Link [](https://example.com)"
        matches = extract_markdown_links(text)
        expected = [("", "https://example.com")]
        self.assertListEqual(expected, matches)

    def test_extract_links_mixed_with_images(self):
        """Test extracting links when text also contains images"""
        text = "This has [link](https://example.com) and ![image](https://example.com/img.jpg)"
        matches = extract_markdown_links(text)
        expected = [("link", "https://example.com")]
        self.assertListEqual(expected, matches)

    def test_extract_link_with_nested_brackets(self):
        """Test link with nested brackets in anchor text"""
        text = "Link [anchor [with] brackets](https://example.com)"
        matches = extract_markdown_links(text)
        expected = [("anchor [with] brackets", "https://example.com")]
        self.assertListEqual(expected, matches)

    def test_extract_links_and_images_together(self):
        """Test extracting both links and images from the same text"""
        text = "Check [this link](https://example.com) and ![this image](https://example.com/img.jpg)"
        
        link_matches = extract_markdown_links(text)
        image_matches = extract_markdown_images(text)
        
        expected_links = [("this link", "https://example.com")]
        expected_images = [("this image", "https://example.com/img.jpg")]
        
        self.assertListEqual(expected_links, link_matches)
        self.assertListEqual(expected_images, image_matches)

    def test_extract_multiple_links_same_text(self):
        """Test extracting multiple links from the same text"""
        text = "Links: [first](https://example1.com), [second](https://example2.com), [third](https://example3.com)"
        matches = extract_markdown_links(text)
        expected = [
            ("first", "https://example1.com"),
            ("second", "https://example2.com"),
            ("third", "https://example3.com")
        ]
        self.assertListEqual(expected, matches)


class TestSplitNodesImage(unittest.TestCase):
    def test_split_images(self):
        """Test splitting text with images"""
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_single_image(self):
        """Test splitting text with a single image"""
        node = TextNode(
            "Check out this ![cool image](https://example.com/image.jpg)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        expected = [
            TextNode("Check out this ", TextType.TEXT),
            TextNode("cool image", TextType.IMAGE, "https://example.com/image.jpg"),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_image_at_start(self):
        """Test image at the beginning of text"""
        node = TextNode(
            "![first image](https://example.com/first.jpg) and some text",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        expected = [
            TextNode("first image", TextType.IMAGE, "https://example.com/first.jpg"),
            TextNode(" and some text", TextType.TEXT),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_image_at_end(self):
        """Test image at the end of text"""
        node = TextNode(
            "Some text with ![last image](https://example.com/last.jpg)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        expected = [
            TextNode("Some text with ", TextType.TEXT),
            TextNode("last image", TextType.IMAGE, "https://example.com/last.jpg"),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_only_image(self):
        """Test text that is only an image"""
        node = TextNode(
            "![only image](https://example.com/only.jpg)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        expected = [
            TextNode("only image", TextType.IMAGE, "https://example.com/only.jpg"),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_no_images(self):
        """Test text with no images"""
        node = TextNode(
            "This is plain text with no images",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        expected = [TextNode("This is plain text with no images", TextType.TEXT)]
        self.assertListEqual(expected, new_nodes)

    def test_split_image_with_spaces_in_alt(self):
        """Test image with spaces in alt text"""
        node = TextNode(
            "Here's ![an image with spaces](https://example.com/image.jpg) in text",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        expected = [
            TextNode("Here's ", TextType.TEXT),
            TextNode("an image with spaces", TextType.IMAGE, "https://example.com/image.jpg"),
            TextNode(" in text", TextType.TEXT),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_image_with_special_chars_in_url(self):
        """Test image with special characters in URL"""
        node = TextNode(
            "Image ![test](https://example.com/path/to/image.jpg?param=value&other=123)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        expected = [
            TextNode("Image ", TextType.TEXT),
            TextNode("test", TextType.IMAGE, "https://example.com/path/to/image.jpg?param=value&other=123"),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_image_with_empty_alt(self):
        """Test image with empty alt text"""
        node = TextNode(
            "Image ![](https://example.com/image.jpg) here",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        expected = [
            TextNode("Image ", TextType.TEXT),
            TextNode("", TextType.IMAGE, "https://example.com/image.jpg"),
            TextNode(" here", TextType.TEXT),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_non_text_nodes_preserved(self):
        """Test that non-text nodes are preserved unchanged"""
        text_node = TextNode("This has ![image](https://example.com/img.jpg)", TextType.TEXT)
        bold_node = TextNode("This is bold", TextType.BOLD)
        new_nodes = split_nodes_image([text_node, bold_node])
        expected = [
            TextNode("This has ", TextType.TEXT),
            TextNode("image", TextType.IMAGE, "https://example.com/img.jpg"),
            TextNode("This is bold", TextType.BOLD),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_empty_input_list(self):
        """Test empty input list"""
        new_nodes = split_nodes_image([])
        self.assertEqual(new_nodes, [])

    def test_split_multiple_images_complex(self):
        """Test complex text with multiple images"""
        node = TextNode(
            "Start ![img1](https://example.com/1.jpg) middle ![img2](https://example.com/2.jpg) ![img3](https://example.com/3.jpg) end",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        expected = [
            TextNode("Start ", TextType.TEXT),
            TextNode("img1", TextType.IMAGE, "https://example.com/1.jpg"),
            TextNode(" middle ", TextType.TEXT),
            TextNode("img2", TextType.IMAGE, "https://example.com/2.jpg"),
            TextNode(" ", TextType.TEXT),
            TextNode("img3", TextType.IMAGE, "https://example.com/3.jpg"),
            TextNode(" end", TextType.TEXT),
        ]
        self.assertListEqual(expected, new_nodes)


class TestSplitNodesLink(unittest.TestCase):
    def test_split_links(self):
        """Test splitting text with links"""
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("This is text with a link ", TextType.TEXT),
            TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
            TextNode(" and ", TextType.TEXT),
            TextNode("to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_single_link(self):
        """Test splitting text with a single link"""
        node = TextNode(
            "Check out [this link](https://example.com)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("Check out ", TextType.TEXT),
            TextNode("this link", TextType.LINK, "https://example.com"),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_link_at_start(self):
        """Test link at the beginning of text"""
        node = TextNode(
            "[first link](https://example.com/first) and some text",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("first link", TextType.LINK, "https://example.com/first"),
            TextNode(" and some text", TextType.TEXT),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_link_at_end(self):
        """Test link at the end of text"""
        node = TextNode(
            "Some text with [last link](https://example.com/last)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("Some text with ", TextType.TEXT),
            TextNode("last link", TextType.LINK, "https://example.com/last"),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_only_link(self):
        """Test text that is only a link"""
        node = TextNode(
            "[only link](https://example.com/only)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("only link", TextType.LINK, "https://example.com/only"),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_no_links(self):
        """Test text with no links"""
        node = TextNode(
            "This is plain text with no links",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [TextNode("This is plain text with no links", TextType.TEXT)]
        self.assertListEqual(expected, new_nodes)

    def test_split_link_with_spaces_in_anchor(self):
        """Test link with spaces in anchor text"""
        node = TextNode(
            "Here's [a link with spaces](https://example.com) in text",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("Here's ", TextType.TEXT),
            TextNode("a link with spaces", TextType.LINK, "https://example.com"),
            TextNode(" in text", TextType.TEXT),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_link_with_special_chars_in_url(self):
        """Test link with special characters in URL"""
        node = TextNode(
            "Link [test](https://example.com/path/to/page.html?param=value&other=123)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("Link ", TextType.TEXT),
            TextNode("test", TextType.LINK, "https://example.com/path/to/page.html?param=value&other=123"),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_link_with_empty_anchor(self):
        """Test link with empty anchor text"""
        node = TextNode(
            "Link [](https://example.com) here",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("Link ", TextType.TEXT),
            TextNode("", TextType.LINK, "https://example.com"),
            TextNode(" here", TextType.TEXT),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_non_text_nodes_preserved(self):
        """Test that non-text nodes are preserved unchanged"""
        text_node = TextNode("This has [link](https://example.com)", TextType.TEXT)
        bold_node = TextNode("This is bold", TextType.BOLD)
        new_nodes = split_nodes_link([text_node, bold_node])
        expected = [
            TextNode("This has ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://example.com"),
            TextNode("This is bold", TextType.BOLD),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_empty_input_list(self):
        """Test empty input list"""
        new_nodes = split_nodes_link([])
        self.assertEqual(new_nodes, [])

    def test_split_multiple_links_complex(self):
        """Test complex text with multiple links"""
        node = TextNode(
            "Start [link1](https://example.com/1) middle [link2](https://example.com/2) [link3](https://example.com/3) end",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("Start ", TextType.TEXT),
            TextNode("link1", TextType.LINK, "https://example.com/1"),
            TextNode(" middle ", TextType.TEXT),
            TextNode("link2", TextType.LINK, "https://example.com/2"),
            TextNode(" ", TextType.TEXT),
            TextNode("link3", TextType.LINK, "https://example.com/3"),
            TextNode(" end", TextType.TEXT),
        ]
        self.assertListEqual(expected, new_nodes)

    def test_split_links_mixed_with_images(self):
        """Test splitting links when text also contains images"""
        node = TextNode(
            "This has [link](https://example.com) and ![image](https://example.com/img.jpg)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("This has ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://example.com"),
            TextNode(" and ![image](https://example.com/img.jpg)", TextType.TEXT),
        ]
        self.assertListEqual(expected, new_nodes)


class TestTextToTextNodes(unittest.TestCase):
    def test_text_to_textnodes_assignment_example(self):
        """Test the assignment example with all markdown types"""
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("text", TextType.BOLD),
            TextNode(" with an ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" word and a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" and an ", TextType.TEXT),
            TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
            TextNode(" and a ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://boot.dev"),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_plain_text(self):
        """Test plain text with no markdown"""
        text = "This is plain text with no markdown"
        nodes = text_to_textnodes(text)
        
        expected = [TextNode("This is plain text with no markdown", TextType.TEXT)]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_bold_only(self):
        """Test text with only bold formatting"""
        text = "This is **bold** text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_italic_only(self):
        """Test text with only italic formatting"""
        text = "This is _italic_ text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_code_only(self):
        """Test text with only code formatting"""
        text = "This is `code` text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_image_only(self):
        """Test text with only image"""
        text = "This is ![image](https://example.com/img.jpg) text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("image", TextType.IMAGE, "https://example.com/img.jpg"),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_link_only(self):
        """Test text with only link"""
        text = "This is [link](https://example.com) text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://example.com"),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_multiple_bold(self):
        """Test text with multiple bold sections"""
        text = "This is **bold1** and **bold2** text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold1", TextType.BOLD),
            TextNode(" and ", TextType.TEXT),
            TextNode("bold2", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_multiple_italic(self):
        """Test text with multiple italic sections"""
        text = "This is _italic1_ and _italic2_ text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("italic1", TextType.ITALIC),
            TextNode(" and ", TextType.TEXT),
            TextNode("italic2", TextType.ITALIC),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_multiple_code(self):
        """Test text with multiple code sections"""
        text = "This is `code1` and `code2` text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("code1", TextType.CODE),
            TextNode(" and ", TextType.TEXT),
            TextNode("code2", TextType.CODE),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_bold_and_italic(self):
        """Test text with both bold and italic"""
        text = "This is **bold** and _italic_ text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" and ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_bold_and_code(self):
        """Test text with both bold and code"""
        text = "This is **bold** and `code` text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" and ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_italic_and_code(self):
        """Test text with both italic and code"""
        text = "This is _italic_ and `code` text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" and ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_image_and_link(self):
        """Test text with both image and link"""
        text = "This is ![image](https://example.com/img.jpg) and [link](https://example.com) text"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("image", TextType.IMAGE, "https://example.com/img.jpg"),
            TextNode(" and ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://example.com"),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_complex_mixed(self):
        """Test complex text with multiple types mixed together"""
        text = "Start **bold** _italic_ `code` ![img](https://example.com/img.jpg) [link](https://example.com) end"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("Start ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode(" ", TextType.TEXT),
            TextNode("img", TextType.IMAGE, "https://example.com/img.jpg"),
            TextNode(" ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://example.com"),
            TextNode(" end", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_nested_formatting(self):
        """Test text with nested formatting (should not work, but shouldn't break)"""
        text = "This is **bold with _italic_ inside** text"
        nodes = text_to_textnodes(text)
        
        # The bold will be processed first, then italic won't be found inside the bold node
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold with _italic_ inside", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_empty_string(self):
        """Test empty string"""
        text = ""
        nodes = text_to_textnodes(text)
        
        expected = []
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_only_formatting(self):
        """Test text that is only formatting"""
        text = "**bold**"
        nodes = text_to_textnodes(text)
        
        expected = [TextNode("bold", TextType.BOLD)]
        self.assertListEqual(expected, nodes)

    def test_text_to_textnodes_multiple_images_and_links(self):
        """Test text with multiple images and links"""
        text = "![img1](https://example.com/1.jpg) and [link1](https://example.com/1) and ![img2](https://example.com/2.jpg) and [link2](https://example.com/2)"
        nodes = text_to_textnodes(text)
        
        expected = [
            TextNode("img1", TextType.IMAGE, "https://example.com/1.jpg"),
            TextNode(" and ", TextType.TEXT),
            TextNode("link1", TextType.LINK, "https://example.com/1"),
            TextNode(" and ", TextType.TEXT),
            TextNode("img2", TextType.IMAGE, "https://example.com/2.jpg"),
            TextNode(" and ", TextType.TEXT),
            TextNode("link2", TextType.LINK, "https://example.com/2"),
        ]
        self.assertListEqual(expected, nodes)


class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        """Test basic markdown to blocks conversion"""
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_markdown_to_blocks_single_block(self):
        """Test markdown with only one block"""
        md = "This is a single paragraph with no breaks."
        blocks = markdown_to_blocks(md)
        expected = ["This is a single paragraph with no breaks."]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_multiple_paragraphs(self):
        """Test markdown with multiple paragraphs"""
        md = """First paragraph here.

Second paragraph here.

Third paragraph here."""
        blocks = markdown_to_blocks(md)
        expected = [
            "First paragraph here.",
            "Second paragraph here.",
            "Third paragraph here."
        ]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_with_headings(self):
        """Test markdown with headings"""
        md = """# This is a heading

This is a paragraph under the heading.

## This is a subheading

Another paragraph here."""
        blocks = markdown_to_blocks(md)
        expected = [
            "# This is a heading",
            "This is a paragraph under the heading.",
            "## This is a subheading",
            "Another paragraph here."
        ]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_with_lists(self):
        """Test markdown with lists"""
        md = """Here's a paragraph.

- First list item
- Second list item
- Third list item

Another paragraph after the list."""
        blocks = markdown_to_blocks(md)
        expected = [
            "Here's a paragraph.",
            "- First list item\n- Second list item\n- Third list item",
            "Another paragraph after the list."
        ]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_with_code_blocks(self):
        """Test markdown with code blocks"""
        md = """Here's some text.

```
This is a code block
with multiple lines
```

More text after the code block."""
        blocks = markdown_to_blocks(md)
        expected = [
            "Here's some text.",
            "```\nThis is a code block\nwith multiple lines\n```",
            "More text after the code block."
        ]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_empty_string(self):
        """Test empty markdown string"""
        md = ""
        blocks = markdown_to_blocks(md)
        expected = []
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_only_whitespace(self):
        """Test markdown with only whitespace"""
        md = "   \n\n   \n\n   "
        blocks = markdown_to_blocks(md)
        expected = []
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_excessive_newlines(self):
        """Test markdown with excessive newlines"""
        md = """First block



Second block


Third block"""
        blocks = markdown_to_blocks(md)
        expected = [
            "First block",
            "Second block",
            "Third block"
        ]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_leading_trailing_whitespace(self):
        """Test markdown with leading and trailing whitespace"""
        md = """   First block with spaces   

   Second block with tabs   

   Third block with mixed whitespace   """
        blocks = markdown_to_blocks(md)
        expected = [
            "First block with spaces",
            "Second block with tabs",
            "Third block with mixed whitespace"
        ]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_mixed_content(self):
        """Test markdown with mixed content types"""
        md = """# Main Heading

This is a paragraph with **bold** and _italic_ text.

- List item 1
- List item 2

```
Code block here
```

Another paragraph with `inline code`."""
        blocks = markdown_to_blocks(md)
        expected = [
            "# Main Heading",
            "This is a paragraph with **bold** and _italic_ text.",
            "- List item 1\n- List item 2",
            "```\nCode block here\n```",
            "Another paragraph with `inline code`."
        ]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_single_line_blocks(self):
        """Test markdown with single line blocks"""
        md = """Line 1

Line 2

Line 3"""
        blocks = markdown_to_blocks(md)
        expected = ["Line 1", "Line 2", "Line 3"]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_no_double_newlines(self):
        """Test markdown with no double newlines (single block)"""
        md = """This is all one block
with multiple lines
but no double newlines"""
        blocks = markdown_to_blocks(md)
        expected = ["This is all one block\nwith multiple lines\nbut no double newlines"]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_quotes(self):
        """Test markdown with blockquotes"""
        md = """Here's a paragraph.

> This is a blockquote
> with multiple lines

Another paragraph."""
        blocks = markdown_to_blocks(md)
        expected = [
            "Here's a paragraph.",
            "> This is a blockquote\n> with multiple lines",
            "Another paragraph."
        ]
        self.assertEqual(blocks, expected)

    def test_markdown_to_blocks_tables(self):
        """Test markdown with tables"""
        md = """Here's a paragraph.

| Header 1 | Header 2 |
|----------|----------|
| Cell 1   | Cell 2   |

Another paragraph."""
        blocks = markdown_to_blocks(md)
        expected = [
            "Here's a paragraph.",
            "| Header 1 | Header 2 |\n|----------|----------|\n| Cell 1   | Cell 2   |",
            "Another paragraph."
        ]
        self.assertEqual(blocks, expected)


class TestBlockToBlockType(unittest.TestCase):
    def test_paragraph_block(self):
        """Test that regular text is identified as paragraph"""
        block = "This is a regular paragraph with some text."
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_paragraph_multiline(self):
        """Test that multiline text without special formatting is paragraph"""
        block = "This is a paragraph\nwith multiple lines\nbut no special formatting."
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_heading_h1(self):
        """Test H1 heading"""
        block = "# This is a heading"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.HEADING)

    def test_heading_h2(self):
        """Test H2 heading"""
        block = "## This is a heading"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.HEADING)

    def test_heading_h3(self):
        """Test H3 heading"""
        block = "### This is a heading"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.HEADING)

    def test_heading_h4(self):
        """Test H4 heading"""
        block = "#### This is a heading"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.HEADING)

    def test_heading_h5(self):
        """Test H5 heading"""
        block = "##### This is a heading"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.HEADING)

    def test_heading_h6(self):
        """Test H6 heading"""
        block = "###### This is a heading"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.HEADING)

    def test_heading_no_space(self):
        """Test that heading without space after # is paragraph"""
        block = "#This is not a heading"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_heading_too_many_hashes(self):
        """Test that heading with more than 6 # is paragraph"""
        block = "####### This is not a heading"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_code_block_single_line(self):
        """Test single line code block"""
        block = "```code here```"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.CODE)

    def test_code_block_multiline(self):
        """Test multiline code block"""
        block = "```\nThis is code\nwith multiple lines\n```"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.CODE)

    def test_code_block_with_language(self):
        """Test code block with language specification"""
        block = "```python\nprint('hello')\n```"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.CODE)

    def test_code_block_not_closed(self):
        """Test that code block without closing backticks is paragraph"""
        block = "```\nThis is not a code block"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_code_block_not_opened(self):
        """Test that text ending with backticks is paragraph"""
        block = "This is not a code block```"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_code_block_too_short(self):
        """Test that very short backticks are paragraph"""
        block = "``"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_quote_single_line(self):
        """Test single line quote"""
        block = "> This is a quote"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.QUOTE)

    def test_quote_multiline(self):
        """Test multiline quote"""
        block = "> This is a quote\n> with multiple lines\n> all starting with >"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.QUOTE)

    def test_quote_mixed_lines(self):
        """Test that quote with non-quote lines is paragraph"""
        block = "> This is a quote\nBut this line doesn't start with >"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_unordered_list_single_item(self):
        """Test single item unordered list"""
        block = "- This is a list item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.UNORDERED_LIST)

    def test_unordered_list_multiple_items(self):
        """Test multiple item unordered list"""
        block = "- First item\n- Second item\n- Third item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.UNORDERED_LIST)

    def test_unordered_list_no_space(self):
        """Test that list item without space after - is paragraph"""
        block = "-This is not a list item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_unordered_list_mixed_lines(self):
        """Test that list with non-list lines is paragraph"""
        block = "- This is a list item\nBut this line doesn't start with -"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_ordered_list_single_item(self):
        """Test single item ordered list"""
        block = "1. This is a list item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.ORDERED_LIST)

    def test_ordered_list_multiple_items(self):
        """Test multiple item ordered list"""
        block = "1. First item\n2. Second item\n3. Third item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.ORDERED_LIST)

    def test_ordered_list_no_space(self):
        """Test that list item without space after . is paragraph"""
        block = "1.This is not a list item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_ordered_list_no_dot(self):
        """Test that list item without dot is paragraph"""
        block = "1 This is not a list item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_ordered_list_non_sequential(self):
        """Test that non-sequential numbered list is paragraph"""
        block = "1. First item\n3. Third item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_ordered_list_starting_non_one(self):
        """Test that list not starting with 1 is paragraph"""
        block = "2. Second item\n3. Third item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_ordered_list_mixed_lines(self):
        """Test that list with non-list lines is paragraph"""
        block = "1. This is a list item\nBut this line doesn't start with number."
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_ordered_list_large_numbers(self):
        """Test ordered list with larger numbers (should be paragraph since it doesn't start with 1)"""
        block = "10. Tenth item\n11. Eleventh item\n12. Twelfth item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_paragraph_with_special_characters(self):
        """Test that paragraph with special characters is still paragraph"""
        block = "This paragraph has **bold** and _italic_ and `code`."
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_paragraph_with_links_and_images(self):
        """Test that paragraph with links and images is still paragraph"""
        block = "This paragraph has [a link](https://example.com) and ![an image](https://example.com/img.jpg)."
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_empty_block(self):
        """Test empty block (should be paragraph)"""
        block = ""
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_whitespace_only_block(self):
        """Test whitespace only block (should be paragraph)"""
        block = "   \n   \n   "
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.PARAGRAPH)

    def test_heading_with_formatting(self):
        """Test heading with inline formatting"""
        block = "# This is a **bold** heading"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.HEADING)

    def test_quote_with_formatting(self):
        """Test quote with inline formatting"""
        block = "> This is a quote with **bold** text"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.QUOTE)

    def test_list_with_formatting(self):
        """Test list items with inline formatting"""
        block = "- This is a **bold** list item\n- This is an _italic_ list item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.UNORDERED_LIST)

    def test_ordered_list_with_formatting(self):
        """Test ordered list items with inline formatting"""
        block = "1. This is a **bold** list item\n2. This is an _italic_ list item"
        block_type = block_to_block_type(block)
        self.assertEqual(block_type, BlockType.ORDERED_LIST)


class TestMarkdownToHtmlNode(unittest.TestCase):
    def test_paragraphs(self):
        """Test conversion of paragraphs with inline markdown"""
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        """Test conversion of code blocks (no inline parsing)"""
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_headings(self):
        """Test conversion of headings"""
        md = """
# Heading 1

## Heading 2

### Heading 3 with **bold** text
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><h1>Heading 1</h1><h2>Heading 2</h2><h3>Heading 3 with <b>bold</b> text</h3></div>"
        self.assertEqual(html, expected)

    def test_unordered_list(self):
        """Test conversion of unordered lists"""
        md = """
- First item
- Second item with **bold**
- Third item with _italic_
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><ul><li>First item</li><li>Second item with <b>bold</b></li><li>Third item with <i>italic</i></li></ul></div>"
        self.assertEqual(html, expected)

    def test_ordered_list(self):
        """Test conversion of ordered lists"""
        md = """
1. First item
2. Second item with **bold**
3. Third item with _italic_
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><ol><li>First item</li><li>Second item with <b>bold</b></li><li>Third item with <i>italic</i></li></ol></div>"
        self.assertEqual(html, expected)

    def test_quote(self):
        """Test conversion of blockquotes"""
        md = """
> This is a quote
> with multiple lines
> and **bold** text
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><blockquote>This is a quote\nwith multiple lines\nand <b>bold</b> text</blockquote></div>"
        self.assertEqual(html, expected)

    def test_mixed_content(self):
        """Test conversion of mixed content types"""
        md = """
# Main Heading

This is a paragraph with **bold** and _italic_ text.

- List item 1
- List item 2

```
Code block here
with multiple lines
```

> This is a quote

1. Ordered item 1
2. Ordered item 2
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><h1>Main Heading</h1><p>This is a paragraph with <b>bold</b> and <i>italic</i> text.</p><ul><li>List item 1</li><li>List item 2</li></ul><pre><code>Code block here\nwith multiple lines\n</code></pre><blockquote>This is a quote</blockquote><ol><li>Ordered item 1</li><li>Ordered item 2</li></ol></div>"
        self.assertEqual(html, expected)

    def test_links_and_images(self):
        """Test conversion with links and images"""
        md = """
This paragraph has [a link](https://example.com) and ![an image](https://example.com/img.jpg).
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><p>This paragraph has <a href=\"https://example.com\">a link</a> and <img src=\"https://example.com/img.jpg\" alt=\"an image\">.</p></div>"
        self.assertEqual(html, expected)

    def test_empty_markdown(self):
        """Test empty markdown"""
        md = ""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div></div>")

    def test_whitespace_only(self):
        """Test markdown with only whitespace"""
        md = "   \n\n   \n\n   "
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div></div>")

    def test_single_paragraph(self):
        """Test single paragraph"""
        md = "This is a single paragraph."
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><p>This is a single paragraph.</p></div>")

    def test_single_heading(self):
        """Test single heading"""
        md = "# Single Heading"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><h1>Single Heading</h1></div>")

    def test_single_code_block(self):
        """Test single code block"""
        md = "```\nprint('hello')\n```"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><pre><code>print('hello')\n</code></pre></div>")

    def test_single_list_item(self):
        """Test single list item"""
        md = "- Single item"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><ul><li>Single item</li></ul></div>")

    def test_single_ordered_item(self):
        """Test single ordered item"""
        md = "1. Single item"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><ol><li>Single item</li></ol></div>")

    def test_single_quote(self):
        """Test single quote"""
        md = "> Single quote"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><blockquote>Single quote</blockquote></div>")

    def test_code_block_with_language(self):
        """Test code block with language specification"""
        md = "```python\nprint('hello')\n```"
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><pre><code>python\nprint('hello')\n</code></pre></div>")

    def test_complex_inline_formatting(self):
        """Test complex inline formatting"""
        md = """
This paragraph has **bold**, _italic_, `code`, [link](https://example.com), and ![image](https://example.com/img.jpg).
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><p>This paragraph has <b>bold</b>, <i>italic</i>, <code>code</code>, <a href=\"https://example.com\">link</a>, and <img src=\"https://example.com/img.jpg\" alt=\"image\">.</p></div>"
        self.assertEqual(html, expected)

    def test_multiple_headings(self):
        """Test multiple headings of different levels"""
        md = """
# H1 Heading

## H2 Heading

### H3 Heading

#### H4 Heading

##### H5 Heading

###### H6 Heading
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><h1>H1 Heading</h1><h2>H2 Heading</h2><h3>H3 Heading</h3><h4>H4 Heading</h4><h5>H5 Heading</h5><h6>H6 Heading</h6></div>"
        self.assertEqual(html, expected)

    def test_nested_formatting_in_lists(self):
        """Test nested formatting within list items"""
        md = """
- Item with **bold** text
- Item with _italic_ text
- Item with `code` text
- Item with [link](https://example.com)
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><ul><li>Item with <b>bold</b> text</li><li>Item with <i>italic</i> text</li><li>Item with <code>code</code> text</li><li>Item with <a href=\"https://example.com\">link</a></li></ul></div>"
        self.assertEqual(html, expected)

    def test_nested_formatting_in_quotes(self):
        """Test nested formatting within quotes"""
        md = """
> This is a quote with **bold** text
> and _italic_ text
> and `code` text
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        expected = "<div><blockquote>This is a quote with <b>bold</b> text\nand <i>italic</i> text\nand <code>code</code> text</blockquote></div>"
        self.assertEqual(html, expected)


class TestExtractTitle(unittest.TestCase):
    def test_extract_title_basic(self):
        """Test extracting title from basic markdown"""
        markdown = "# Hello"
        title = extract_title(markdown)
        self.assertEqual(title, "Hello")

    def test_extract_title_with_whitespace(self):
        """Test extracting title with leading/trailing whitespace"""
        markdown = "  #  Hello World  "
        title = extract_title(markdown)
        self.assertEqual(title, "Hello World")

    def test_extract_title_multiline(self):
        """Test extracting title from multiline markdown"""
        markdown = """# My Title

This is some content.

## Subheading

More content here."""
        title = extract_title(markdown)
        self.assertEqual(title, "My Title")

    def test_extract_title_with_formatting(self):
        """Test extracting title with inline formatting"""
        markdown = "# My **Bold** Title"
        title = extract_title(markdown)
        self.assertEqual(title, "My **Bold** Title")

    def test_extract_title_not_h2(self):
        """Test that h2 headers are not extracted"""
        markdown = """## This is H2

# This is H1"""
        title = extract_title(markdown)
        self.assertEqual(title, "This is H1")

    def test_extract_title_not_h3(self):
        """Test that h3 headers are not extracted"""
        markdown = """### This is H3

# This is H1"""
        title = extract_title(markdown)
        self.assertEqual(title, "This is H1")

    def test_extract_title_first_h1(self):
        """Test that first h1 is extracted when multiple exist"""
        markdown = """# First Title

Some content.

# Second Title

More content."""
        title = extract_title(markdown)
        self.assertEqual(title, "First Title")

    def test_extract_title_no_h1(self):
        """Test that ValueError is raised when no h1 exists"""
        markdown = """## This is H2

Some content without h1."""
        
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        
        self.assertIn("No h1 header found", str(context.exception))

    def test_extract_title_empty_markdown(self):
        """Test that ValueError is raised for empty markdown"""
        markdown = ""
        
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        
        self.assertIn("No h1 header found", str(context.exception))

    def test_extract_title_whitespace_only(self):
        """Test that ValueError is raised for whitespace-only markdown"""
        markdown = "   \n   \n   "
        
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        
        self.assertIn("No h1 header found", str(context.exception))

    def test_extract_title_h1_without_space(self):
        """Test that h1 without space after # is not recognized"""
        markdown = "#No space after hash"
        
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        
        self.assertIn("No h1 header found", str(context.exception))

    def test_extract_title_h1_at_end(self):
        """Test extracting h1 that appears at the end"""
        markdown = """Some content first.

# Title at End"""
        title = extract_title(markdown)
        self.assertEqual(title, "Title at End")

    def test_extract_title_h1_in_middle(self):
        """Test extracting h1 that appears in the middle"""
        markdown = """Some content first.

# Title in Middle

More content after."""
        title = extract_title(markdown)
        self.assertEqual(title, "Title in Middle")

    def test_extract_title_complex_content(self):
        """Test extracting title from complex markdown content"""
        markdown = """# Tolkien Fan Club

![JRR Tolkien sitting](/images/tolkien.png)

Here's the deal, **I like Tolkien**.

> "I am in fact a Hobbit in all but size."
>
> -- J.R.R. Tolkien

## Blog posts

- [Why Glorfindel is More Impressive than Legolas](/blog/glorfindel)
- [Why Tom Bombadil Was a Mistake](/blog/tom)
- [The Unparalleled Majesty of "The Lord of the Rings"](/blog/majesty)"""
        title = extract_title(markdown)
        self.assertEqual(title, "Tolkien Fan Club")


if __name__ == "__main__":
    unittest.main()
