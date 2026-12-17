"""Kare Ustası English caption timing adapter, MIT.

Preserves script spelling and the existing words.json/words.txt schema.
Uses small.en on CPU when available, otherwise the measured TTS line windows.
A supplied recording requires actual transcription; no estimated fallback is used.
"""
import argparse
import json
import re
import subprocess
from difflib import SequenceMatcher
from pathlib import Path


def token_key(text):
    return ''.join(re.findall('[a-z0-9]', text.lower()))


def script_tokens(settings):
    return [(word, line) for line, record in enumerate(settings['lines'])
            for word in record['text'].split() if token_key(word)]


def match_times(tokens, observations, duration):
    expected = [token_key(word) for word in tokens]
    recognized = [token_key(item[0]) for item in observations]
    spans = [None] * len(tokens)
    matcher = SequenceMatcher(a=expected, b=recognized, autojunk=False)
    for tag, left, right, first, last in matcher.get_opcodes():
        if tag == 'equal':
            for offset in range(right - left):
                spans[left + offset] = observations[first + offset][1:3]
    missing = 0
    while missing < len(tokens):
        if spans[missing] is not None:
            missing += 1
            continue
        stop = missing + 1
        while stop < len(tokens) and spans[stop] is None:
            stop += 1
        start_time = spans[missing - 1][1] if missing else 0.
        stop_time = spans[stop][0] if stop < len(tokens) else duration
        if stop_time <= start_time:
            stop_time = start_time + .05 * (stop - missing)
        weights = [max(1, len(expected[index])) for index in range(missing, stop)]
        total = sum(weights)
        cursor = start_time
        for index, weight in zip(range(missing, stop), weights):
            interval = (stop_time - start_time) * weight / total
            spans[index] = (cursor, cursor + interval * .9)
            cursor += interval
        missing = stop
    return spans


def save_words(directory, entries):
    (directory / 'words.json').write_text(json.dumps(entries, indent=1))
    readable = [f"{item['s']:7.2f} {item['e']:7.2f}  L{item['line']:<2d} {item['w']}" for item in entries]
    (directory / 'words.txt').write_text('\n'.join(readable))
    print(f'Created words.json and words.txt ({len(entries)} words).')


def estimated_words(directory, settings):
    windows = json.loads((directory / 'lines.json').read_text())['lines']
    entries = []
    for line, record in enumerate(settings['lines']):
        tokens = [word for word in record['text'].split() if token_key(word)]
        weights = []
        for position, word in enumerate(tokens):
            punctuation = 2.5 if word.endswith(',') else 4.5 if re.search(r'[.?!]$', word) and position < len(tokens) - 1 else 0
            weights.append(len(token_key(word)) + 2.5 + punctuation)
        total = sum(weights)
        low, high = windows[line]['start'], windows[line]['end']
        cursor = low
        for word, weight in zip(tokens, weights):
            allocation = (high - low) * weight / total
            spoken = allocation - (high - low) * (weight - len(token_key(word)) - 2.5) / total
            entries.append(dict(w=word, line=line, s=round(cursor, 3), e=round(cursor + spoken * .92, 3)))
            cursor += allocation
    save_words(directory, entries)


def command_output(arguments, **options):
    return subprocess.run(arguments, capture_output=True, check=True, **options).stdout


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('project')
    cli.add_argument('--audio')
    args = cli.parse_args()
    project = Path(args.project)
    settings = json.loads((project / 'script.json').read_text())
    data = project / 'data'
    # A recording is aligned from scratch; generated speech retains its line windows.
    rebuild = bool(args.audio) or not (data / 'lines.json').exists()
    try:
        from faster_whisper import WhisperModel
        recognizer = WhisperModel('small.en', device='cpu', compute_type='int8')
        if args.audio:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', args.audio, '-ac', '1', '-ar', '24000', str(data / 'narration.wav')], check=True)
        import numpy as np
        pcm = command_output(['ffmpeg', '-v', 'error', '-i', str(data / 'narration.wav'), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'])
        segments, _ = recognizer.transcribe(np.frombuffer(pcm, dtype=np.float32), word_timestamps=True, vad_filter=False)
        heard = [(word.word.strip(), word.start + .04, word.end) for segment in segments for word in segment.words]
    except Exception as error:
        if rebuild:
            raise SystemExit('Recording alignment needs Whisper: ' + str(error))
        print('Whisper unavailable; estimating words within existing TTS line windows.')
        estimated_words(data, settings)
        return
    duration = float(command_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(data / 'narration.wav')], text=True))
    tokens = script_tokens(settings)
    spans = match_times([word for word, _ in tokens], heard, duration)
    entries = [dict(w=word, line=line, s=round(start, 3), e=round(end, 3))
               for (word, line), (start, end) in zip(tokens, spans)]
    if rebuild:
        windows = []
        for line, record in enumerate(settings['lines']):
            subset = [entry for entry in entries if entry['line'] == line]
            windows.append(dict(i=line, text=record['text'], start=subset[0]['s'], end=subset[-1]['e']))
        (data / 'lines.json').write_text(json.dumps(dict(duration=round(duration, 3), lines=windows), indent=1))
    else:
        windows = json.loads((data / 'lines.json').read_text())['lines']
        for entry in entries:
            bounds = windows[entry['line']]
            entry['s'] = round(min(max(entry['s'], bounds['start']), bounds['end']), 3)
            entry['e'] = round(min(max(entry['e'], entry['s']), bounds['end']), 3)
    save_words(data, entries)


if __name__ == '__main__':
    main()
