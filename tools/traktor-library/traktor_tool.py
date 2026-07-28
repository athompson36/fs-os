#!/usr/bin/env python3
"""Flyover Studio OS: Traktor library and archive utility.

Safety defaults:
- scans and reports only;
- never deletes source media;
- backups are timestamped and checksummed;
- destructive actions require an explicit future workflow, not this MVP.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import sqlite3
import statistics
import sys
import tempfile
import zipfile
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional

AUDIO_EXTS = {'.wav', '.aif', '.aiff', '.flac', '.mp3', '.m4a', '.aac', '.ogg', '.opus'}
PROJECT_EXTS = {'.als', '.song', '.logicx', '.mxprj', '.maschine', '.nksf', '.nki', '.mid', '.midi'}


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')


def sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def iter_files(roots: Iterable[Path], extensions: Optional[set[str]] = None) -> Iterable[Path]:
    seen: set[Path] = set()
    for root in roots:
        root = root.expanduser().resolve()
        if root in seen or not root.exists():
            continue
        seen.add(root)
        if root.is_file():
            candidates = [root]
        else:
            candidates = root.rglob('*')
        for p in candidates:
            try:
                if p.is_file() and (extensions is None or p.suffix.lower() in extensions):
                    yield p
            except (OSError, PermissionError):
                continue


def metadata_score(path: Path, tags: dict | None = None) -> int:
    score = 0
    tags = tags or {}
    for key in ('title', 'artist', 'album', 'genre', 'date', 'bpm', 'key'):
        value = tags.get(key)
        if value not in (None, '', [], {}):
            score += 1
    # Filenames with useful text are preferable to generic exports.
    stem = path.stem.lower()
    if not any(x in stem for x in ('copy', 'final final', 'untitled', 'new project')):
        score += 1
    return score


def read_tags(path: Path) -> dict:
    try:
        from mutagen import File as MutagenFile
        audio = MutagenFile(path, easy=True)
        if not audio:
            return {}
        out = {}
        aliases = {'date': ('date', 'year'), 'bpm': ('bpm',), 'key': ('initialkey', 'key')}
        for key in ('title', 'artist', 'album', 'genre'):
            value = audio.tags.get(key) if audio.tags else None
            out[key] = value[0] if isinstance(value, list) and value else value
        for dest, keys in aliases.items():
            for key in keys:
                value = audio.tags.get(key) if audio.tags else None
                if value:
                    out[dest] = value[0] if isinstance(value, list) else value
                    break
        if getattr(audio, 'info', None):
            out['duration'] = round(float(getattr(audio.info, 'length', 0.0)), 3)
            out['bitrate'] = int(getattr(audio.info, 'bitrate', 0) or 0)
            out['sample_rate'] = int(getattr(audio.info, 'sample_rate', 0) or 0)
            out['channels'] = int(getattr(audio.info, 'channels', 0) or 0)
        return {k: v for k, v in out.items() if v not in (None, '')}
    except Exception:
        return {}


@dataclass
class TempoSection:
    start_sec: float
    end_sec: float
    bpm: float
    confidence: float


@dataclass
class TrackAnalysis:
    path: str
    size: int
    modified: float
    sha256: str | None = None
    tags: dict = field(default_factory=dict)
    bpm: float | None = None
    bpm_stability: float | None = None
    tempo_sections: list[TempoSection] = field(default_factory=list)
    key: str | None = None
    key_confidence: float | None = None
    energy: float | None = None
    brightness: float | None = None
    danceability: float | None = None
    vibe: list[str] = field(default_factory=list)
    loop_candidates: list[dict] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _key_from_chroma(chroma) -> tuple[str, float]:
    import numpy as np
    major = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
    minor = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
    profile = np.mean(chroma, axis=1)
    profile = (profile - profile.mean()) / (profile.std() + 1e-9)
    names = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
    scores = []
    for i, name in enumerate(names):
        scores.append((float(np.corrcoef(profile, np.roll(major, i))[0,1]), f'{name} major'))
        scores.append((float(np.corrcoef(profile, np.roll(minor, i))[0,1]), f'{name} minor'))
    scores.sort(reverse=True)
    confidence = max(0.0, min(1.0, (scores[0][0] - scores[1][0] + 0.25) / 0.5))
    return scores[0][1], round(confidence, 3)


def analyze_audio(path: Path, full_hash: bool = False) -> TrackAnalysis:
    st = path.stat()
    result = TrackAnalysis(str(path), st.st_size, st.st_mtime, tags=read_tags(path))
    if full_hash:
        result.sha256 = sha256(path)
    try:
        import librosa
        import numpy as np
        y, sr = librosa.load(path, sr=22050, mono=True)
        if len(y) < sr * 5:
            result.warnings.append('Audio is shorter than five seconds; analysis may be unreliable.')
        duration = librosa.get_duration(y=y, sr=sr)
        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        tempo_global = float(np.asarray(librosa.feature.tempo(onset_envelope=onset_env, sr=sr, aggregate=np.median)).ravel()[0])
        result.bpm = round(tempo_global, 2)

        # Dynamic tempo map: estimate in overlapping windows, then merge adjacent sections.
        win_sec, hop_sec = 24.0, 12.0
        estimates = []
        for start in np.arange(0, max(duration, 0.1), hop_sec):
            end = min(duration, start + win_sec)
            segment = y[int(start*sr):int(end*sr)]
            if len(segment) < sr * 8:
                continue
            env = librosa.onset.onset_strength(y=segment, sr=sr)
            bpm = float(np.asarray(librosa.feature.tempo(onset_envelope=env, sr=sr, aggregate=np.median)).ravel()[0])
            strength = float(np.mean(env) / (np.std(env) + 1e-9))
            estimates.append((float(start), float(end), bpm, max(0.0, min(1.0, strength / 4))))
        if estimates:
            bpms = [x[2] for x in estimates]
            median_bpm = statistics.median(bpms)
            mad = statistics.median(abs(x-median_bpm) for x in bpms)
            result.bpm_stability = round(max(0.0, 1.0 - mad / max(median_bpm * 0.06, 1.0)), 3)
            merged = []
            for start, end, bpm, conf in estimates:
                # Normalize common half/double-time ambiguity around global tempo.
                while bpm < tempo_global * 0.72: bpm *= 2
                while bpm > tempo_global * 1.45: bpm /= 2
                if merged and abs(merged[-1].bpm - bpm) < 2.0:
                    prev = merged[-1]
                    prev.end_sec = round(end, 3)
                    prev.bpm = round((prev.bpm + bpm) / 2, 2)
                    prev.confidence = round((prev.confidence + conf) / 2, 3)
                else:
                    merged.append(TempoSection(round(start,3), round(end,3), round(bpm,2), round(conf,3)))
            result.tempo_sections = merged

        chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
        result.key, result.key_confidence = _key_from_chroma(chroma)
        rms = librosa.feature.rms(y=y)[0]
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        result.energy = round(float(np.clip(np.mean(rms) * 8, 0, 1)), 3)
        result.brightness = round(float(np.clip(np.mean(centroid) / 5000, 0, 1)), 3)
        pulse = librosa.beat.plp(onset_envelope=onset_env, sr=sr)
        result.danceability = round(float(np.clip(np.mean(pulse) * 3, 0, 1)), 3)

        vibes = []
        if result.energy > .68: vibes += ['high-energy', 'festival']
        elif result.energy < .28: vibes += ['ambient', 'introspective']
        else: vibes += ['mid-energy']
        if result.brightness > .58: vibes += ['bright', 'euphoric']
        elif result.brightness < .28: vibes += ['dark', 'warm']
        if result.danceability > .5: vibes += ['dancefloor']
        if result.bpm and result.bpm < 95: vibes += ['downtempo']
        if result.bpm and 112 <= result.bpm <= 126: vibes += ['house-compatible']
        result.vibe = list(dict.fromkeys(vibes))

        # Suggest loopable 8-bar regions with steady onset density and low novelty.
        beats, beat_frames = librosa.beat.beat_track(y=y, sr=sr, onset_envelope=onset_env)
        beat_times = librosa.frames_to_time(beat_frames, sr=sr)
        if len(beat_times) >= 32:
            candidates = []
            for i in range(0, len(beat_times)-32, 8):
                start, end = float(beat_times[i]), float(beat_times[i+31])
                seg = y[int(start*sr):int(end*sr)]
                if len(seg) == 0: continue
                seg_rms = librosa.feature.rms(y=seg)[0]
                steadiness = max(0.0, 1.0 - float(np.std(seg_rms)/(np.mean(seg_rms)+1e-9)))
                edge = min(len(seg)//5, sr)
                seam = 1.0 - min(1.0, float(np.mean(np.abs(seg[:edge]-seg[-edge:]))) / (float(np.mean(np.abs(seg)))+1e-9))
                score = .65*steadiness + .35*seam
                candidates.append({'start_sec':round(start,3),'end_sec':round(end,3),'beats':32,'score':round(score,3),'flag_for_loop':score>.62})
            result.loop_candidates = sorted(candidates, key=lambda x:x['score'], reverse=True)[:8]
    except ImportError:
        result.warnings.append('Install optional audio dependencies to enable BPM/key/vibe analysis: pip install -r requirements-audio.txt')
    except Exception as exc:
        result.warnings.append(f'Audio analysis failed: {exc}')
    return result


def backup_traktor(sources: list[Path], destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    archive = destination / f'traktor-backup-{utc_stamp()}.zip'
    manifest = {'created_utc': datetime.now(timezone.utc).isoformat(), 'sources': [], 'files': []}
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for source in sources:
            source = source.expanduser().resolve()
            if not source.exists():
                manifest['sources'].append({'path': str(source), 'status': 'missing'})
                continue
            manifest['sources'].append({'path': str(source), 'status': 'included'})
            base = source.parent if source.is_file() else source
            files = [source] if source.is_file() else list(iter_files([source]))
            for f in files:
                rel = Path(source.name) / f.relative_to(base if source.is_dir() else source.parent)
                arcname = Path('payload') / rel
                zf.write(f, arcname)
                manifest['files'].append({'source': str(f), 'archive_path': str(arcname), 'size': f.stat().st_size, 'sha256': sha256(f)})
        zf.writestr('manifest.json', json.dumps(manifest, indent=2))
    return archive


def duplicate_report(roots: list[Path], extensions: set[str] | None = None) -> dict:
    by_size: dict[int, list[Path]] = {}
    for p in iter_files(roots, extensions):
        try: by_size.setdefault(p.stat().st_size, []).append(p)
        except OSError: pass
    exact_groups = []
    for size, files in by_size.items():
        if len(files) < 2: continue
        hashes: dict[str, list[Path]] = {}
        for p in files:
            try: hashes.setdefault(sha256(p), []).append(p)
            except OSError: continue
        for digest, group in hashes.items():
            if len(group) < 2: continue
            ranked = sorted(group, key=lambda p: (metadata_score(p, read_tags(p)), p.stat().st_mtime, p.stat().st_size), reverse=True)
            exact_groups.append({
                'sha256': digest, 'size': size, 'keep': str(ranked[0]),
                'duplicates': [str(x) for x in ranked[1:]],
                'reason': 'Exact content match; keeper has the strongest metadata/newness score.',
                'action': 'review_then_move_to_quarantine'
            })
    return {'generated_utc': datetime.now(timezone.utc).isoformat(), 'roots': [str(x) for x in roots], 'exact_duplicate_groups': exact_groups, 'destructive_actions_performed': False}


def compatibility(a: dict, b: dict) -> tuple[float, list[str]]:
    reasons=[]; score=0.0
    abpm, bbpm = a.get('bpm'), b.get('bpm')
    if abpm and bbpm:
        diff=min(abs(abpm-bbpm), abs(abpm*2-bbpm), abs(abpm-bbpm*2))
        tempo=max(0,1-diff/16); score += .35*tempo
        reasons.append(f'tempo difference {diff:.1f} BPM-equivalent')
    if a.get('key') and b.get('key'):
        ak, bk = a['key'].split()[0], b['key'].split()[0]
        keyscore = 1 if ak==bk else .55
        score += .25*keyscore; reasons.append('same tonal center' if ak==bk else 'potential harmonic neighbor')
    for field, weight in [('energy',.15),('brightness',.10),('danceability',.15)]:
        if a.get(field) is not None and b.get(field) is not None:
            score += weight*(1-abs(float(a[field])-float(b[field])))
    shared=set(a.get('vibe',[])) & set(b.get('vibe',[]))
    if shared: reasons.append('shared vibe: '+', '.join(sorted(shared)))
    return round(min(score,1.0),3), reasons


def recommend(catalog_path: Path, target: str, limit: int) -> list[dict]:
    data=json.loads(catalog_path.read_text(encoding='utf-8'))
    tracks=data['tracks'] if isinstance(data,dict) else data
    target_track=next((t for t in tracks if t['path']==target or Path(t['path']).name==target),None)
    if not target_track: raise SystemExit(f'Target not found in catalog: {target}')
    out=[]
    for track in tracks:
        if track['path']==target_track['path']: continue
        score,reasons=compatibility(target_track,track)
        out.append({'path':track['path'],'score':score,'reasons':reasons,'loop_candidates':[x for x in track.get('loop_candidates',[]) if x.get('flag_for_loop')]})
    return sorted(out,key=lambda x:x['score'],reverse=True)[:limit]


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=lambda o: asdict(o)), encoding='utf-8')


def cmd_scan(args):
    tracks=[]
    for p in iter_files([Path(x) for x in args.roots], AUDIO_EXTS):
        print(f'Analyzing {p}', file=sys.stderr)
        tracks.append(asdict(analyze_audio(p,args.hash)))
    write_json(Path(args.output), {'generated_utc':datetime.now(timezone.utc).isoformat(),'tracks':tracks})
    print(args.output)


def cmd_backup(args): print(backup_traktor([Path(x) for x in args.sources],Path(args.destination)))
def cmd_duplicates(args):
    exts=None if args.all_files else AUDIO_EXTS|PROJECT_EXTS
    write_json(Path(args.output),duplicate_report([Path(x) for x in args.roots],exts)); print(args.output)
def cmd_recommend(args):
    data=recommend(Path(args.catalog),args.target,args.limit); write_json(Path(args.output),data); print(args.output)

def cmd_tempo_map(args):
    analysis=analyze_audio(Path(args.track),False)
    plan={'track':analysis.path,'global_bpm':analysis.bpm,'stability':analysis.bpm_stability,'sections':[asdict(x) for x in analysis.tempo_sections],
          'quantize_recommendation':'stable_grid' if (analysis.bpm_stability or 0)>=.9 else 'dynamic_grid_or_rendered_copy',
          'note':'This MVP creates a non-destructive tempo map. Rendering a quantized copy requires an approved time-stretch engine and explicit destination.'}
    write_json(Path(args.output),plan); print(args.output)


def parser():
    p=argparse.ArgumentParser(prog='traktor-tool',description='Flyover Studio OS Traktor/library utility')
    sub=p.add_subparsers(required=True)
    b=sub.add_parser('backup',help='Create checksummed Traktor settings/collection backup'); b.add_argument('sources',nargs='+'); b.add_argument('--destination',default='Backups/Traktor'); b.set_defaults(func=cmd_backup)
    s=sub.add_parser('scan',help='Analyze audio catalog for dynamic tempo, key, vibe and loops'); s.add_argument('roots',nargs='+'); s.add_argument('-o','--output',default='traktor-catalog.json'); s.add_argument('--hash',action='store_true'); s.set_defaults(func=cmd_scan)
    d=sub.add_parser('duplicates',help='Find exact duplicate audio/project files and recommend a keeper'); d.add_argument('roots',nargs='+'); d.add_argument('-o','--output',default='duplicate-report.json'); d.add_argument('--all-files',action='store_true'); d.set_defaults(func=cmd_duplicates)
    r=sub.add_parser('recommend',help='Recommend compatible tracks from a scan catalog'); r.add_argument('catalog'); r.add_argument('target'); r.add_argument('-n','--limit',type=int,default=12); r.add_argument('-o','--output',default='mix-recommendations.json'); r.set_defaults(func=cmd_recommend)
    t=sub.add_parser('tempo-map',help='Create a non-destructive dynamic tempo/quantization plan'); t.add_argument('track'); t.add_argument('-o','--output',default='tempo-map.json'); t.set_defaults(func=cmd_tempo_map)
    return p

if __name__=='__main__':
    a=parser().parse_args(); a.func(a)
