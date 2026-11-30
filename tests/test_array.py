import unittest

from algorithms.array import (
    Interval,
    delete_nth,
    delete_nth_naive,
    flatten,
    flatten_iter,
    garage,
    get_longest_non_repeat_v1,
    get_longest_non_repeat_v2,
    josephus,
    limit,
    longest_non_repeat_v1,
    longest_non_repeat_v2,
    max_ones_index,
    merge_intervals,
    missing_ranges,
    move_zeros,
    n_sum,
    plus_one_v1,
    plus_one_v2,
    plus_one_v3,
    remove_duplicates,
    rotate_v1,
    rotate_v2,
    rotate_v3,
    summarize_ranges,
    three_sum,
    top_1,
    trimmean,
    two_sum,
)


class TestJosephus(unittest.TestCase):
    def test_josephus(self):

        a = ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
        josephus_generator = josephus(a, 3)
        self.assertEqual(next(josephus_generator), "3")
        self.assertEqual(next(josephus_generator), "6")
        self.assertEqual(next(josephus_generator), "9")
        self.assertEqual(next(josephus_generator), "4")
        self.assertEqual(next(josephus_generator), "8")
        self.assertEqual(next(josephus_generator), "5")
        self.assertEqual(next(josephus_generator), "2")
        self.assertEqual(next(josephus_generator), "7")
        self.assertEqual(next(josephus_generator), "1")
        self.assertRaises(StopIteration, next, josephus_generator)

    def test_josephus_invariants_and_properties(self):
        """Property-based invariant and repeatability tests for josephus (R24-T054)."""
        import random
        from collections import Counter

        # Anchor from issue:
        anchor_input = [1, 2, 3, 4, 5, 6, 7, 8, 9]
        anchor_copy = list(anchor_input)
        out_anchor = list(josephus(anchor_copy, 3))
        self.assertEqual([3, 6, 9, 4, 8, 5, 2, 7, 1], out_anchor)
        self.assertEqual(0, len(anchor_copy))  # contract: items.pop empties input

        # Neighboring supported input: skip = 2 on [1, 2, 3, 4, 5]
        # Step-by-step:
        # circle: [1, 2, 3, 4, 5], skip 2:
        # 1st: eliminate index 1 -> 2
        # circle: [1, 3, 4, 5], skip 2 from index 1 -> index (1+1)%4 = 2 -> 4
        # circle: [1, 3, 5], skip 2 from index 2 -> index (2+1)%3 = 0 -> 1
        # circle: [3, 5], skip 2 from index 0 -> index (0+1)%2 = 1 -> 5
        # circle: [3] -> eliminate 3
        # Expected: [2, 4, 1, 5, 3]
        neighbor_input = [1, 2, 3, 4, 5]
        out_neighbor = list(josephus(list(neighbor_input), 2))
        self.assertEqual([2, 4, 1, 5, 3], out_neighbor)

        # Invariant 1: Multiplicity preservation (permutation of original items)
        self.assertEqual(Counter(neighbor_input), Counter(out_neighbor))

        # Invariant 2: Repeatability on fresh equivalent input
        out_neighbor_repeat = list(josephus(list(neighbor_input), 2))
        self.assertEqual(out_neighbor, out_neighbor_repeat)

        # Invariant 3: Over 100 bounded valid cases with fixed seed
        rng = random.Random(42)
        for _ in range(100):
            size = rng.randint(1, 25)
            k = rng.randint(1, 10)
            items = [rng.randint(-50, 50) for _ in range(size)]
            original_items = list(items)

            run1 = list(josephus(list(items), k))
            run2 = list(josephus(list(items), k))

            # Determinism / idempotence on fresh state
            self.assertEqual(run1, run2)
            # Length invariant
            self.assertEqual(len(run1), size)
            # Multiplicity preservation
            self.assertEqual(Counter(original_items), Counter(run1))



