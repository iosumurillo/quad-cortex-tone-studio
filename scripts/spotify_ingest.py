"""CortexForge Studio – ingest module.

Parses Spotify URLs, YouTube URLs, or plain text into a structured dict
with source_type, title, tracks, and raw_summary fields.

Uses only Python stdlib: urllib.request, re, json, html.
"""

import json
import re
import urllib.request
import urllib.error
from html import unescape as html_unescape

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)

_TIMEOUT = 15


def _fetch(url: str) -> str:
    """Fetch *url* and return the response body as a decoded string."""
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        return resp.read().decode(charset, errors="replace")


def _make_result(
    source_type: str,
    title: str,
    tracks: list[str],
    raw_summary: str,
    error: str | None = None,
) -> dict:
    result: dict = {
        "source_type": source_type,
        "title": title,
        "tracks": tracks,
        "raw_summary": raw_summary,
    }
    if error is not None:
        result["error"] = error
    return result


# ── Spotify helpers ───────────────────────────────────────────────────────

def _parse_spotify_url(url: str) -> tuple[str, str] | None:
    """Return (kind, id) for recognised Spotify URL patterns, else None."""
    m = re.search(
        r"open\.spotify\.com/(?:intl-[a-z]+/)?(playlist|track|album)/([A-Za-z0-9]+)",
        url,
    )
    if m:
        return m.group(1), m.group(2)
    return None


def _extract_next_data_tracks(html_text: str) -> tuple[str, list[str]]:
    """Try to pull title + track list from __NEXT_DATA__ JSON blob."""
    m = re.search(
        r'<script\s+id="__NEXT_DATA__"\s+type="application/json"[^>]*>(.*?)</script>',
        html_text,
        re.DOTALL,
    )
    if not m:
        return "", []

    try:
        data = json.loads(m.group(1))
    except (json.JSONDecodeError, ValueError):
        return "", []

    # Walk common Spotify embed shapes
    entity = (
        data.get("props", {})
        .get("pageProps", {})
        .get("state", {})
        .get("data", {})
        .get("entity", None)
    )
    if entity is None:
        # Alternate shape
        entity = (
            data.get("props", {})
            .get("pageProps", {})
            .get("data", {})
            .get("entity", None)
        )
    if entity is None:
        return "", []

    title = entity.get("name", "") or ""
    tracks: list[str] = []

    # Playlist / album track lists
    items = (
        entity.get("trackList", [])
        or entity.get("tracks", {}).get("items", [])
        or []
    )
    for item in items:
        if isinstance(item, dict):
            t = item.get("title") or item.get("name") or ""
            artists = item.get("subtitle") or ""
            if not artists:
                artist_objs = item.get("artists", [])
                if isinstance(artist_objs, list):
                    artists = ", ".join(
                        a.get("name", "") for a in artist_objs if isinstance(a, dict)
                    )
            label = f"{artists} - {t}".strip(" -")
            if label:
                tracks.append(label)
        elif isinstance(item, str) and item.strip():
            tracks.append(item.strip())

    # Single track / album with one item
    if not tracks:
        t_name = entity.get("name", "")
        artists = ", ".join(
            a.get("name", "")
            for a in (entity.get("artists", []) or [])
            if isinstance(a, dict)
        )
        if t_name:
            label = f"{artists} - {t_name}".strip(" -")
            tracks.append(label)

    return title, tracks


def _extract_regex_tracks(html_text: str) -> tuple[str, list[str]]:
    """Regex fallback: pull title/subtitle pairs from embedded JSON."""
    title_m = re.search(r'"title"\s*:\s*"([^"]+)"', html_text)
    title = title_m.group(1) if title_m else ""

    tracks: list[str] = []
    for m in re.finditer(
        r'"subtitle"\s*:\s*"([^"]*)"[^}]*?"title"\s*:\s*"([^"]*)"',
        html_text,
    ):
        subtitle, name = m.group(1), m.group(2)
        label = f"{subtitle} - {name}".strip(" -")
        if label:
            tracks.append(label)

    # Reverse order variant
    if not tracks:
        for m in re.finditer(
            r'"title"\s*:\s*"([^"]*)"[^}]*?"subtitle"\s*:\s*"([^"]*)"',
            html_text,
        ):
            name, subtitle = m.group(1), m.group(2)
            label = f"{subtitle} - {name}".strip(" -")
            if label:
                tracks.append(label)

    return title, tracks


def _spotify_oembed(url: str) -> tuple[str, list[str]]:
    """Use Spotify oEmbed as a fallback for title extraction."""
    oembed_url = (
        "https://open.spotify.com/oembed?url="
        + urllib.request.quote(url, safe="")
    )
    raw = _fetch(oembed_url)
    data = json.loads(raw)
    title = data.get("title", "")
    tracks: list[str] = []
    if title:
        tracks.append(title)
    return title, tracks


