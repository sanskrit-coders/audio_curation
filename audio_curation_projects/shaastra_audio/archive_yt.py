
import argparse
import logging
import os
import pprint
import subprocess

import regex

from audio_curation import audio_repo
from audio_curation import archive_utility as audio_archive_utility
from curation_utils import archive_utility
from audio_utils import mp3_utility
from audio_curation.scraping import youtube

ARCHIVE_BASE = "/media/vvasuki/vData/audio/curation/archive"
YT_BASE = "/media/vvasuki/vData/audio/curation/archive/yt-curation"
DESCRIPTION_BASE = """
श्रवणसौकर्याय-रक्ष्यमाणम् अत्र।  
भवद्योगदानं‌ काङ्क्ष्यते - https://sanskrit.github.io/groups/dyuganga/projects/audio/
"""

SHRII_VAISHNAVA_CHANNELS = [
    "@Noolaatti",
    "@DesikanAdiyar",
    "@APNSWAMI",
    "@parankushacharinstituteofvedic",
    "@desikadaily",
    "@SriNrusimhaPriya",
    "@Ramayanaforus",
    "@gspk",
    "@ramanujadaya8750",
    "@nArAyaNAchArya",
    "@acharyapaduka",
    "@Bhakthamrutham",
    "@melkotescholars7277",
]

