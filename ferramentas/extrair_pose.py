"""Extrai a pose 3D (MediaPipe Pose Landmarker) quadro a quadro de um vídeo.

Uso: .venv/bin/python ferramentas/extrair_pose.py videos/<id>.mp4 dados/brutos/<id>.npz

Grava, para cada quadro: tempo (s), 33 pontos de mundo (metros, origem no quadril),
33 pontos de imagem normalizados (x, y, z) e a visibilidade de cada ponto.
Quadro sem pessoa detectada fica com NaN.
"""
import sys
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / "modelos" / "pose_landmarker_heavy.task"


def main(video: str, saida: str) -> None:
    opcoes = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODELO)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_poses=1,
        min_pose_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    )
    cap = cv2.VideoCapture(video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    tempos, mundo, imagem, vis = [], [], [], []
    with mp.tasks.vision.PoseLandmarker.create_from_options(opcoes) as det:
        i = 0
        while True:
            ok, quadro = cap.read()
            if not ok:
                break
            t_ms = int(round(i * 1000.0 / fps))
            rgb = cv2.cvtColor(quadro, cv2.COLOR_BGR2RGB)
            res = det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), t_ms)
            if res.pose_world_landmarks:
                w = res.pose_world_landmarks[0]
                n = res.pose_landmarks[0]
                mundo.append([[p.x, p.y, p.z] for p in w])
                imagem.append([[p.x, p.y, p.z] for p in n])
                vis.append([p.visibility for p in n])
            else:
                mundo.append(np.full((33, 3), np.nan))
                imagem.append(np.full((33, 3), np.nan))
                vis.append(np.zeros(33))
            tempos.append(i / fps)
            i += 1
            if i % 600 == 0:
                print(f"{i} quadros", flush=True)
    Path(saida).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        saida,
        fps=fps,
        t=np.array(tempos),
        mundo=np.array(mundo, dtype=np.float32),
        imagem=np.array(imagem, dtype=np.float32),
        vis=np.array(vis, dtype=np.float32),
    )
    print(f"ok: {i} quadros, {fps:.2f} fps -> {saida}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
