"""Run with: python -m unittest"""
import contextlib
import io
import random
import unittest

from alu import ALU
from Memory_Hierarchy_Simulation import MemoryHierarchy
from Processor_Parser import Parser, from_bits


def quiet(call, *args):
    with contextlib.redirect_stdout(io.StringIO()):
        return call(*args)


class BitPatterns(unittest.TestCase):
    def test_a_pattern_keeps_its_bits(self):
        for bits in (0, 1, 0x7FFFFFFF, 0x80000000, 0xDEADBEEF, 0xFFFFFFFF):
            self.assertEqual(Parser(from_bits(bits)).get_output("HEX"), (f"0x{bits:08X}", 0, 0))

    def test_numbers_that_are_too_big_still_saturate(self):
        self.assertEqual(Parser(2**31).get_output("DEC"), (2**31 - 1, 1, 1))

    def test_memory_returns_the_pattern_it_was_given(self):
        sim = MemoryHierarchy()
        quiet(sim.load_ssd, [from_bits(0xADD10001)])
        quiet(sim.write, 10, from_bits(0xDEADBEEF))
        self.assertEqual(quiet(sim.read, 0) & 0xFFFFFFFF, 0xADD10001)
        self.assertEqual(quiet(sim.read, 10) & 0xFFFFFFFF, 0xDEADBEEF)

    def test_alu_matches_python_for_every_operation(self):
        rng = random.Random(1)
        edge = [0, 1, -1, 2**31 - 1, -(2**31)]
        pairs = [(a, b) for a in edge for b in edge]
        pairs += [(from_bits(rng.getrandbits(32)), from_bits(rng.getrandbits(32))) for _ in range(500)]
        for a, b in pairs:
            for op in (0, 1):
                for invert in (0, 1):
                    first = ~a if invert else a
                    want = first | b if op else first & b
                    got, zero = quiet(ALU().execute, a, b, op, invert)
                    self.assertEqual((got, zero), (want, int(want == 0)), (a, b, op, invert))


if __name__ == "__main__":
    unittest.main()
