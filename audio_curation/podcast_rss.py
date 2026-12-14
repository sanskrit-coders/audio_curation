"""Generate podcast RSS 2.0 XML feeds from archive.org items.

Ported from the legacy Scala `podcastFromRequest` CLI in `sanskrit-coders/db-interface`.

Example CLI invocation::

    python -m audio_curation.podcast_rss \
        --request-json-path feeds/kn/requestJsons/melkote-scholars.json \
        --output-path auto-built-feeds/kn/melkote-scholars.rss
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field, replace
from email.utils import formatdate
import json
import logging
import os
from pathlib import Path
import re
import time
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape, quoteattr

try:
    from . import _core
except Exception:
    _core = None

log = logging.getLogger(__name__)

DEFAULT_LENGTH_SECS = 600
USER_AGENT = "audio_curation.podcast_rss/1.0 (+https://github.com/sanskrit-coders/audio_curation)"


def format_rfc2822(time_secs_1970: Optional[int] = None) -> str:
  """Format a Unix timestamp as an RFC 2822 date string (defaults to current time)."""
  ts = int(time_secs_1970) if time_secs_1970 else int(time.time())
  return formatdate(ts, usegmt=True)


def parse_length_secs(length_value: Any, default: int = DEFAULT_LENGTH_SECS) -> int:
  """Parse archive.org file duration strings (`SS`, `SS.ff`, `MM:SS`, `HH:MM:SS`) into seconds."""
  if _core is not None:
    try:
      if length_value is None:
        return int(_core.parse_length_secs_py(None, default))
      return int(_core.parse_length_secs_py(str(length_value), default))
    except Exception:
      pass
  if length_value is None:
    return default
  try:
    parts = list(reversed(str(length_value).strip().split(":")))
    if not parts or not parts[0]:
      return default
    total = int(float(parts[0]))
    if len(parts) > 1:
      total += int(parts[1]) * 60
    if len(parts) > 2:
      total += int(parts[2]) * 3600
    return max(0, total)
  except (ValueError, TypeError):
    log.warning("Failed to parse length %r; falling back to %ds.", length_value, default)
    return default


def encode_uri(url: str) -> str:
  """Percent-encode non-ASCII and unsafe characters in the path portion of a URL."""
  parsed = urlparse(url)
  encoded_path = quote(parsed.path, safe="/:@!$&'()*+,;=-._~%")
  return parsed._replace(path=encoded_path).geturl()


def _normalize_str_list(value: Any) -> List[str]:
  if value is None:
    return []
  if isinstance(value, str):
    return [value] if value else []
  if isinstance(value, Iterable):
    return [str(v) for v in value if v is not None and str(v)]
  return [str(value)]


def _dedup_preserve_order(values: Iterable[str]) -> List[str]:
  seen = set()
  result: List[str] = []
  for val in values:
    if val not in seen:
      seen.add(val)
      result.append(val)
  return result


@dataclass
class PodcastItem:
  title: str
  enclosure_url: str
  length_in_secs: int = DEFAULT_LENGTH_SECS
  description: Optional[str] = None
  short_description: Optional[str] = None
  time_secs_1970: int = 0
  itunes_category_code: Optional[int] = None
  ordinal: Optional[int] = None
  author: Optional[str] = None
  size_bytes: int = 1

  def __post_init__(self) -> None:
    if self.description is None:
      self.description = self.title
    if self.short_description is None:
      self.short_description = self.description[:150]
    self.enclosure_url = encode_uri(self.enclosure_url)
    if not self.size_bytes or self.size_bytes < 1:
      self.size_bytes = 1

  def format_duration(self) -> str:
    secs = max(0, int(self.length_in_secs))
    return f"{secs // 3600:02d}:{(secs // 60) % 60:02d}:{secs % 60:02d}"

  def to_xml(self) -> str:
    lines = [
        "    <item>",
        f"      <title>{escape(self.title)}</title>",
        f"      <description>{escape(self.description or '')}</description>",
        f"      <link>{escape(self.enclosure_url)}</link>",
        f"      <itunes:summary>{escape(self.description or '')}</itunes:summary>",
        f"      <itunes:subtitle>{escape(self.short_description or '')}</itunes:subtitle>",
    ]
    if self.author:
      lines.append(f"      <author>{escape(self.author)}</author>")
    if self.itunes_category_code is not None:
      lines.append(f"      <itunesu:category itunesu:code={quoteattr(str(self.itunes_category_code))}/>")
    lines.append(f"      <guid>{escape(self.enclosure_url)}</guid>")
    if self.ordinal is not None:
      lines.append(f"      <itunes:order>{self.ordinal}</itunes:order>")
    lines.append(
        f'      <enclosure url={quoteattr(self.enclosure_url)} type="audio/mpeg" length={quoteattr(str(self.size_bytes))}/>'
    )
    lines.append(f"      <itunes:duration>{self.format_duration()}</itunes:duration>")
    lines.append(f"      <pubDate>{escape(format_rfc2822(self.time_secs_1970))}</pubDate>")
    lines.append("    </item>")
    return "\n".join(lines)


@dataclass
class Podcast:
  title: str
  description: str
  image_url: str
  language_code: str
  publisher_email: str
  website_url: Optional[str] = None
  copyright: Optional[str] = None
  subtitle: Optional[str] = None
  publisher: Optional[str] = None
  author: Optional[str] = None
  time_secs_1970: Optional[int] = None
  keywords: List[str] = field(default_factory=list)
  items: List[PodcastItem] = field(default_factory=list)
  feed_url: Optional[str] = None
  is_explicit_yes_no: Optional[str] = None
  categories: List[str] = field(default_factory=lambda: ["Society & Culture"])

  def __post_init__(self) -> None:
    if self.publisher is None:
      self.publisher = self.publisher_email
    if self.author is None:
      self.author = self.publisher

  @classmethod
  def from_template_dict(cls, data: Dict[str, Any]) -> "Podcast":
    return cls(
        title=data.get("title", ""),
        description=data.get("description", ""),
        image_url=data.get("imageUrl", ""),
        language_code=data.get("languageCode", "en"),
        publisher_email=data.get("publisherEmail", ""),
        website_url=data.get("websiteUrl"),
        copyright=data.get("copyright"),
        subtitle=data.get("subtitle"),
        publisher=data.get("publisher"),
        author=data.get("author"),
        time_secs_1970=data.get("timeSecs1970"),
        keywords=list(data.get("keywords") or []),
        items=[],
        feed_url=data.get("feedUrl"),
        is_explicit_yes_no=data.get("isExplicitYesNo"),
        categories=list(data.get("categories") or ["Society & Culture"]),
    )

  @staticmethod
  def merge(podcast1: Optional["Podcast"], podcast2: Optional["Podcast"]) -> Optional["Podcast"]:
    if podcast2 is None or podcast1 is podcast2:
      return podcast1
    if podcast1 is None:
      return podcast2

    merged_time = max(podcast1.time_secs_1970 or 0, podcast2.time_secs_1970 or 0) or None
    authors: List[str] = []
    for a in (podcast1.author, podcast2.author):
      if a:
        authors.extend(part.strip() for part in a.split(",") if part.strip())
    merged_author = ", ".join(_dedup_preserve_order(authors)) if authors else podcast1.author

    explicit = podcast1.is_explicit_yes_no
    if podcast1.is_explicit_yes_no == "yes" or podcast2.is_explicit_yes_no == "yes":
      explicit = "yes"

    return replace(
        podcast1,
        time_secs_1970=merged_time,
        keywords=_dedup_preserve_order([*podcast1.keywords, *podcast2.keywords]),
        categories=_dedup_preserve_order([*podcast1.categories, *podcast2.categories]),
        author=merged_author,
        is_explicit_yes_no=explicit,
        items=[*podcast1.items, *podcast2.items],
    )

  def to_rss_xml(self) -> str:
    pub_date = format_rfc2822(self.time_secs_1970)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"'
        ' xmlns:itunesu="http://www.itunesu.com/feed" xmlns:atom="http://www.w3.org/2005/Atom">',
        "  <channel>",
    ]
    if self.feed_url:
      lines.append(
          f'    <atom:link href={quoteattr(self.feed_url)} rel="self" type="application/rss+xml"/>'
      )
    lines.extend([
        f"    <title>{escape(self.title)}</title>",
        f"    <description>{escape(self.description)}</description>",
        f"    <itunes:subtitle>{escape(self.subtitle or self.title)}</itunes:subtitle>",
        f"    <itunes:summary>{escape(self.description)}</itunes:summary>",
    ])
    if self.website_url:
      lines.append(f"    <link>{escape(self.website_url)}</link>")
    lines.append(f"    <language>{escape(self.language_code)}</language>")
    if self.copyright:
      lines.append(f"    <copyright>{escape(self.copyright)}</copyright>")
    lines.extend([
        f"    <lastBuildDate>{escape(pub_date)}</lastBuildDate>",
        f"    <pubDate>{escape(pub_date)}</pubDate>",
        f"    <webMaster>{escape(self.publisher or self.publisher_email)}</webMaster>",
        f"    <itunes:author>{escape(self.author or self.publisher or self.publisher_email)}</itunes:author>",
        "    <itunes:owner>",
        f"      <itunes:name>{escape(self.publisher or self.publisher_email)}</itunes:name>",
        f"      <itunes:email>{escape(self.publisher_email)}</itunes:email>",
        "    </itunes:owner>",
        "    <image>",
        f"      <url>{escape(self.image_url)}</url>",
        f"      <title>{escape(self.title)}</title>",
    ])
    if self.website_url:
      lines.append(f"      <link>{escape(self.website_url)}</link>")
    lines.extend([
        "    </image>",
        f"    <itunes:image href={quoteattr(self.image_url)}/>",
    ])
    if self.is_explicit_yes_no:
      lines.append(f"    <itunes:explicit>{escape(self.is_explicit_yes_no)}</itunes:explicit>")
    for category in self.categories:
      lines.append(f"    <itunes:category text={quoteattr(category)}/>")
    lines.append(f"    <itunes:keywords>{escape(','.join(self.keywords))}</itunes:keywords>")

    # Order episodes newest-first so podcast players that follow feed order show latest first.
    sorted_items = sorted(self.items, key=lambda item: item.time_secs_1970, reverse=True)
    for item in sorted_items:
      lines.append(item.to_xml())

    lines.extend([
        "  </channel>",
        "</rss>",
        "",
    ])
    return "\n".join(lines)


def file_info_to_podcast_item(
    file_info: Dict[str, Any],
    identifier: str,
    publish_time: Optional[int] = None,
) -> PodcastItem:
  name = file_info["name"]
  album_tag = (file_info.get("album") or "").strip()
  file_title = (file_info.get("title") or name).strip()
  artist = (file_info.get("artist") or "").strip()
  final_title = " ".join(part for part in (album_tag, file_title, artist) if part)

  if publish_time is not None:
    time_secs = int(publish_time)
  else:
    try:
      time_secs = int(file_info.get("mtime") or 0)
    except (ValueError, TypeError):
      time_secs = 0

  try:
    size_bytes = int(file_info.get("size") or 1)
  except (ValueError, TypeError):
    size_bytes = 1

  return PodcastItem(
      title=final_title,
      enclosure_url=f"https://archive.org/download/{identifier}/{name}",
      length_in_secs=parse_length_secs(file_info.get("length")),
      time_secs_1970=time_secs,
      author=artist or None,
      size_bytes=size_bytes,
  )


def archive_item_to_podcast(
    item_data: Dict[str, Any],
    file_pattern: str,
    podcast_template: Podcast,
    use_archive_order: bool = True,
) -> Podcast:
  metadata = item_data.get("metadata") or {}
  identifier = metadata.get("identifier", "")
  item_url = f"https://archive.org/details/{identifier}"

  website_url = podcast_template.website_url or item_url

  creator = metadata.get("creator")
  if isinstance(creator, list):
    creator = ", ".join(str(c) for c in creator if c)
  uploader = metadata.get("uploader")
  item_author = creator or (uploader.split("@", 1)[0] if isinstance(uploader, str) and uploader else None)
  author = podcast_template.author or item_author or podcast_template.publisher

  meta_title = metadata.get("title")
  if isinstance(meta_title, list):
    meta_title = " ".join(str(t) for t in meta_title if t)
  title = podcast_template.title or meta_title or identifier

  meta_desc = metadata.get("description") or ""
  if isinstance(meta_desc, list):
    meta_desc = "\n".join(str(d) for d in meta_desc if d)
  description = (
      podcast_template.description
      or f"A podcast created using audio_curation from the archive item: {item_url}, with description:\n{meta_desc}."
  )

  pattern = re.compile(file_pattern)
  files = item_data.get("files") or []
  matched_files = [
      f for f in files
      if isinstance(f, dict) and f.get("name") and pattern.fullmatch(f["name"])
  ]

  item_publish_time: Optional[int] = None
  if not matched_files:
    log.error("Did not get any item files for %s matching %r!", identifier, file_pattern)
  elif podcast_template.time_secs_1970 is not None:
    item_publish_time = int(podcast_template.time_secs_1970)
  else:
    item_publish_time = max(int(f.get("mtime") or 0) for f in matched_files)

  sorted_files = sorted(matched_files, key=lambda f: f["name"])
  items = [
      file_info_to_podcast_item(
          file_info=f,
          identifier=identifier,
          publish_time=(item_publish_time + idx) if (use_archive_order and item_publish_time is not None) else None,
      )
      for idx, f in enumerate(sorted_files)
  ]

  keywords = _dedup_preserve_order([
      *podcast_template.keywords,
      *_normalize_str_list(metadata.get("subject")),
  ])

  return replace(
      podcast_template,
      title=title,
      description=description,
      website_url=website_url,
      author=author,
      time_secs_1970=item_publish_time,
      keywords=keywords,
      items=items,
  )


def fetch_json(path_or_url: str, timeout: int = 60, retries: int = 3) -> Dict[str, Any]:
  parsed = urlparse(path_or_url)
  if parsed.scheme in ("http", "https"):
    last_err: Optional[Exception] = None
    for attempt in range(retries):
      try:
        req = Request(path_or_url, headers={"User-Agent": USER_AGENT})
        with urlopen(req, timeout=timeout) as resp:
          return json.loads(resp.read().decode("utf-8"))
      except Exception as exc:
        last_err = exc
        if attempt + 1 < retries:
          time.sleep(2 ** attempt)
    assert last_err is not None
    raise last_err
  return json.loads(Path(path_or_url).read_text(encoding="utf-8"))


def fetch_archive_metadata(archive_id: str, timeout: int = 60) -> Dict[str, Any]:
  uri = f"https://archive.org/metadata/{archive_id}"
  log.info("Connecting to %s", uri)
  return fetch_json(uri, timeout=timeout)


@dataclass
class ArchivePodcastRequest:
  archive_ids: List[str]
  file_pattern: str
  podcast_template: Podcast
  use_archive_order: bool = True

  @classmethod
  def from_dict(cls, data: Dict[str, Any]) -> "ArchivePodcastRequest":
    return cls(
        archive_ids=list(data["archiveIds"]),
        use_archive_order=bool(data.get("useArchiveOrder", True)),
        file_pattern=data.get("filePattern", r".*\.mp3"),
        podcast_template=Podcast.from_template_dict(data.get("podcastTemplate") or {}),
    )

  @classmethod
  def from_path_or_url(cls, path_or_url: str) -> "ArchivePodcastRequest":
    return cls.from_dict(fetch_json(path_or_url))

  def get_podcast(
      self,
      fetcher: Optional[Callable[[str], Dict[str, Any]]] = None,
  ) -> Podcast:
    fetch_fn = fetcher or fetch_archive_metadata
    final_podcast: Optional[Podcast] = None
    for archive_id in self.archive_ids:
      item_data = fetch_fn(archive_id)
      podcast = archive_item_to_podcast(
          item_data=item_data,
          file_pattern=self.file_pattern,
          podcast_template=self.podcast_template,
          use_archive_order=self.use_archive_order,
      )
      final_podcast = Podcast.merge(final_podcast, podcast)
    if final_podcast is None:
      return replace(self.podcast_template, items=[])
    return final_podcast


def generate_podcast_feed(
    request_json_path: str,
    output_path: str,
    fetcher: Optional[Callable[[str], Dict[str, Any]]] = None,
) -> Path:
  request = ArchivePodcastRequest.from_path_or_url(request_json_path)
  podcast = request.get_podcast(fetcher=fetcher)
  out = Path(output_path)
  if out.parent and str(out.parent) != ".":
    out.parent.mkdir(parents=True, exist_ok=True)
  out.write_text(podcast.to_rss_xml(), encoding="utf-8")
  return out


def build_arg_parser() -> argparse.ArgumentParser:
  parser = argparse.ArgumentParser(
      prog="python -m audio_curation.podcast_rss",
      description="Generate an RSS 2.0 podcast feed from an ArchivePodcastRequest JSON file.",
  )
  parser.add_argument(
      "--request-json-path",
      "--requestJsonPath",
      dest="request_json_path",
      required=True,
      help="Path or URL to the ArchivePodcastRequest JSON file.",
  )
  parser.add_argument(
      "--output-path",
      "--outputPath",
      dest="output_path",
      required=True,
      help="Destination path for the generated RSS XML file.",
  )
  return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
  logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
  args_list = list(argv) if argv is not None else None
  if args_list and args_list[0] == "podcastFromRequest":
    args_list = args_list[1:]
  elif args_list is None:
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "podcastFromRequest":
      args_list = sys.argv[2:]
  args = build_arg_parser().parse_args(args_list)
  generate_podcast_feed(
      request_json_path=args.request_json_path,
      output_path=args.output_path,
  )
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
