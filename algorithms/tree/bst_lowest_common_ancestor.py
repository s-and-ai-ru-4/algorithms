"""
Given a binary search tree (BST),
find the lowest common ancestor (LCA) of two given nodes in the BST.

According to the definition of LCA on Wikipedia:
    “The lowest common ancestor is defined between two
    nodes v and w as the lowest node in T that has both v and w
    as descendants (where we allow a node to be a descendant of itself).”

        _______6______
       /              \
    ___2__          ___8__
   /      \\        /      \
   0      _4       7       9
         /  \
         3   5

For example, the lowest common ancestor (LCA) of nodes 2 and 8 is 6.
Another example is LCA of nodes 2 and 4 is 2,
since a node can be a descendant of itself according to the LCA definition.
"""


from __future__ import annotations

from algorithms.tree.tree import TreeNode


def lowest_common_ancestor(
    root: TreeNode | None, p: TreeNode, q: TreeNode
) -> TreeNode | None:
    """Find the lowest common ancestor of two nodes in a BST.

    Refactored directional branching:
        Clarified the subtree traversal decision by replacing non-monotonic chained
        comparisons with explicit directional conjunctions:
        - Both targets strictly greater than root.val -> traverse right.
        - Both targets strictly smaller than root.val -> traverse left.
        - Otherwise, p and q split across root (or one equals root.val), so root
          is the lowest common ancestor.

    Args:
        root: The root of the binary search tree.
        p: The first target node.
        q: The second target node.

    Returns:
        The lowest common ancestor node, or None if root is None.
    """
    while root:
        if p.val > root.val and q.val > root.val:
            root = root.right
        elif p.val < root.val and q.val < root.val:
            root = root.left
        else:
            return root
    return None
