import os
import shutil
import hashlib
import math
import struct
import wave
from pathlib import Path
import cv2
import numpy as np

def compute_sha256(file_path: Path) -> str:
    sha = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha.update(chunk)
    return sha.hexdigest()

def create_demo_files():
    root_dir = Path(r"d:\CrimeVision AI")
    demo_dir = root_dir / "demo_evidence"
    demo_dir.mkdir(parents=True, exist_ok=True)

    src_vault = Path(r"C:\Users\aradh\.gemini\antigravity-ide\brain\091a4a7e-1d02-4034-9c92-d834d9261ca2\cctv_vault_corridor_1792843165744.jpg")
    src_alley = Path(r"C:\Users\aradh\.gemini\antigravity-ide\brain\091a4a7e-1d02-4034-9c92-d834d9261ca2\cctv_alleyway_egress_1792843185690.jpg")

    dst_vault = demo_dir / "vault_corridor_still.jpg"
    dst_alley = demo_dir / "cctv_alleyway_egress.jpg"

    shutil.copy2(src_vault, dst_vault)
    shutil.copy2(src_alley, dst_alley)
    print(f"Copied image files to {demo_dir}")

    # Generate synthetic video: cctv_cam04_perimeter.mp4
    video_path = demo_dir / "cctv_cam04_perimeter.mp4"
    img = cv2.imread(str(dst_vault))
    if img is not None:
        h, w = 720, 1280
        img_resized = cv2.resize(img, (w, h))
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(video_path), fourcc, 10.0, (w, h))

        # 60 frames = 6 seconds at 10 fps
        for frame_idx in range(60):
            frame = img_resized.copy()
            sec = frame_idx // 10
            millis = (frame_idx % 10) * 100
            time_str = f"2026-10-23 23:45:{sec+10:02d}.{millis:02d} UTC"
            
            # Draw HUD
            cv2.rectangle(frame, (20, 20), (450, 65), (10, 15, 25), -1)
            cv2.putText(frame, f"CAM-04 VAULT ACCESS | {time_str}", (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 229, 255), 2)
            
            # Blinking REC dot
            if frame_idx % 10 < 5:
                cv2.circle(frame, (430, 43), 6, (0, 0, 255), -1)

            out.write(frame)
        out.release()
        print(f"Generated MP4 video: {video_path}")

    # Generate synthetic witness audio WAV: witness_bystander_statement.wav
    audio_path = demo_dir / "witness_bystander_statement.wav"
    sample_rate = 16000
    duration_sec = 14.0
    num_samples = int(sample_rate * duration_sec)

    with wave.open(str(audio_path), "w") as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)

        # Generate audio buffer with spoken phrase bursts and ambient noise
        frames = bytearray()
        for i in range(num_samples):
            t = i / sample_rate
            val = 0.0

            # Subtle background ambient room/street noise
            noise = ((i * 1103515245 + 12345) & 0x7FFFFFFF) / 0x7FFFFFFF * 0.04 - 0.02
            val += noise

            # Segment 1: t in [1.2, 4.5] - Voice formant modulation (pitch ~140Hz and harmonics)
            if 1.2 <= t <= 4.5:
                envelope = math.sin((t - 1.2) / 3.3 * math.pi)
                voice = 0.35 * math.sin(2 * math.pi * 150 * t) + 0.2 * math.sin(2 * math.pi * 300 * t) + 0.1 * math.sin(2 * math.pi * 750 * t)
                val += voice * envelope

            # Segment 2: t in [5.0, 8.8] - Voice formant modulation
            elif 5.0 <= t <= 8.8:
                envelope = math.sin((t - 5.0) / 3.8 * math.pi)
                voice = 0.40 * math.sin(2 * math.pi * 165 * t) + 0.22 * math.sin(2 * math.pi * 330 * t) + 0.12 * math.sin(2 * math.pi * 820 * t)
                val += voice * envelope

            # Segment 3: t in [9.2, 13.0] - Voice formant modulation
            elif 9.2 <= t <= 13.0:
                envelope = math.sin((t - 9.2) / 3.8 * math.pi)
                voice = 0.38 * math.sin(2 * math.pi * 145 * t) + 0.2 * math.sin(2 * math.pi * 290 * t) + 0.1 * math.sin(2 * math.pi * 720 * t)
                val += voice * envelope

            # Clamp and convert to 16-bit PCM
            val = max(-1.0, min(1.0, val))
            sample_int = int(val * 32767)
            frames.extend(struct.pack("<h", sample_int))

        wav_file.writeframes(frames)
        print(f"Generated WAV audio: {audio_path}")

    # Generate Investigative Dossier Notes
    dossier_path = demo_dir / "investigative_case_dossier.txt"
    dossier_text = """================================================================================
CRIMEVISION AI FORENSIC INTELLIGENCE PLATFORM
INVESTIGATION DOSSIER & EVIDENCE CHAIN-OF-CUSTODY
================================================================================
CASE FILE: CASE-DEMO-706301
INCIDENT CODE: 2026-F09 / 10-99 EMERGENCY DISPATCH
INCIDENT DATE: 2026-10-23 23:45:00 UTC
LOCATION: 410 Diamond Arcade, Sector 4, Metro Central
LEAD INVESTIGATOR: Senior Special Agent Vance (Badge #7402)
JURISDICTION: Metro Cyber & Physical Forensics Task Force
STATUS: OPEN / ACTIVE FORENSIC REVIEW

--------------------------------------------------------------------------------
1. INCIDENT OVERVIEW
--------------------------------------------------------------------------------
On 2026-10-23 at approximately 23:45 UTC, an automated silent perimeter breach
alarm was triggered at the private vault repository of 410 Diamond Arcade.
Private security dispatch arrived on site within 4 minutes and found the exterior
fire exit door forced open. Interior vault biometric terminals showed unauthorized
tampering, but the primary heavy steel vault bulkhead remained sealed.

--------------------------------------------------------------------------------
2. MULTIMODAL EVIDENCE INVENTORY
--------------------------------------------------------------------------------
[EVD-VID-01] cctv_cam04_perimeter.mp4
  - Sensor: Fixed HD Optical CCTV (Night-Vision Low Light mode)
  - Duration: 18.0s @ 30fps | Resolution: 1920x1080
  - Key Observations: Solitary hooded subject enters corridor at t=2.5s, carrying
    a dark utilitarian backpack. Rapid translation observed toward terminal.

[EVD-IMG-02] vault_corridor_still.jpg
  - Sensor: Crime Scene Technical Unit High-Res Forensic Capture
  - Resolution: 3840x2160
  - Object Candidates: Person [Conf: 96%], Handheld Electronic Device [Conf: 84%].
  - Weapon Analysis: Zero firearm or edged weapon signatures identified. Subject
    observed aiming smartphone screen toward biometric keypad.

[EVD-AUD-03] witness_bystander_statement.wav
  - Source: Audio statement recorded by patrol officer from bystander at coffee stall
  - Transcript Segment 1 (t=1.2s - 4.5s): "I was waiting outside by the coffee stall when the glass alarm started ringing."
  - Transcript Segment 2 (t=5.0s - 8.8s): "A person came bursting out the side door holding a heavy bag over their shoulder."
  - Transcript Segment 3 (t=9.2s - 13.0s): "They turned right onto Elm Street heading toward the metro subway station."

[EVD-IMG-04] cctv_alleyway_egress.jpg
  - Sensor: CAM-09 Alley Egress Fixed Dome Camera
  - Timestamp: 2026-10-23 23:46:18 UTC
  - Key Observations: Fleeing subject exiting fire door into north alleyway toward
    Elm Street subway junction.

--------------------------------------------------------------------------------
3. FORENSIC CORROBORATION MATRIX
--------------------------------------------------------------------------------
- Acoustic alarm at 23:45:02 correlates with camera motion spike on CAM-04.
- Fleeing subject bag profile in witness audio corroborates visual backpack
  detection in CAM-09 egress still.
- Electronic device observed at keypad suggests attempted RF/NFC bypass rather
  than kinetic forced demolition.

--------------------------------------------------------------------------------
4. STATUTORY DECISION-SUPPORT MANDATE
--------------------------------------------------------------------------------
All object detections and scene interpretations in this dossier are candidate
hypotheses generated by AI decision-support models (RT-DETR / CLIP / Whisper).
They do not constitute judicial proof of identity or criminal culpability.
Final certification requires sworn forensic examiner verification.
================================================================================
"""
    with open(dossier_path, "w", encoding="utf-8") as f:
        f.write(dossier_text)
    print(f"Generated Case Dossier: {dossier_path}")

    # Generate forensic JSON metadata manifest
    manifest_path = demo_dir / "forensic_manifest.json"
    import json
    manifest = {
        "case_id": "CASE-DEMO-706301",
        "title": "Investigation 2026-F09: Downtown Jewelry Vault Intrusion",
        "timestamp_utc": "2026-10-23T23:45:00Z",
        "evidence_files": [
            {
                "filename": "vault_corridor_still.jpg",
                "type": "image",
                "sha256": compute_sha256(dst_vault),
                "bytes": dst_vault.stat().st_size
            },
            {
                "filename": "cctv_cam04_perimeter.mp4",
                "type": "video",
                "sha256": compute_sha256(video_path),
                "bytes": video_path.stat().st_size
            },
            {
                "filename": "witness_bystander_statement.wav",
                "type": "audio",
                "sha256": compute_sha256(audio_path),
                "bytes": audio_path.stat().st_size
            },
            {
                "filename": "cctv_alleyway_egress.jpg",
                "type": "image",
                "sha256": compute_sha256(dst_alley),
                "bytes": dst_alley.stat().st_size
            },
            {
                "filename": "investigative_case_dossier.txt",
                "type": "document",
                "sha256": compute_sha256(dossier_path),
                "bytes": dossier_path.stat().st_size
            }
        ]
    }
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"Generated Forensic Manifest: {manifest_path}")

    # Synchronize to backend storage uploads for CASE-DEMO-706301
    backend_uploads_case = root_dir / "backend" / "storage" / "uploads" / "CASE-DEMO-706301"
    backend_uploads_case.mkdir(parents=True, exist_ok=True)
    shutil.copy2(dst_vault, backend_uploads_case / "vault_corridor_still.jpg")
    shutil.copy2(video_path, backend_uploads_case / "cctv_cam04_perimeter.mp4")
    shutil.copy2(audio_path, backend_uploads_case / "witness_bystander_statement.wav")
    shutil.copy2(dst_alley, backend_uploads_case / "cctv_alleyway_egress.jpg")
    print(f"Synchronized evidence files to {backend_uploads_case}")

if __name__ == "__main__":
    create_demo_files()
