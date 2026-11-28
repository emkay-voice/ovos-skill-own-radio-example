# Your own radio – made with Emkay Blocks (https://blocks.emkay.ai).
# The blocks are in blocks.json in the repository; open it in Emkay Blocks to change them.
from difflib import SequenceMatcher
from ovos_utils.ocp import MediaEntry, MediaType, PlaybackType
from ovos_workshop.decorators.ocp import ocp_featured_media, ocp_search
from ovos_workshop.skills.common_play import OVOSCommonPlaybackSkill


#: what there is to play: (name, other words for it, the stream, a picture)
STATIONS = [
    ("Emkay Chill", ["groove", "chill", "ambient beats"], "https://ice2.somafm.com/groovesalad-128-mp3", "https://somafm.com/img3/groovesalad-400.jpg"),
    ("Emkay Space", ["drone", "ambient", "space"], "https://ice2.somafm.com/dronezone-128-mp3", "https://somafm.com/img3/dronezone-400.jpg"),
    ("Emkay Lounge", ["spy", "lounge", "jazz"], "https://ice2.somafm.com/secretagent-128-mp3", "https://somafm.com/img3/secretagent-400.jpg"),
]


def _match(phrase, name, others):
    """How sure we are that "play <phrase>" asks for this, 0..100."""
    words = lambda s: " ".join("".join(c if c.isalnum() else " " for c in (s or "").lower()).split())
    p = f" {words(phrase)} "
    if f" {words(name)} " in p:
        return 100
    best = max(SequenceMatcher(None, words(phrase), words(n)).ratio() for n in [name, *others])
    if any(f" {words(o)} " in p for o in others):
        best = max(best, 0.8)
    return int(best * 100) if best >= 0.8 else 0


class YourOwnRadioSkill(OVOSCommonPlaybackSkill):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, supported_media=[MediaType.RADIO, MediaType.MUSIC, MediaType.GENERIC], **kwargs)

    def _entry(self, station, confidence, media_type=MediaType.RADIO):
        name, _, stream, picture = station
        return MediaEntry(uri=stream, title=name, image=picture, media_type=media_type,
                          playback=PlaybackType.AUDIO, match_confidence=confidence, skill_id=self.skill_id)

    @ocp_search()
    def search_stations(self, phrase, media_type=MediaType.GENERIC):
        """What we have for "play <phrase>": each one that matches, and how sure (0..100)."""
        found = sorted(((_match(phrase, s[0], s[1]), s) for s in STATIONS), key=lambda x: -x[0])
        # the media player drops answers of another kind than it guessed: radio plays music
        kind = media_type if media_type in (MediaType.RADIO, MediaType.MUSIC) else MediaType.RADIO
        return [self._entry(s, c, kind) for c, s in found if c]

    @ocp_featured_media()
    def featured(self):
        """What the media player shows for this skill."""
        return [self._entry(s, 100) for s in STATIONS]
