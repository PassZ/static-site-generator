import unittest
from htmlnode import HTMLNode, LeafNode, ParentNode
from textnode import TextNode, TextType, text_node_to_html_node


class TestHTMLNode(unittest.TestCase):
    # test props_to_html
    def test_props_to_html(self):
        node = HTMLNode(props={"href": "http://example.com", "target": "_blank"})
        if node.props_to_html() == ' href="http://example.com" target="_blank"':
            self.assertTrue(True)
        else:
            self.assertTrue(False)

    # test defaults are set to NoneType
    def test_defaults(self):
        node = HTMLNode()
        if (
            (node.tag is None)
            and (node.value is None)
            and (node.children is None)
            and (node.props is None)
        ):
            self.assertTrue(True)
        else:
            self.assertTrue(False)

    # test tag is a string type
    def test_tag_type(self):
        node = HTMLNode(tag="a")
        if isinstance(node.tag, str):
            self.assertTrue(True)
        else:
            self.assertTrue(False)

    # test value is a string type
    def test_value_type(self):
        node = HTMLNode(value="Hello World")
        if isinstance(node.value, str):
            self.assertTrue(True)
        else:
            self.assertTrue(False)

    # test children is a list of HTMLNode objects representing the children of this node
    def test_children_type(self):
        node = HTMLNode(children=[HTMLNode(), HTMLNode()])
        if isinstance(node.children, list):
            self.assertTrue(True)
        else:
            self.assertTrue(False)

    # test props is a dictionary of key-value pairs representing the properties of the HTML tag
    def test_props_type(self):
        node = HTMLNode(props={"href": "http://example.com", "target": "_blank"})
        if isinstance(node.props, dict):
            self.assertTrue(True)
        else:
            self.assertTrue(False)

    # test to_html()
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_h1(self):
        node = LeafNode("h1", "Hello, world!")
        self.assertEqual(node.to_html(), "<h1>Hello, world!</h1>")

    def test_leaf_to_html_h2(self):
        node = LeafNode("h2", "Hello, world!")
        self.assertEqual(node.to_html(), "<h2>Hello, world!</h2>")

    def test_leaf_to_html_h3(self):
        node = LeafNode("h3", "Hello, world!")
        self.assertEqual(node.to_html(), "<h3>Hello, world!</h3>")

    def test_leaf_to_html_h4(self):
        node = LeafNode("h4", "Hello, world!")
        self.assertEqual(node.to_html(), "<h4>Hello, world!</h4>")

    def test_leaf_to_html_h5(self):
        node = LeafNode("h5", "Hello, world!")
        self.assertEqual(node.to_html(), "<h5>Hello, world!</h5>")

    def test_leaf_to_html_h6(self):
        node = LeafNode("h6", "Hello, world!")
        self.assertEqual(node.to_html(), "<h6>Hello, world!</h6>")

    def test_leaf_to_html_div(self):
        node = LeafNode("div", "Hello, world!")
        self.assertEqual(node.to_html(), "<div>Hello, world!</div>")

    def test_leaf_to_html_span(self):
        node = LeafNode("span", "Hello, world!")
        self.assertEqual(node.to_html(), "<span>Hello, world!</span>")

    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_with_nested_children(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_with_nested_children_and_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    def test_text_with_type(self):
        node = TextNode("This is a text node", TextType.CODE)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "code")
        self.assertEqual(html_node.value, "This is a text node")

    def test_text_with_type_and_url(self):
        node = TextNode("This is a text node", TextType.LINK, url="http://example.com")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.value, "This is a text node")
        self.assertEqual(
            html_node.props.get("href") if html_node.props else None,
            "http://example.com",
        )

    def test_text_with_url_none(self):
        node = TextNode("This is a text node", TextType.LINK, url=None)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.value, "This is a text node")


if __name__ == "__main__":
    unittest.main()
