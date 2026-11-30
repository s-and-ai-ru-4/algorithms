
import unittest

from algorithms.tree.is_subtree import is_subtree
from algorithms.tree.tree import TreeNode


class TestIsSubtree(unittest.TestCase):
    def test_original_example_same_node(self):
        node = TreeNode(1)
        self.assertTrue(is_subtree(node, node))

    def test_independent_matching_subtree(self):
        big = TreeNode(
            10,
            TreeNode(5, TreeNode(2), TreeNode(7)),
            TreeNode(15),
        )
        small = TreeNode(5, TreeNode(2), TreeNode(7))

        self.assertTrue(is_subtree(big, small))

    def test_matching_value_but_different_structure(self):
        big = TreeNode(10, TreeNode(5, TreeNode(2), TreeNode(8)))
        small = TreeNode(5, TreeNode(2), TreeNode(7))

        self.assertFalse(is_subtree(big, small))


if __name__ == "__main__":
    unittest.main()
