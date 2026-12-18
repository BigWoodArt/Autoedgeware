"""Right-click editing of the four built-in intensity presets: only changed values are kept, and the engine uses them."""
import unittest

from core import preset_overrides
from core.engine_overrides import effective_cfg
from gui.theme import INTENSITY_PRESETS

NAME, BASE = INTENSITY_PRESETS[0]


def _shown(**changes):
    raw = preset_overrides.display_values(BASE, {})
    raw.update(changes)
    return raw


class Parse(unittest.TestCase):
    def test_untouched_fields_give_no_edits(self):
        self.assertEqual(preset_overrides.parse(BASE, _shown()), ({}, []))

    def test_built_in_values_below_the_custom_minimum_are_not_rejected(self):
        self.assertEqual(BASE["movingSpeed"], 0)          # custom's minimum is 1; untouched means untouched
        self.assertEqual(preset_overrides.parse(BASE, _shown())[1], [])

    def test_changes_are_stored_in_engine_units(self):
        edits, errors = preset_overrides.parse(BASE, _shown(delay="2.5", popupMod="80", singleMode=False))
        self.assertEqual(errors, [])
        self.assertEqual(edits, {"delay": 2500, "popupMod": 80, "singleMode": 0})

    def test_bad_input_is_reported(self):
        _edits, errors = preset_overrides.parse(BASE, _shown(delay="0.1", popupMod="abc"))
        self.assertEqual(len(errors), 2)

    def test_setting_a_value_back_to_the_built_in_removes_the_edit(self):
        self.assertEqual(preset_overrides.parse(BASE, _shown(popupMod=str(BASE["popupMod"]))), ({}, []))


class Engine(unittest.TestCase):
    def test_edits_reach_the_engine_and_other_values_stay(self):
        settings = {"edgeware_cfg_name": NAME, "preset_overrides": {NAME: {"delay": 2500, "popupMod": 80}}}
        cfg = effective_cfg(settings, INTENSITY_PRESETS)
        self.assertEqual((cfg["delay"], cfg["popupMod"]), (2500, 80))
        self.assertEqual(cfg["vidMod"], BASE["vidMod"])

    def test_edits_to_one_preset_do_not_touch_another(self):
        other_name, other = INTENSITY_PRESETS[2]
        settings = {"edgeware_cfg_name": other_name, "preset_overrides": {NAME: {"delay": 2500}}}
        self.assertEqual(effective_cfg(settings, INTENSITY_PRESETS)["delay"], other["delay"])

    def test_unknown_keys_in_a_saved_file_are_ignored(self):
        settings = {"edgeware_cfg_name": NAME, "preset_overrides": {NAME: {"bogus": 1, "delay": 4000}}}
        cfg = effective_cfg(settings, INTENSITY_PRESETS)
        self.assertNotIn("bogus", cfg)
        self.assertEqual(cfg["delay"], 4000)

    def test_no_edits_means_the_built_in_preset(self):
        self.assertEqual(effective_cfg({"edgeware_cfg_name": NAME}, INTENSITY_PRESETS)["delay"], BASE["delay"])


if __name__ == "__main__":
    unittest.main()
