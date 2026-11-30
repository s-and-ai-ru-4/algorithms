import unittest

from algorithms.data_structures.b_tree import BTree
from algorithms.data_structures.fenwick_tree import Fenwick_Tree
from algorithms.tree import construct_tree_postorder_preorder as ctpp
from algorithms.tree.bst_lowest_common_ancestor import lowest_common_ancestor
from algorithms.tree.traversal_inorder import inorder, inorder_rec
from algorithms.tree.traversal_postorder import postorder, postorder_rec
from algorithms.tree.traversal_preorder import preorder, preorder_rec
from algorithms.tree.tree import TreeNode


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class TestTraversal(unittest.TestCase):
    def test_preorder(self):
        tree = create_tree()
        self.assertEqual([100, 50, 25, 75, 150, 125, 175], preorder(tree))
        self.assertEqual([100, 50, 25, 75, 150, 125, 175], preorder_rec(tree))

    def test_postorder(self):
        tree = create_tree()
        self.assertEqual([25, 75, 50, 125, 175, 150, 100], postorder(tree))
        self.assertEqual([25, 75, 50, 125, 175, 150, 100], postorder_rec(tree))

    def test_inorder(self):
        tree = create_tree()
        self.assertEqual([25, 50, 75, 100, 125, 150, 175], inorder(tree))
        self.assertEqual([25, 50, 75, 100, 125, 150, 175], inorder_rec(tree))


def create_tree():
    n1 = Node(100)
    n2 = Node(50)
    n3 = Node(150)
    n4 = Node(25)
    n5 = Node(75)
    n6 = Node(125)
    n7 = Node(175)
    n1.left, n1.right = n2, n3
    n2.left, n2.right = n4, n5
    n3.left, n3.right = n6, n7
    return n1