def _handle_spotify(url: str) -> dict:
    parsed = _parse_spotify_url(url)
    if parsed is None:
        return _make_result("spotify", "", [], "", error="Unrecognised Spotify URL")

    kind, sp_id = parsed
    embed_url = f"https://open.spotify.com/embed/{kind}/{sp_id}"
    title = ""
    tracks: list[str] = []
    error_msg: str | None = None

    try:
        html_text = _fetch(embed_url)
        title, tracks = _extract_next_data_tracks(html_text)
        if not tracks:
            title_fb, tracks_fb = _extract_regex_tracks(html_text)
            if tracks_fb:
                tracks = tracks_fb
                title = title or title_fb
    except Exception as exc:
        error_msg = f"Embed fetch failed: {exc}"

    # Fallback to oEmbed
    if not tracks:
        try:
            title, tracks = _spotify_oembed(url)
            error_msg = None
        except Exception as exc:
            error_msg = (error_msg or "") + f" | oEmbed fallback failed: {exc}"

    summary = f"Spotify {kind} '{title}' with {len(tracks)} track(s)." if title else ""
    return _make_result("spotify", title, tracks, summary, error=error_msg)


# ── YouTube helpers ───────────────────────────────────────────────────────

def _is_youtube_url(url: str) -> bool:
    return bool(
        re.search(r"(?:youtube\.com/watch|youtu\.be/|youtube\.com/playlist)", url)
    )


def _yt_oembed(url: str) -> tuple[str, str]:
    """Return (title, author) from YouTube oEmbed."""
    oembed = "https://www.youtube.com/oembed?url=" + urllib.request.quote(
        url, safe=""
    ) + "&format=json"
    raw = _fetch(oembed)
    data = json.loads(raw)
    return data.get("title", ""), data.get("author_name", "")


def _yt_playlist_tracks(url: str) -> list[str]:
    """Fetch playlist HTML and regex-extract video titles (up to 60)."""
    html_text = _fetch(url)
    seen: set[str] = set()
    tracks: list[str] = []
    for m in re.finditer(
        r'"title"\s*:\s*\{\s*"runs"\s*:\s*\[\s*\{\s*"text"\s*:\s*"([^"]+)"',
        html_text,
    ):
        name = html_unescape(m.group(1))
        if name not in seen:
            seen.add(name)
            tracks.append(name)
        if len(tracks) >= 60:
            break
    return tracks


def _handle_youtube(url: str) -> dict:
    title = ""
    author = ""
    tracks: list[str] = []
    error_msg: str | None = None

    try:
        title, author = _yt_oembed(url)
    except Exception as exc:
        error_msg = f"oEmbed fetch failed: {exc}"

    # Playlist handling
    if "list=" in url or "/playlist/" in url:
        try:
            tracks = _yt_playlist_tracks(url)
        except Exception as exc:
            error_msg = (error_msg or "") + f" | Playlist parse failed: {exc}"

    if not tracks and title:
        label = f"{author} - {title}".strip(" -")
        tracks.append(label)

    summary = f"YouTube '{title}' by {author}." if title else ""
    return _make_result("youtube", title, tracks, summary, error=error_msg)


# ── Plain text helper ─────────────────────────────────────────────────────

def _handle_text(text: str) -> dict:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    title = lines[0] if lines else ""
    tracks = list(lines)
    summary = f"Plain text input with {len(tracks)} line(s)."
    return _make_result("text", title, tracks, summary)


# ── Public API ────────────────────────────────────────────────────────────

def ingest_source(text_or_url: str) -> dict:
    """Ingest a Spotify URL, YouTube URL, or plain text and return metadata.

    Returns a dict with keys:
        source_type – "spotify" | "youtube" | "text"
        title       – extracted title (may be empty)
        tracks      – list of track / line strings
        raw_summary – human-readable summary
        error       – present only when something went wrong
    """
    text_or_url = text_or_url.strip()

    if not text_or_url:
        return _make_result("text", "", [], "")

    # Spotify
    if "open.spotify.com" in text_or_url:
        try:
            return _handle_spotify(text_or_url)
        except Exception as exc:
            return _make_result(
                "spotify", "", [], "", error=f"Unexpected error: {exc}"
            )

    # YouTube
    if _is_youtube_url(text_or_url):
        try:
            return _handle_youtube(text_or_url)
        except Exception as exc:
            return _make_result(
                "youtube", "", [], "", error=f"Unexpected error: {exc}"
            )

    # Plain text
    return _handle_text(text_or_url)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        source = " ".join(sys.argv[1:])
    else:
        source = sys.stdin.read()

    result = ingest_source(source)
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    import sys, json
    src = ' '.join(sys.argv[1:]) if len(sys.argv) > 1 else ''
    print(json.dumps(ingest_source(src), ensure_ascii=False, indent=2))

