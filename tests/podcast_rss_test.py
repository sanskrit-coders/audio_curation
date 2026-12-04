import json
import xml.etree.ElementTree as ET

from audio_curation import podcast_rss


SAMPLE_ARCHIVE_ITEMS = {
    "item_a": {
        "metadata": {
            "identifier": "item_a",
            "title": "Item A Title",
            "description": "Item A desc",
            "creator": "Author A",
            "subject": ["sanskrit", "vedanta"],
        },
        "files": [
            {
                "name": "02_second talk.mp3",
                "mtime": "1700000100",
                "size": "2048",
                "length": "01:02:03",
                "album": "AlbumA",
                "title": "Second Talk",
                "artist": "Speaker A",
            },
            {
                "name": "01_first.mp3",
                "mtime": "1700000000",
                "size": "1024",
                "length": "125.4",
            },
            {
                "name": "notes.txt",
                "mtime": "1700000200",
                "size": "50",
            },
        ],
    },
    "item_b": {
        "metadata": {
            "identifier": "item_b",
            "title": "Item B Title",
            "uploader": "uploader_b@example.com",
            "subject": "vedanta",
        },
        "files": [
            {
                "name": "03_third.mp3",
                "mtime": "1700000500",
                "size": "4096",
                "length": "30:58",
            },
        ],
    },
}


def test_parse_length_secs():
  assert podcast_rss.parse_length_secs("608.9") == 608
  assert podcast_rss.parse_length_secs("30:58") == 30 * 60 + 58
  assert podcast_rss.parse_length_secs("1:02:03") == 3600 + 120 + 3
  assert podcast_rss.parse_length_secs("invalid") == podcast_rss.DEFAULT_LENGTH_SECS
  assert podcast_rss.parse_length_secs(None) == podcast_rss.DEFAULT_LENGTH_SECS


def test_generate_podcast_feed_merges_items_and_outputs_valid_rss(tmp_path):
  req_path = tmp_path / "req.json"
  out_path = tmp_path / "nested" / "feed.rss"
  req_path.write_text(
      json.dumps({
          "archiveIds": ["item_a", "item_b"],
          "useArchiveOrder": True,
          "filePattern": r".*\.mp3",
          "podcastTemplate": {
              "title": "Melkote & Friends <Test>",
              "description": "Lectures & talks",
              "imageUrl": "https://example.org/img.jpg",
              "languageCode": "kn",
              "publisherEmail": "podcast@example.org",
              "author": "Scholars",
              "isExplicitYesNo": "no",
              "categories": ["Society & Culture"],
          },
      }),
      encoding="utf-8",
  )

  podcast_rss.generate_podcast_feed(
      request_json_path=str(req_path),
      output_path=str(out_path),
      fetcher=lambda aid: SAMPLE_ARCHIVE_ITEMS[aid],
  )

  root = ET.parse(out_path).getroot()
  assert root.tag == "rss"
  channel = root.find("channel")
  assert channel is not None
  assert channel.findtext("title") == "Melkote & Friends <Test>"
  assert channel.findtext("language") == "kn"
  assert channel.findtext("link") == "https://archive.org/details/item_a"

  ns = {"itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd"}
  assert channel.findtext("itunes:keywords", namespaces=ns) == "sanskrit,vedanta"

  items = channel.findall("item")
  assert len(items) == 3
  # Ordered newest-first: item_b (mtime 1700000500), then item_a 02_second (1700000101), then 01_first (1700000100)
  assert items[0].findtext("title") == "03_third.mp3"
  assert items[0].findtext("itunes:duration", namespaces=ns) == "00:30:58"
  assert items[1].findtext("title") == "AlbumA Second Talk Speaker A"
  assert items[1].findtext("itunes:duration", namespaces=ns) == "01:02:03"
  assert items[1].find("enclosure").attrib["url"] == "https://archive.org/download/item_a/02_second%20talk.mp3"
  assert items[1].find("enclosure").attrib["length"] == "2048"
  assert items[2].findtext("title") == "01_first.mp3"
  assert items[2].findtext("itunes:duration", namespaces=ns) == "00:02:05"


def test_cli_accepts_legacy_camel_case_and_subcommand(tmp_path, monkeypatch):
  req_path = tmp_path / "req.json"
  out_path = tmp_path / "out.rss"
  req_path.write_text(
      json.dumps({
          "archiveIds": ["item_b"],
          "filePattern": r".*\.mp3",
          "podcastTemplate": {
              "title": "CLI Test",
              "description": "Desc",
              "imageUrl": "https://example.org/img.jpg",
              "languageCode": "en",
              "publisherEmail": "a@b.org",
          },
      }),
      encoding="utf-8",
  )
  monkeypatch.setattr(podcast_rss, "fetch_archive_metadata", lambda aid: SAMPLE_ARCHIVE_ITEMS[aid])

  rc = podcast_rss.main([
      "podcastFromRequest",
      "--requestJsonPath", str(req_path),
      "--outputPath", str(out_path),
  ])
  assert rc == 0
  root = ET.parse(out_path).getroot()
  assert len(root.findall("./channel/item")) == 1
