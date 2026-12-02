---
name: narrated-tour-pipeline
description: How to produce a narrated guided tour for a visual artifact in the user's cloned voice from a cloud session (proven 2026-12-02)
metadata:
  type: reference
  modified: 2026-12-02T06:55:53.961Z
---

The user likes research visuals to carry a narrated guided tour in their own voice, with captions and page movements synced (asked for on 2026-12-02: "Do it all the way like the last one. It was awesome to have a naration"). See [[visual-artifact-with-research]].

**Pipeline that works from a cloud session** (no ElevenLabs API key in the container, `api.elevenlabs.io` is blocked):
1. ElevenLabs connector `creative_generate_speech`: model `eleven_v4`, the user's cloned voice "Bojan" (`voice_id` `bmuQWy5wvQR0l50oOki3`), one take, one call per chapter on one flow. Never repeat a call to retry: it charges again.
2. Poll `creative_get_flow_run_status`, then `creative_transcribe_audio` (`eleven_scribe_v1`, `connect_from` the speech node, 0 credits) for per-word timings.
3. `curl` the mp3 and `words_download_url` promptly (URLs expire). Host `elevenlabsusercontent.com` is allowed in environment "AI-Gateway".
4. `build_tour.py` aligns script to word timings and injects cues and captions; `check_cues.js` and `play_check.js` verify in Playwright. Scripts are in `/mnt/project-files/ai-gateway/visual/tooling/`.
5. Publish the page with the mp3 files in the Artifact `files` map (sources must sit under the scratchpad, not `/mnt/project-files`).

**Cost:** about 0.95 credits per character. The 22,900-character, 24.5-minute AI gateway tour cost about 21,600 credits. Narration spends the user's credits, so get their go-ahead per tour.

**Order:** fact-check and correct the content first, then generate audio, because regenerating a chapter costs credits. A sentence that turns out wrong can be cut for free: trim it from the mp3 with ffmpeg at the word timings, drop its words, shift the later timings and rebuild.
