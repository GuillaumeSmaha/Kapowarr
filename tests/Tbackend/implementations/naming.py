import unittest
from os.path import join
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import Union
from unittest.mock import patch

from backend.base.definitions import SpecialVersion, VolumeData
from backend.implementations.naming import (_fill_format,
                                            _get_base_naming_keys,
                                            same_name_indexing)


def build_volume_data(
    title: str,
    year: Union[int, None] = 2012
) -> VolumeData:
    return VolumeData(
        id=0,
        comicvine_id=1,
        title=title,
        alt_title=None,
        custom_title=False,
        include_year_in_title=False,
        year=year,
        volume_number=1,
        description='',
        site_url='',
        publisher='Marvel',
        monitored=True,
        monitor_new_issues=True,
        root_folder=1,
        folder='',
        custom_folder=False,
        special_version=SpecialVersion.NORMAL,
        special_version_locked=False,
        last_cv_fetch=0
    )


class SeriesNameOptionalYear(unittest.TestCase):
    def setUp(self):
        settings_values = SimpleNamespace(
            volume_padding=2,
            replace_illegal_characters=False
        )
        self.settings = patch(
            'backend.implementations.naming.Settings',
            return_value=SimpleNamespace(
                sv=SimpleNamespace(replace_illegal_characters=False),
                get_settings=lambda: settings_values
            )
        )
        self.settings.start()

    def tearDown(self):
        self.settings.stop()

    def test_series_name_never_contains_year(self):
        keys = _get_base_naming_keys(build_volume_data('Ultimate Spider-Man'))
        self.assertEqual(keys.series_name, 'Ultimate Spider-Man')
        self.assertEqual(
            keys.series_name_optional_year, 'Ultimate Spider-Man (2012)'
        )

    def test_optional_year_is_omitted_without_year(self):
        keys = _get_base_naming_keys(
            build_volume_data('Ultimate Spider-Man', None)
        )
        self.assertEqual(keys.series_name_optional_year, 'Ultimate Spider-Man')

    def test_clean_series_name_optional_year(self):
        keys = _get_base_naming_keys(build_volume_data('The Boys'))
        self.assertEqual(keys.clean_series_name, 'Boys, The')
        self.assertEqual(
            keys.clean_series_name_optional_year, 'Boys (2012), The'
        )

    def test_optional_year_key_in_format(self):
        keys = _get_base_naming_keys(build_volume_data('Ultimate Spider-Man'))
        result = _fill_format(
            '{series_name_optional_year} v{volume_number}', keys
        )
        self.assertEqual(result, 'Ultimate Spider-Man (2012) v01')

    def test_series_name_key_keeps_typed_year(self):
        keys = _get_base_naming_keys(
            build_volume_data('Ultimate Spider-Man (2012)'))
        result = _fill_format(
            '{series_name} v{volume_number}', keys
        )
        self.assertEqual(result, 'Ultimate Spider-Man (2012) v01')


class SameNameIndexing(unittest.TestCase):
    def test_collision_in_nonexistent_folder(self):
        with TemporaryDirectory() as temporary_folder:
            volume_folder = join(temporary_folder, 'new-volume')
            destination = join(volume_folder, 'name.cbz')
            planned_renames = {
                join(temporary_folder, 'first.cbz'): destination,
                join(temporary_folder, 'second.cbz'): destination
            }

            result = same_name_indexing(volume_folder, planned_renames)

            self.assertIs(result, planned_renames)
            self.assertEqual(
                list(result.values()),
                [destination, join(volume_folder, 'name (1).cbz')]
            )
