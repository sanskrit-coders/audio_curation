from audio_curation.scraping.youtube import (
    normalize_postprocessor_args,
    transliterate_indic_to_optitrans,
)


def test_normalize_postprocessor_args_converts_metadata_dict():
  args = normalize_postprocessor_args({"metadata": {"albumartist": "Melkote Scholars", "album": "talks"}})
  assert args == {
      "default": [
          "-metadata", "albumartist=Melkote Scholars",
          "-metadata", "album=talks",
      ]
  }


def test_normalize_postprocessor_args_preserves_existing_keys():
  args = normalize_postprocessor_args({
      "default": ["-ar", "44100"],
      "metadata": {"albumartist": "PISV"},
      "ffmpeg": ["-ac", "1"],
  })
  assert args == {
      "default": ["-ar", "44100", "-metadata", "albumartist=PISV"],
      "ffmpeg": ["-ac", "1"],
  }


def test_transliterate_indic_to_optitrans():
  assert transliterate_indic_to_optitrans("ಗ್ರಹಣವೆಂಬ ಒಂದು ತಮಾಷೆ") == "grahaNavEMba OMdu tamAShE"
  assert transliterate_indic_to_optitrans("भारतश्रीनरेंद्रपंचकम्") == "bhAratashrInareMdrapaMchakam"
  assert transliterate_indic_to_optitrans("Hanuma jayanti - ಹನುಮ ಜಯಂತಿ") == "Hanuma jayanti - hanuma jayaMti"
  assert transliterate_indic_to_optitrans("Manusmriti - Quotation") == "Manusmriti - Quotation"
