"""Compare the drawing sections, parts tray and Home set stock as complete belts."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main

import count_guide
import guidefiles


def belt(step, offset=0):
    return [(offset+i+1, step, '53992k01' if i < 24 else '53992k02', 256, (offset+i,))
            for i in range(36)]


class TrackCounts(TestCase):
    def test_placements_and_trays(self):
        model = belt(1) + belt(2, 36)
        reader = {'steps': [{'parts': {'53992-256': 1}}] * 2}
        summary, findings = guidefiles.check_counts(model, reader, str, '31313')
        self.assertFalse(findings)
        self.assertTrue(summary.startswith('2 parts,'))
        with TemporaryDirectory() as directory:
            source = Path(directory)/'model.ldr'
            source.write_text('0 STEP\n'.join(
                ''.join(f'1 256 {n} 0 0 1 0 0 0 1 0 0 0 1 {part}.dat\n'
                        for n, _, part, _, _ in belt(step)) for step in (1, 2)))
            self.assertEqual(count_guide.steps(str(source)), [{'53992': 1}]*2)

    def test_partial_or_mixed_belts_do_not_match(self):
        partials = (belt(1)[:-1], belt(1)[:24]+belt(2)[24:],
                    belt(1)[:-1]+[(36, 1, '53992k02', 0, (35,))],
                    belt(1)[:-1]+[(36, 1, '53992k01', 256, (35,))])
        for rows in partials:
            reader = {'steps': [{'parts': {'53992-256': 1}}, {}]}
            _, findings = guidefiles.check_counts(rows, reader, str, '31313')
            self.assertIn('FAULT', [row[0] for row in findings])

    def test_multiple_and_duplicate(self):
        rows = belt(1) + belt(1, 36) + belt(1, 72)
        summary, findings = guidefiles.check_counts(rows, None, str, '31313')
        self.assertTrue(summary.startswith('3 parts,'))
        self.assertIn('1 more', findings[0][2])
        _, findings = guidefiles.check_counts(belt(1)*2, None, str, '31313')
        self.assertEqual(len(findings), 36)


if __name__ == '__main__':
    main()
