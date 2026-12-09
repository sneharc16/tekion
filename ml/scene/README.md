# Scene hint preparation (not yet executed)

The runtime loads only SHA256-pinned local ONNX and text embeddings. No classifier is installed by default; this never prevents manual capture or OCR. A scene label never sets health/charge measurement fields.

On a team machine with a separate Python 3.12 environment:

```sh
python3.12 -m venv .venv-ml
.venv-ml/bin/pip install -r requirements-ml.txt
.venv-ml/bin/python scripts/ml/export_scene.py --checkpoint /PATH/TO/REVIEWED/open_clip_pytorch_model.bin --sha256 REVIEWED_SHA256
```

Obtain the checkpoint separately from [LAION's model repository](https://huggingface.co/laion/CLIP-ViT-B-32-laion2B-s34B-b79K), review its MIT license/model card, and pin the actual downloaded file hash. No checkpoint/hash or text embedding has been fabricated here. The exporter does not download weights. It writes scene-encoder.onnx, scene-text.json and scene.lock.json into ignored apps/vision/models. After running, commit a copy of the small scene-text.json plus reviewed manifest, never the encoder weights; update the model ledger and evaluate the fixed seven-label taxonomy on team photos before deployment. Export parity is not classification accuracy.

The model card cautions against deployment without in-domain assessment. This build keeps status model_not_installed until reviewed artifacts are supplied. Scene accuracy/confusion matrix: **Not yet evaluated**. Linear-probe comparison is optional and not implemented.
