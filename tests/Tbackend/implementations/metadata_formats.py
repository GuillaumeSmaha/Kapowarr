import unittest
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from backend.implementations import metadata_formats


class ExportIssueMetadataCommitOrder(unittest.TestCase):
    def test_commit_releases_db_before_processing_files(self):
        order = []
        volume_data = MagicMock()
        volume_data.id = 7

        with TemporaryDirectory() as volume_folder, patch.object(
            metadata_formats, '_build_comicinfo', return_value='<ComicInfo/>'
        ), patch.object(
            metadata_formats.FilesDB,
            'update_size',
            side_effect=lambda filepath: order.append('update_size')
        ), patch.object(
            metadata_formats,
            'commit',
            side_effect=lambda: order.append('commit')
        ), patch.object(
            metadata_formats,
            'mass_process_files',
            side_effect=lambda *args, **kwargs: order.append('process')
        ):
            metadata_formats.export_issue_metadata(
                volume_folder, volume_data, [], {}
            )

        self.assertEqual(order, ['update_size', 'commit', 'process'])
