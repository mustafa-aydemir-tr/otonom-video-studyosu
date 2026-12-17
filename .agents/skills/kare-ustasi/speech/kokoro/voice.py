"""Kare Ustası English narration adapter, MIT.

Reads PROJECT/script.json; writes data/narration.wav and data/lines.json.
Sentences are synthesized intact; visual cuts are located near internal pauses.
The CLI, audio format and timing settings are compatible with existing projects.
"""
from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import os
import re
import urllib.request
import numpy as np
from scipy.io import wavfile

RATE = 24000
ASSETS = ('kokoro-v1.0.onnx', 'voices-v1.0.bin')
RELEASE = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
# Keep the established cache contract for scripts/narrate.py --offline.
CACHE = Path(os.environ.get('FACELESS_HOME', Path.home() / '.faceless-shorts')) / 'kokoro'
VOICES = {
    'am_michael': 'US male, steady explainer (default)',
    'am_puck': 'US male, lively, playful',
    'am_fenrir': 'US male, deeper',
    'am_onyx': 'US male, low',
    'af_heart': 'US female, warm (best overall)',
    'af_bella': 'US female, bright',
    'af_nicole': 'US female, soft and close',
    'bm_george': 'UK male, documentary',
    'bm_fable': 'UK male, storyteller',
    'bf_emma': 'UK female, calm',
}


def install_assets():
    CACHE.mkdir(parents=True, exist_ok=True)
    for filename in ASSETS:
        destination = CACHE / filename
        if destination.exists() and destination.stat().st_size > 1_000_000:
            continue
        pending = destination.with_suffix('.part')
        print('Downloading ' + filename + '...', flush=True)
        urllib.request.urlretrieve(RELEASE + filename, pending)
        pending.replace(destination)


@dataclass
class Narrator:
    engine: object
    voice: str
    speed: float

    def speak(self, text):
        language = 'en-gb' if self.voice.startswith('b') else 'en-us'
        result, _ = self.engine.create(text, voice=self.voice, speed=self.speed, lang=language)
        audio = np.asarray(result, dtype=np.float64)
        active = np.flatnonzero(np.abs(audio) > 0.008)
        if active.size:
            first = max(0, active[0] - 240)
            last = min(audio.size, active[-1] + 720)
            audio = audio[first:last]
        return audio


def pause_windows(audio):
    block_size = 240
    count = audio.size // block_size
    energy = np.sqrt(np.mean(audio[:count * block_size].reshape(count, block_size) ** 2, axis=1))
    quiet = energy < 0.012 * np.abs(audio).max()
    opened = None
    windows = []
    for index in range(count):
        if quiet[index] and opened is None:
            opened = index
        if opened is not None and (not quiet[index] or index == count - 1):
            if (index - opened) * .01 >= .06:
                windows.append((opened * .01, index * .01))
            opened = None
    return windows


def sentence_indices(records):
    beginning = 0
    for position, record in enumerate(records):
        terminal = bool(re.search(r'[.?!]["\')]*$', record['text'].strip()))
        if terminal or record.get('break') or position + 1 == len(records):
            yield list(range(beginning, position + 1))
            beginning = position + 1


def render(project, config, narrator):
    records = config['lines']
    chunks = [np.zeros(int(config.get('lead', .4) * RATE))]
    clock = len(chunks[0]) / RATE
    timing = [None for _ in records]
    for indices in sentence_indices(records):
        spoken = narrator.speak(' '.join(records[index]['text'] for index in indices))
        duration = len(spoken) / RATE
        boundaries = [(0., 0.)]
        if len(indices) > 1:
            lengths = np.asarray([len(narrator.speak(records[index]['text'])) for index in indices], dtype=float)
            targets = np.cumsum(lengths)[:-1] / lengths.sum() * len(spoken) / RATE
            quiet = pause_windows(spoken)
            for target in targets:
                choices = [window for window in quiet if abs(sum(window) / 2 - target) < .4]
                boundaries.append(min(choices, key=lambda window: abs(sum(window) / 2 - target)) if choices else (target, target))
        boundaries.append((duration, duration))
        for local, original in enumerate(indices):
            timing[original] = dict(i=original, text=records[original]['text'],
                                    start=round(clock + boundaries[local][1], 3),
                                    end=round(clock + boundaries[local + 1][0], 3))
        pause_seconds = float(records[indices[-1]].get('gap', config.get('gap', .3)))
        pause = np.zeros(int(pause_seconds * RATE))
        chunks.extend((spoken, pause))
        clock += (len(spoken) + len(pause)) / RATE
    chunks.append(np.zeros(int(float(config.get('outro', .9)) * RATE)))
    combined = np.concatenate(chunks)
    combined = combined / (np.abs(combined).max() + 1e-9) * .9
    output = project / 'data'
    output.mkdir(exist_ok=True)
    wavfile.write(output / 'narration.wav', RATE, (combined * 32767).astype(np.int16))
    metadata = dict(duration=round(len(combined) / RATE, 3), voice=narrator.voice,
                    speed=narrator.speed, lines=timing)
    (output / 'lines.json').write_text(json.dumps(metadata, indent=1))
    print(f'Created narration.wav and lines.json ({metadata["duration"]:.3f} seconds).')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', nargs='?')
    parser.add_argument('--voice')
    parser.add_argument('--speed', type=float)
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--download', action='store_true')
    options = parser.parse_args()
    if options.list:
        for name, description in VOICES.items():
            print(f'{name:12s} {description}')
        return
    install_assets()
    if options.download:
        return
    if not options.project:
        parser.error('project folder missing')
    from kokoro_onnx import Kokoro
    folder = Path(options.project)
    settings = json.loads((folder / 'script.json').read_text())
    selected = options.voice or settings.get('voice', 'am_michael')
    speed = options.speed or settings.get('speed', 1.)
    render(folder, settings, Narrator(Kokoro(*(str(CACHE / item) for item in ASSETS)), selected, speed))


if __name__ == '__main__':
    main()
