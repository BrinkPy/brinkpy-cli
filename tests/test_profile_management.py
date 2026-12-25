import os
import tempfile
import unittest
from pathlib import Path

import typer
import yaml

from brinkpy.config.data_models import ReliabilityOptions
from brinkpy.utils.profile_management import construct_profile_models, save_yaml_profile, show_profile_rich


class TestRepairCorrelationName(unittest.TestCase):
    def test_old_name_use_nearest_correlation_still_loads(self):
        # Profiles written before the rename use use_nearest_correlation
        options = ReliabilityOptions.model_validate({"use_nearest_correlation": True})
        self.assertTrue(options.repair_correlation)
        self.assertIn("repair_correlation", options.model_dump())
        self.assertNotIn("use_nearest_correlation", options.model_dump())

    def test_new_profiles_use_repair_correlation(self):
        previous_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                os.chdir(temp_dir)
                save_yaml_profile("custom", "User-defined profile")
                profile_text = (Path(temp_dir) / "profiles" / "custom.yaml").read_text()
                self.assertIn("  repair_correlation: false", profile_text)
                self.assertNotIn("use_nearest_correlation", profile_text)
            finally:
                os.chdir(previous_cwd)


class TestProfileFormatting(unittest.TestCase):
    def test_save_yaml_profile_groups_reliability_options(self):
        previous_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                os.chdir(temp_dir)
                save_yaml_profile("custom", "User-defined profile")

                profile_path = Path(temp_dir) / "profiles" / "custom.yaml"
                profile_text = profile_path.read_text()

                self.assertIn("reliability_options:\n  # General\n  alpha_direction:", profile_text)
                self.assertIn("\n  # FORM\n  form_xtol:", profile_text)
                self.assertIn("\n  # Design\n  design_xtol:", profile_text)
                self.assertIn("\n  # SORM\n  sor_method:", profile_text)
                self.assertIn("\n  # Monte Carlo\n  mc_n:", profile_text)
                self.assertIn("\n  # Importance Sampling\n  is_method:", profile_text)

                loaded_profile = yaml.safe_load(profile_text)
                self.assertEqual(
                    [key for key in loaded_profile if key.endswith("_options")],
                    ["reliability_options", "lsf_plot_options", "rfad_plot_options", "reporting_options"],
                )
                self.assertEqual(loaded_profile["name"], "custom")
                self.assertEqual(loaded_profile["description"], "User-defined profile")
            finally:
                os.chdir(previous_cwd)


class TestPartialProfiles(unittest.TestCase):
    def test_missing_sections_and_options_take_defaults(self):
        models = construct_profile_models("p", {"name": "p", "reliability_options": {"mc_max_cv": 0.1}})
        reliability_options = models[4]
        self.assertEqual(reliability_options.mc_max_cv, 0.1)
        self.assertEqual(reliability_options.is_method, ReliabilityOptions().is_method)
        self.assertEqual(models[3].model_dump(), construct_profile_models("q", {})[3].model_dump())

    def test_empty_section_takes_defaults(self):
        models = construct_profile_models("p", {"lsf_plot_options": None})
        self.assertEqual(models[3].model_dump(), construct_profile_models("q", {})[3].model_dump())

    def test_misspelled_section_is_an_error(self):
        with self.assertRaises(typer.Exit):
            construct_profile_models("p", {"reliablity_options": {"mc_max_cv": 0.1}})

    def test_misspelled_option_is_an_error(self):
        with self.assertRaises(typer.Exit):
            construct_profile_models("p", {"reliability_options": {"mc_max_cvv": 0.1}})

    def test_profile_that_is_not_a_mapping_is_an_error(self):
        for data in (["reliability_options"], "reliability_options"):
            with self.assertRaises(typer.Exit):
                construct_profile_models("p", data)

    def test_empty_profile_file_takes_defaults(self):
        self.assertEqual(construct_profile_models("p", None)[4].model_dump(), ReliabilityOptions().model_dump())

    def test_show_partial_profile(self):
        previous_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                os.chdir(temp_dir)
                (Path(temp_dir) / "profiles").mkdir()
                (Path(temp_dir) / "profiles" / "p.yaml").write_text("reliability_options:\n  mc_max_cv: 0.1\nlsf_plot_options:\n")
                show_profile_rich("p")  # Doesn't raise
            finally:
                os.chdir(previous_cwd)

    def test_saved_result_profile_is_accepted(self):
        construct_profile_models("p", {"name": "p", "description": "d", "run_configuration": {}})


if __name__ == "__main__":
    unittest.main()


class TestShowRaw(unittest.TestCase):
    def test_raw_view_is_the_file_as_written(self):
        from typer.testing import CliRunner

        from brinkpy.brinkpy import app

        previous_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                os.chdir(temp_dir)
                profile_path = Path(temp_dir) / "profiles" / "custom.yaml"
                profile_path.parent.mkdir()
                profile_text = "# my notes\nname: custom\nreliability_options:\n  analysis_type: SORM\n"
                profile_path.write_text(profile_text)
                result = CliRunner().invoke(app, ["profile", "show", "custom", "--raw"])
                self.assertEqual(result.exit_code, 0, result.output)
                self.assertIn(profile_text, result.output)
                self.assertNotIn("OrderedDict", result.output)
            finally:
                os.chdir(previous_cwd)

    def test_raw_view_of_default_matches_a_new_profile(self):
        from brinkpy.utils.profile_management import load_profile_text

        previous_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                os.chdir(temp_dir)
                save_yaml_profile("default_copy", "Default configuration profile")
                new_text = (Path(temp_dir) / "profiles" / "default_copy.yaml").read_text()
                self.assertEqual(load_profile_text("default"), new_text.replace("default_copy", "default"))
                self.assertEqual(yaml.safe_load(load_profile_text("default"))["name"], "default")
            finally:
                os.chdir(previous_cwd)


class TestExistingProfileMessage(unittest.TestCase):
    def test_message_names_the_force_flag(self):
        from typer.testing import CliRunner

        from brinkpy.brinkpy import app

        previous_cwd = Path.cwd()
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                os.chdir(temp_dir)
                save_yaml_profile("custom", "User-defined profile")
                result = CliRunner().invoke(app, ["profile", "new", "custom"])
                self.assertNotEqual(result.exit_code, 0)
                self.assertIn("--force", result.output)
                self.assertNotIn("--overwrite", result.output)
            finally:
                os.chdir(previous_cwd)
