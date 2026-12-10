# REGI · Voice and conversation research · 10 December 2026

## Selected material reviewed

- Kevin Stratvert, YouTube, **How to Create AI Voices & Conversations with Google AI Studio**, 11 November 2026. The tutorial description covers voice style, pacing, emotion and two-speaker conversations. It is useful for future creative narration experiments, but it does not establish that the service is free for unlimited or production use.
- MDN, **SpeechSynthesisUtterance.rate** and **Using the Web Speech API**. The browser can expose voices and let an app select voice, language, speed and pitch; actual available voices and their quality depend on the platform.
- Android Accessibility Help, **Text-to-speech output**. Android settings can select a speech engine, language, rate and pitch, and install voice data.
- Chrome Help, **Use Listen to this page mode**. Chrome offers voice selection and speed controls on supported pages; availability and playback modes vary by device, language and page.
- Google Cloud, **Text-to-Speech**. Offers expressive neural voices, but pricing is usage-based after the stated free monthly allowance; new-user credits are promotional credits, not a permanent zero-cost guarantee. It is not integrated into REGI.

## Implemented in REGI preview

The Talk view now offers:
- A selector for Spanish voices exposed by the current browser/device.
- A natural, slightly slower default rate (0.95) and near-neutral pitch (1.0).
- User-adjustable rate and pitch within conservative ranges.
- A test phrase to compare the selected voice.
- Saved preferences in this browser/device.
- A refresh action for voices that load asynchronously.

The existing browser speech synthesis remains the speech engine. This change does not add an external voice provider, API key, account, subscription or cloud audio call.

## Important limits

- A website cannot manufacture a better system voice if the device has only a robotic Spanish voice installed.
- Speech recognition and speech synthesis are separate browser capabilities; recognition availability and accuracy depend on browser support, microphone permission and network/device services.
- The current interaction is still push-to-talk / read-aloud, not a full-duplex live voice conversation. It does not listen continuously while speaking.
- No voice cloning or imitation of a real person is implemented.
- Google Cloud TTS and other paid or credit-metered services are not connected because the project remains strictly €0-only.

## Manual Android voice improvement

On Android, open Settings → Accessibility → Text-to-speech output. Check the preferred engine, language (Spanish), speech rate and pitch. If the device offers an installable Spanish voice, compare its sample before selecting it. Menu names can vary by Android version and manufacturer.

## Next steps

1. Test the voice selector on the user's actual Android browser and computer; compare every Spanish voice offered.
2. Improve spoken-text formatting (numbers, abbreviations, long paragraphs) without changing the visible answer.
3. Improve microphone interaction with clear listening, processing and error states; add a stop/cancel path and avoid accidental repeated submissions.
4. Only later evaluate streaming, low-latency conversational audio if a verified, ongoing free tier exists without payment details, automatic charges or paid fallback.

## Verification

- Preview JavaScript syntax checked after the voice-control change.
- Voice selector, rate/pitch controls, voice refresh and saved local preferences confirmed in the repository file.
- No GitHub Actions run was associated with this commit at verification time.
- No live Android test or successful Pages deployment was confirmed.
- Production root `index.html` was not changed.