class TestBTree(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import random

        random.seed(18719)
        cls.random = random
        cls.range = 10000

    def setUp(self):
        self.keys_to_insert = [
            self.random.randrange(-self.range, self.range) for i in range(self.range)
        ]

    def test_insertion_and_find_even_degree(self):
        btree = BTree(4)
        for i in self.keys_to_insert:
            btree.insert_key(i)

        for _ in range(100):
            key = self.random.choice(self.keys_to_insert)
            self.assertTrue(btree.find(key))

    def test_insertion_and_find_odd_degree(self):
        btree = BTree(3)
        for i in self.keys_to_insert:
            btree.insert_key(i)

        for _ in range(100):
            key = self.random.choice(self.keys_to_insert)
            self.assertTrue(btree.find(key))

    def test_deletion_even_degree(self):
        btree = BTree(4)
        key_list = set(self.keys_to_insert)
        for i in key_list:
            btree.insert_key(i)

        for key in key_list:
            btree.remove_key(key)
            self.assertFalse(btree.find(key))

        self.assertEqual(btree.root.keys, [])
        self.assertEqual(btree.root.children, [])

    def test_deletion_odd_degree(self):
        btree = BTree(3)
        key_list = set(self.keys_to_insert)
        for i in key_list:
            btree.insert_key(i)

        for key in key_list:
            btree.remove_key(key)
            self.assertFalse(btree.find(key))

        self.assertEqual(btree.root.keys, [])
        self.assertEqual(btree.root.children, [])


class TestConstructTreePreorderPostorder(unittest.TestCase):
    def test_construct_tree(self):

        # Test 1
        ctpp.pre_index = 0
        pre1 = [1, 2, 4, 8, 9, 5, 3, 6, 7]
        post1 = [8, 9, 4, 5, 2, 6, 7, 3, 1]
        size1 = len(pre1)

        self.assertEqual(
            ctpp.construct_tree(pre1, post1, size1), [8, 4, 9, 2, 5, 1, 6, 3, 7]
        )

        # Test 2
        ctpp.pre_index = 0
        pre2 = [1, 2, 4, 5, 3, 6, 7]
        post2 = [4, 5, 2, 6, 7, 3, 1]
        size2 = len(pre2)

        self.assertEqual(ctpp.construct_tree(pre2, post2, size2), [4, 2, 5, 1, 6, 3, 7])

        # Test 3
        ctpp.pre_index = 0
        pre3 = [12, 7, 16, 21, 5, 1, 9]
        post3 = [16, 21, 7, 1, 9, 5, 12]
        size3 = len(pre3)

        self.assertEqual(
            ctpp.construct_tree(pre3, post3, size3), [16, 7, 21, 12, 1, 5, 9]
        )


class TestFenwickTree(unittest.TestCase):
    def test_construct_tree_with_update_1(self):
        freq = [2, 1, 1, 3, 2, 3, 4, 5, 6, 7, 8, 9]
        ft = Fenwick_Tree(freq)
        bit_tree = ft.construct()
        self.assertEqual(12, ft.get_sum(bit_tree, 5))

        freq[3] += 6
        ft.update_bit(bit_tree, 3, 6)
        self.assertEqual(18, ft.get_sum(bit_tree, 5))

    def test_construct_tree_with_update_2(self):
        freq = [1, 2, 3, 4, 5]
        ft = Fenwick_Tree(freq)
        bit_tree = ft.construct()
        self.assertEqual(10, ft.get_sum(bit_tree, 3))

        freq[3] -= 5
        ft.update_bit(bit_tree, 3, -5)
        self.assertEqual(5, ft.get_sum(bit_tree, 3))

    def test_construct_tree_with_update_3(self):
        freq = [2, 1, 4, 6, -1, 5, -32, 0, 1]
        ft = Fenwick_Tree(freq)
        bit_tree = ft.construct()
        self.assertEqual(12, ft.get_sum(bit_tree, 4))

        freq[2] += 11
        ft.update_bit(bit_tree, 2, 11)
        self.assertEqual(23, ft.get_sum(bit_tree, 4))


class TestBstLowestCommonAncestor(unittest.TestCase):
    """Test suite for lowest_common_ancestor in a BST."""

    def setUp(self):
        # Build BST fixture with keys 4, 2, 6, 1, 3, 5, 7:
        #         4
        #       /   \
        #      2     6
        #     / \   / \
        #    1   3 5   7
        self.n1 = TreeNode(1)
        self.n3 = TreeNode(3)
        self.n5 = TreeNode(5)
        self.n7 = TreeNode(7)
        self.n2 = TreeNode(2, left=self.n1, right=self.n3)
        self.n6 = TreeNode(6, left=self.n5, right=self.n7)
        self.root = TreeNode(4, left=self.n2, right=self.n6)

    def test_lca_exercised_at_root(self):
        # Nodes in opposite subtrees split at root
        res_cross = lowest_common_ancestor(self.root, self.n1, self.n7)
        self.assertEqual(self.root, res_cross)
        self.assertEqual(4, res_cross.val)

        res_inner = lowest_common_ancestor(self.root, self.n2, self.n6)
        self.assertEqual(self.root, res_inner)
        self.assertEqual(4, res_inner.val)

        # Cross-subtree leaves split at root
        res_leaves = lowest_common_ancestor(self.root, self.n3, self.n5)
        self.assertEqual(self.root, res_leaves)
        self.assertEqual(4, res_leaves.val)

        # Root itself as one of the nodes
        res_root = lowest_common_ancestor(self.root, self.root, self.n5)
        self.assertEqual(self.root, res_root)
        self.assertEqual(4, res_root.val)

    def test_lca_exercised_at_leaf(self):
        # Leaf with itself (node is descendant of itself)
        res_leaf1 = lowest_common_ancestor(self.root, self.n1, self.n1)
        self.assertEqual(self.n1, res_leaf1)
        self.assertEqual(1, res_leaf1.val)

        res_leaf7 = lowest_common_ancestor(self.root, self.n7, self.n7)
        self.assertEqual(self.n7, res_leaf7)
        self.assertEqual(7, res_leaf7.val)

        res_leaf3 = lowest_common_ancestor(self.root, self.n3, self.n3)
        self.assertEqual(self.n3, res_leaf3)
        self.assertEqual(3, res_leaf3.val)

        res_leaf5 = lowest_common_ancestor(self.root, self.n5, self.n5)
        self.assertEqual(self.n5, res_leaf5)
        self.assertEqual(5, res_leaf5.val)

    def test_lca_subtree_and_edge_cases(self):
        # Sibling leaves under left child (2)
        res_left = lowest_common_ancestor(self.root, self.n1, self.n3)
        self.assertEqual(self.n2, res_left)
        self.assertEqual(2, res_left.val)

        # Sibling leaves under right child (6)
        res_right = lowest_common_ancestor(self.root, self.n5, self.n7)
        self.assertEqual(self.n6, res_right)
        self.assertEqual(6, res_right.val)

        # Parent and child
        res_parent = lowest_common_ancestor(self.root, self.n2, self.n1)
        self.assertEqual(self.n2, res_parent)
        self.assertEqual(2, res_parent.val)

        # Empty tree returns None
        self.assertIsNone(lowest_common_ancestor(None, self.n1, self.n2))


if __name__ == "__main__":
    unittest.main()
