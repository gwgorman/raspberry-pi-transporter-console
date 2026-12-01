import unittest

from dmx_lighting import BLACKOUT, ParScene, Universe, WARM_AMBER, TRANSMIT_CHANNELS, PAR_ADDRESSES


class ParSceneTests(unittest.TestCase):
    def test_static_scene_forces_strobe_and_program_off(self):
        self.assertEqual(ParScene(999, 12, -3, 44).channels(), (255, 12, 0, 44, 0, 0))

    def test_known_scenes_do_not_enable_effect_channels(self):
        self.assertEqual(BLACKOUT.channels()[4:], (0, 0))
        self.assertEqual(WARM_AMBER.channels()[4:], (0, 0))


class UniverseTests(unittest.TestCase):
    def test_par_mapping_at_both_installation_addresses(self):
        universe = Universe()
        scene = ParScene(40, 255, 80, 10)
        universe.set_par(1, scene)
        universe.set_par(7, scene)
        frame = universe.snapshot()
        self.assertEqual(frame[0], 0)
        self.assertEqual(frame[1:7], bytes(scene.channels()))
        self.assertEqual(frame[7:13], bytes(scene.channels()))

    def test_blackout_clears_every_channel(self):
        universe = Universe()
        universe.set_par(1, WARM_AMBER)
        universe.set_par(7, WARM_AMBER)
        universe.blackout()
        self.assertEqual(universe.snapshot(), bytes(TRANSMIT_CHANNELS+1))

    def test_explicit_full_universe_and_atomic_fixture_update(self):
        universe=Universe(512);universe.set_pars(PAR_ADDRESSES,WARM_AMBER)
        self.assertEqual(len(universe.snapshot()),513)
        self.assertEqual(universe.snapshot()[1:7],universe.snapshot()[7:13])

    def test_rejects_out_of_range_fixture(self):
        universe = Universe()
        with self.assertRaises(ValueError):
            universe.set_par(0, WARM_AMBER)
        with self.assertRaises(ValueError):
            universe.set_par(508, WARM_AMBER)


if __name__ == "__main__":
    unittest.main()