def shrii_vaishnava(actions=["download", "upload"], channel_pattern=".*"):

  if regex.match(channel_pattern, "@Noolaatti"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@Noolaatti/videos", dest_dir=os.path.join(YT_BASE, "Noolaatti"), postprocessor_args={"metadata": {"albumartist": "Noolaatti"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="Noolaatti_YT", dir_path=os.path.join(YT_BASE, "Noolaatti"), metadata={"title": "Noolaatti talks", "description": "Noolaatti-भाषणानि\n\n" + DESCRIPTION_BASE})


  # https://www.youtube.com/@DesikanAdiyar
  if regex.match(channel_pattern, "@DesikanAdiyar"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@DesikanAdiyar/videos", dest_dir=os.path.join(YT_BASE, "DesikanAdiyar"), postprocessor_args={"metadata": {"albumartist": "देशिक-दासाः"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="DesikanAdiyar_YT", dir_path=os.path.join(YT_BASE, "DesikanAdiyar"), metadata={"title": "DesikanAdiyar talks", "description": "DesikanAdiyar-भाषणानि\n\n" + DESCRIPTION_BASE})

  if regex.match(channel_pattern, "@APNSWAMI"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@APNSWAMI/videos", dest_dir=os.path.join(YT_BASE, "APN"), postprocessor_args={"metadata": {"albumartist": "अनन्त-पद्माचार्यः"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="APN_YT", dir_path=os.path.join(YT_BASE, "APN"), metadata={"title": "APN talks", "description": "अनन्त-पद्मनाभाचार्य-भाषणानि\n\n" + DESCRIPTION_BASE})

  if regex.match(channel_pattern, "@parankushacharinstituteofvedic"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@parankushacharinstituteofvedic/videos", dest_dir=os.path.join(YT_BASE, "PISV"), postprocessor_args={"metadata": {"albumartist": "pisvTalks"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="pisvTalks", dir_path=os.path.join(YT_BASE, "PISV"), metadata={"title": "PISV Talks", "description": "पराङ्कुशाचार्य-वैदिक-शोध-संस्था-धारा-भाषणानि\n\n" + DESCRIPTION_BASE})


  if regex.match(channel_pattern, "@desikadaily"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@desikadaily/videos", dest_dir=os.path.join(YT_BASE, "deshika-daily"), postprocessor_args={"metadata": {"albumartist": "deshika-daily"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="deshika-daily", dir_path=os.path.join(YT_BASE, "deshika-daily"), metadata={"title": "deshika-daily talks", "description": "देशिक-दैनिक-धारा-भाषणानि\n\n" + DESCRIPTION_BASE})

  if regex.match(channel_pattern, "@SriNrusimhaPriya"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@SriNrusimhaPriya/videos", dest_dir=os.path.join(YT_BASE, "nRsiMha-priya"), postprocessor_args={"metadata": {"albumartist": "nRsiMha-priya"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="nRsiMha-priya", dir_path=os.path.join(YT_BASE, "nRsiMha-priya"), metadata={"title": "nRsiMha-priya talks", "description": "नृसिंह-प्रिय-धारा-भाषणानि\n\n" + DESCRIPTION_BASE})

  if regex.match(channel_pattern, "@Ramayanaforus"):
    if "download" in actions:
      pass
      # youtube.get_all(url="https://www.youtube.com/@Ramayanaforus/videos", dest_dir=os.path.join(YT_BASE, "duShyanth-shrIdhar-talks"), postprocessor_args={"metadata": {"albumartist": "dushyanth shrIdhar"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="duShyanth-shrIdhar-talks", dir_path=os.path.join(YT_BASE, "duShyanth-shrIdhar-talks"))


  if regex.match(channel_pattern, "@gspk"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@gspk/videos", dest_dir=os.path.join(YT_BASE, "gspk_stotra-pArAyaNa-kainkaryam"), postprocessor_args={"metadata": {"albumartist": "GSPK"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="gspk_stotra-pArAyaNa-kainkaryam", dir_path=os.path.join(YT_BASE, "gspk_stotra-pArAyaNa-kainkaryam"))

  if regex.match(channel_pattern, "@ramanujadaya8750"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@ramanujadaya8750/videos", dest_dir=os.path.join(YT_BASE, "rAmAnuja-dayA"), postprocessor_args={"metadata": {"albumartist": "rAmAnuja-dayA"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="rAmAnuja-dayA-audio", dir_path=os.path.join(YT_BASE, "rAmAnuja-dayA"))


  # archive_utility.update_item(item_id="tattva-muktA-kalApaH_ALvAr", dir_path=os.path.join(YT_BASE, "tattva-muktA-kalApaH_ALvAr"), metadata={"title": "tattva-muktA-kalApaH - ALvAr", "description": "तत्त्व-मुक्ता-कलापः - आळ्वार्-पाठः\n\n" + DESCRIPTION_BASE})

  if regex.match(channel_pattern, "@nArAyaNAchArya"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/playlist?list=PLFLowj4VMohUI_zCFA0ZadHDEARgm8J7B", dest_dir=os.path.join(YT_BASE, "nArAyaNAchArya/mbh"), postprocessor_args={"metadata": {"albumartist": "KS nArAyaNAchArya"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="nArAyaNAchArya_mbh", dir_path=os.path.join(YT_BASE, "nArAyaNAchArya/mbh"), metadata={"title": "nArAyaNAchArya MBh talks", "description": "नारायणाचार्य-भाषणानि\n\n" + DESCRIPTION_BASE})

  if regex.match(channel_pattern, "@acharyapaduka"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@acharyapaduka/videos", dest_dir=os.path.join(YT_BASE, "acharyapaduka"), postprocessor_args={"metadata": {"albumartist": "AchArya-pAdukA"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="AchAryapAdukA_YT", dir_path=os.path.join(YT_BASE, "acharyapaduka"), metadata={"title": "acharyapaduka talks", "description": "आचार्य-पादुका-धारा-भाषणानि\n\n" + DESCRIPTION_BASE})

  if regex.match(channel_pattern, "@Bhakthamrutham"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@Bhakthamrutham/videos", dest_dir=os.path.join(YT_BASE, "bhaktAmRtam"), postprocessor_args={"metadata": {"albumartist": "bhaktAmRta-shrInidhiH"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="bhaktAmRtam_YT", dir_path=os.path.join(YT_BASE, "bhaktAmRtam"), metadata={"title": "bhaktAmRtam talks", "description": "भक्तामृत-धारा-भाषणानि\n\n" + DESCRIPTION_BASE})

  if regex.match(channel_pattern, "@melkotescholars7277"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/@melkotescholars7277", dest_dir=os.path.join(YT_BASE, "melkote-scholars"), postprocessor_args={"metadata": {"albumartist": "Melkote Scholars"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="melkote-scholars_YT", dir_path=os.path.join(YT_BASE, "melkote-scholars"), metadata={"title": "Melkote Scholars talks", "mediatype": "audio", "collection": "opensource_audio", "description": "मेलुकोटे-विद्वद्-भाषणानि\n\n" + DESCRIPTION_BASE})
  pass


def shrii_vaishnava_playlists(actions=["download", "upload"], playlist_pattern=".*"):
  if regex.match(playlist_pattern, "sahasra-nAma_venkaTesh"):
    if "download" in actions:
      youtube.get_all(url="https://www.youtube.com/playlist?list=PLZOtgrSp1tzDpF-yqTRcib5F_dlMwccZ8", dest_dir=os.path.join(YT_BASE, "venkaTesh/sahasranAma"), postprocessor_args={"metadata": {"albumartist": "venkaTesh", "album": "sahasra-nAma"}})
    if "upload" in actions:
      archive_utility.update_item(item_id="sahasra-nAma_venkaTesh", dir_path=os.path.join(YT_BASE, "venkaTesh/sahasranAma"), metadata={"title": "venkaTesh on sahasra-nAma", "description": "सहस्रनामसु वेङ्कटेशः\n\n" + DESCRIPTION_BASE})



def naaTTeri(dry_run=False):
  archive_id = "natteri-guru-paramparA_tamiL"
  base_dir = os.path.join(ARCHIVE_BASE, "nATTeri")
  item = audio_archive_utility.ArchiveAudioItem(archive_id=archive_id, repo_base=base_dir)
  # archive_audio_item.update_metadata(metadata=metadata)
  # item.download_original_files(destination_dir=base_dir)
  item.update_from_dir(dry_run=dry_run)
  # item.delete_unaccounted_for_files(all_files_or_dir=base_dir, dry_run=dry_run)
  # item.delete_matching(pattern=".*.mp3.*", dry_run=dry_run)


def dhaarmika_lectures():
  pass
  # archive_utility.update_item(item_id="GIPA_gokhale-institute-talks", dir_path=os.path.join(YT_BASE, "GIPA"))
  # archive_utility.update_item(item_id="pparikh-talks", dir_path=os.path.join(YT_BASE, "prashAnt-pArikh"), metadata={"title": "P Parikh interviews", "description": "Source: Prashant Parikh's YT channel\n\n" + DESCRIPTION_BASE})
  # yt-dlp --continue --no-overwrites --extract-audio --audio-format mp3 -o "ST_%(upload_date)s_%(title).50s.%(ext)s" https://www.youtube.com/channel/UC3nhAUpe7aBm1rFCBgoWWcA/videos --playlist-reverse --restrict-filenames   --add-metadata --postprocessor-args "-metadata artist=SrijanTalks" --download-archive ./ytdl-archive.txt --dateafter 
  # youtube.get_all(url="https://www.youtube.com/channel/UC3nhAUpe7aBm1rFCBgoWWcA/videos", dest_dir=os.path.join(YT_BASE, "srijan"), postprocessor_args={"metadata": {"albumartist": "SrijanTalks"}})


def misc():
  pass
  # archive_utility.update_item(item_id="paNDita-parichayaH", dir_path=os.path.join(YT_BASE, "../paNDita-parichayaH"))
  archive_utility.update_item(item_id="MA-lakShmI-tAtAchAryaH", dir_path=os.path.join(YT_BASE, "../paNDita-parichayaH/laxmI-tAtAryaH"))
  # archive_utility.update_item(item_id="vyAsarAja-maTha-lectures", dir_path=os.path.join(YT_BASE, "vyAsarAjamaTha"))
  # archive_utility.update_item(item_id="viShNu-purANa-taylor", dir_path=os.path.join(YT_BASE, "../viShNu-purANa-taylor"))


def trigger_rss_feeds_rebuild():
  """Trigger the GitHub Actions workflow in sanskrit-coders/rss-feeds to refresh podcast feeds."""
  logging.info("Triggering sanskrit-coders/rss-feeds build.yml workflow...")
  subprocess.run(["gh", "workflow", "run", "-R", "sanskrit-coders/rss-feeds", "build.yml"], check=False)


def sync_all(actions=("download", "upload"), channels=None, include_playlists=True, rebuild_rss=True):
  """Sequentially sync channels and playlists with per-channel error isolation."""
  target_channels = list(channels) if channels is not None else list(SHRII_VAISHNAVA_CHANNELS)
  for ch in target_channels:
    pattern = f"^{regex.escape(ch)}$"
    logging.info("=== Syncing channel %s (actions=%s) ===", ch, actions)
    if "download" in actions:
      try:
        shrii_vaishnava(actions=["download"], channel_pattern=pattern)
      except Exception as exc:
        logging.exception("Download failed for %s: %s", ch, exc)
    if "upload" in actions:
      try:
        shrii_vaishnava(actions=["upload"], channel_pattern=pattern)
      except Exception as exc:
        logging.exception("Upload failed for %s: %s", ch, exc)

  if include_playlists:
    logging.info("=== Syncing playlists (actions=%s) ===", actions)
    if "download" in actions:
      try:
        shrii_vaishnava_playlists(actions=["download"])
      except Exception as exc:
        logging.exception("Playlist download failed: %s", exc)
    if "upload" in actions:
      try:
        shrii_vaishnava_playlists(actions=["upload"])
      except Exception as exc:
        logging.exception("Playlist upload failed: %s", exc)

  if rebuild_rss and "upload" in actions:
    trigger_rss_feeds_rebuild()


def cleanup_noolaatti_from_apn(dry_run=True, batch_size=20, max_retries=5):
  """Remove Noolaatti MP3s previously mis-uploaded into APN_YT, only if verified present on Noolaatti_YT.

  Deletes in small batches with exponential-backoff retries: archive.org S3
  answers bulk deletes with 503s (as seen Dec 2026), and one giant delete call
  fails the whole cleanup run.
  """
  import time

  noola_dir = os.path.join(YT_BASE, "Noolaatti")
  apn_dir = os.path.join(YT_BASE, "APN")
  noola_local = {f for f in os.listdir(noola_dir) if f.endswith(".mp3")}
  apn_local = {f for f in os.listdir(apn_dir) if f.endswith(".mp3")}

  noola_item = archive_utility.ArchiveItem(archive_id="Noolaatti_YT")
  apn_item = archive_utility.ArchiveItem(archive_id="APN_YT")

  noola_remote = set(noola_item.original_item_file_names)
  apn_remote = set(apn_item.original_item_file_names)

  stray_in_apn = sorted((noola_local & apn_remote) - apn_local)
  safe_to_delete = [f for f in stray_in_apn if f in noola_remote]
  not_yet_on_noola = [f for f in stray_in_apn if f not in noola_remote]

  logging.info(
      "Noolaatti stray files in APN_YT: %d total, %d confirmed on Noolaatti_YT, %d not yet indexed on Noolaatti_YT",
      len(stray_in_apn), len(safe_to_delete), len(not_yet_on_noola),
  )
  if safe_to_delete and not dry_run:
    import internetarchive
    remaining = list(safe_to_delete)
    deleted: list[str] = []
    failed: list[str] = []
    while remaining:
      batch, remaining = remaining[:batch_size], remaining[batch_size:]
      for attempt in range(1, max_retries + 1):
        try:
          internetarchive.delete(
              apn_item.archive_item.identifier,
              files=batch,
              cascade_delete=True,
              access_key=apn_item.archive_session.access_key,
              secret_key=apn_item.archive_session.secret_key,
          )
          deleted.extend(batch)
          logging.info("Deleted batch of %d (%d/%d done).", len(batch), len(deleted), len(safe_to_delete))
          break
        except Exception as exc:
          wait = 2 ** attempt
          logging.warning(
              "Delete batch failed on attempt %d/%d (%s); retrying in %ds...",
              attempt, max_retries, type(exc).__name__, wait,
          )
          if attempt == max_retries:
            logging.exception("Giving up on batch of %d after %d attempts.", len(batch), max_retries)
            failed.extend(batch)
          else:
            time.sleep(wait)
      time.sleep(5)
    logging.info("Cleanup done: deleted %d, failed %d.", len(deleted), len(failed))
    return deleted, not_yet_on_noola + failed
  return safe_to_delete, not_yet_on_noola


if __name__ == "__main__":
  parser = argparse.ArgumentParser(description="Download and upload shaastra_audio YouTube channels to archive.org.")
  parser.add_argument("--actions", nargs="+", default=["download", "upload"], choices=["download", "upload"])
  parser.add_argument("--channels", nargs="*", default=None, help="Specific @channel handles (defaults to all).")
  parser.add_argument("--no-playlists", action="store_true", help="Skip playlist sync.")
  parser.add_argument("--no-rss-rebuild", action="store_true", help="Do not trigger sanskrit-coders/rss-feeds rebuild.")
  parser.add_argument("--cleanup-noolaatti-from-apn", action="store_true", help="Delete verified Noolaatti MP3s from APN_YT.")
  parser.add_argument("--apply", action="store_true", help="Apply deletions (required with --cleanup-noolaatti-from-apn).")
  args = parser.parse_args()

  if args.cleanup_noolaatti_from_apn:
    cleanup_noolaatti_from_apn(dry_run=not args.apply)
  else:
    sync_all(
        actions=args.actions,
        channels=args.channels,
        include_playlists=not args.no_playlists,
        rebuild_rss=not args.no_rss_rebuild,
    )
