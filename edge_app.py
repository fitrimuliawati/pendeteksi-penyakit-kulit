"""
Pendeteksi 31 Penyakit Kulit berbasis Deep Learning (TinyCLIP Gatekeeper + DINOv2)
Tahap 1: Deteksi Bukan Kulit vs Kulit Sehat vs Indikasi Penyakit (TinyCLIP)
Tahap 2: Klasifikasi 31 Penyakit Kulit Klinis (DINOv2)
"""

import os
import threading
import torch
from PIL import Image
try:
    import pillow_jxl  # noqa: F401
except ImportError:
    pass
from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification,
    CLIPModel,
    CLIPProcessor,
)

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

CLIP_MODEL_NAME = "wkcn/TinyCLIP-ViT-40M-32-Text-19M-LAION400M"
DINO_MODEL_NAME = "Jayanth2002/dinov2-base-finetuned-SkinDisease"

SKIN_CHECK_LABELS = [
    "a photo of human skin, hand, arm, face, or body part",
    "a medical close-up photo of human skin lesion, rash, mole, or skin disease",
    "a photo of a flower, plant, illustration, drawing, building, landscape, food, animal, or object without human skin",
    "a drawing, floral pattern, artwork, wallpaper, or graphic design",
]

HEALTH_CHECK_LABELS = [
    "smooth, clean, clear, healthy normal human skin with even skin tone and no blemishes",
    "a beauty skincare photo of smooth healthy human face, neck, shoulder, or hands",
    "human skin with a visible skin disease, rash, red patch, scaly plaque, blister, sore, peeling skin, or wound",
    "dermatology clinical photo of infected, inflamed, discolored, bumpy, or damaged skin lesion",
]

LABEL_ID_MAP = {
    "Basal Cell Carcinoma": "Karsinoma Sel Basal (Basal Cell Carcinoma)",
    "Darier_s Disease": "Penyakit Darier (Darier's Disease)",
    "Epidermolysis Bullosa Pruriginosa": "Epidermolisis Bulosa Pruriginosa",
    "Hailey-Hailey Disease": "Penyakit Hailey-Hailey (Pemfigus Jinak Familial)",
    "Herpes Simplex": "Herpes Simpleks (Infeksi Virus Herpes)",
    "Impetigo": "Impetigo (Infeksi Bakteri Kulit)",
    "Larva Migrans": "Cutaneous Larva Migrans (Infeksi Cacing Kulit)",
    "Leprosy Borderline": "Kusta Tipe Borderline (Morbus Hansen)",
    "Leprosy Lepromatous": "Kusta Tipe Lepromatosa (Morbus Hansen)",
    "Leprosy Tuberculoid": "Kusta Tipe Tuberkuloid (Morbus Hansen)",
    "Lichen Planus": "Liken Planus (Lichen Planus)",
    "Lupus Erythematosus Chronicus Discoides": "Lupus Eritematosus Diskoid Kronis",
    "Melanoma": "Melanoma (Kanker Kulit Ganas)",
    "Molluscum Contagiosum": "Moluskum Kontagiosum (Infeksi Virus Kulit)",
    "Mycosis Fungoides": "Mikosis Fungoides (Limfoma Kulit)",
    "Neurofibromatosis": "Neurofibromatosis",
    "Papilomatosis Confluentes And Reticulate": "Papilomatosis Konfluen dan Retikulata",
    "Pediculosis Capitis": "Pedikulosis Kapitis (Kutu Rambut)",
    "Pityriasis Rosea": "Pitiriasis Rosea (Ruam Kulit Bersisik)",
    "Porokeratosis Actinic": "Porokeratosis Aktinik",
    "Psoriasis": "Psoriasis (Peradangan Kulit Kronis Bersisik)",
    "Tinea Corporis": "Tinea Korporis (Kurap / Infeksi Jamur Kulit)",
    "Tinea Nigra": "Tinea Nigra (Infeksi Jamur Bercak Gelap)",
    "Tungiasis": "Tungiasis (Infeksi Kutu Pasir)",
    "actinic keratosis": "Keratosis Aktinik (Keratosis Surya)",
    "dermatofibroma": "Dermatofibroma (Benjolan Kulit Jinak)",
    "nevus": "Nevus Melanositik (Tahi Lalat Jinak)",
    "pigmented benign keratosis": "Keratosis Jinak Berpigmen",
    "seborrheic keratosis": "Keratosis Seboroik (Kutil Penuaan Jinak)",
    "squamous cell carcinoma": "Karsinoma Sel Skuamosa (Kanker Kulit)",
    "vascular lesion": "Lesi Vaskular (Lesi Pembuluh Darah Kulit)",
}

_clip_processor = None
_clip_model = None
_dino_processor = None
_dino_model = None
_lock = threading.Lock()


def _load_pretrained(cls, model_name):
    try:
        return cls.from_pretrained(model_name, local_files_only=True)
    except Exception:
        return cls.from_pretrained(model_name)


def get_model():
    global _clip_processor, _clip_model, _dino_processor, _dino_model
    with _lock:
        if _clip_processor is None or _clip_model is None:
            _clip_processor = _load_pretrained(CLIPProcessor, CLIP_MODEL_NAME)
            _clip_model = _load_pretrained(CLIPModel, CLIP_MODEL_NAME)
            _clip_model.eval()
        if _dino_processor is None or _dino_model is None:
            _dino_processor = _load_pretrained(AutoImageProcessor, DINO_MODEL_NAME)
            _dino_model = _load_pretrained(AutoModelForImageClassification, DINO_MODEL_NAME)
            _dino_model.eval()
    return _clip_processor, _clip_model, _dino_processor, _dino_model


def pred_at_edge(input_img):
    clip_processor, clip_model, dino_processor, dino_model = get_model()

    with Image.open(input_img) as img:
        image = img.convert("RGB")

    # Tahap 1A: Cek apakah gambar ini kulit manusia atau bukan kulit
    inp_skin = clip_processor(text=SKIN_CHECK_LABELS, images=image, return_tensors="pt", padding=True)
    with torch.no_grad():
        skin_probs = clip_model(**inp_skin).logits_per_image.softmax(dim=-1)[0].tolist()

    skin_score = skin_probs[0] + skin_probs[1]
    not_skin_score = skin_probs[2] + skin_probs[3]

    if skin_score < 0.50:
        acc = round(not_skin_score * 100, 2)
        print(f"[Prediksi] Bukan Gambar Kulit ({acc}%)", flush=True)
        return {
            "status": "not_skin",
            "disease": "Bukan Gambar Kulit",
            "accuracy": acc,
            "top3": [],
        }

    # Tahap 1B: Cek apakah kulit sehat atau terindikasi penyakit
    inp_health = clip_processor(text=HEALTH_CHECK_LABELS, images=image, return_tensors="pt", padding=True)
    with torch.no_grad():
        health_probs = clip_model(**inp_health).logits_per_image.softmax(dim=-1)[0].tolist()

    healthy_score = health_probs[0] + health_probs[1]

    # Tahap 2: Jalankan DINOv2 untuk 31 penyakit kulit
    inputs = dino_processor(images=image, return_tensors="pt")
    with torch.no_grad():
        outputs = dino_model(**inputs)
        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)[0]

    top_probs, top_indices = torch.topk(probs, k=3)
    top3 = []
    for prob, idx in zip(top_probs.tolist(), top_indices.tolist()):
        raw_label = dino_model.config.id2label[idx]
        label_id = LABEL_ID_MAP.get(raw_label, raw_label)
        top3.append({"label": label_id, "prob": round(prob * 100, 2)})

    top_disease_prob = top3[0]["prob"]

    # Nyatakan Kulit Sehat jika TinyCLIP yakin sehat (>=65%) dan DINOv2 tidak sangat yakin penyakit (<75%)
    if healthy_score >= 0.65 and top_disease_prob < 75.0:
        acc = round(healthy_score * 100, 2)
        print(f"[Prediksi] Kulit Sehat ({acc}%)", flush=True)
        return {
            "status": "healthy",
            "disease": "Kulit Sehat",
            "accuracy": acc,
            "top3": [],
        }

    disease = top3[0]["label"]
    accuracy = top_disease_prob
    print(f"[Prediksi] {disease}: {accuracy}%", flush=True)
    return {
        "status": "disease",
        "disease": disease,
        "accuracy": accuracy,
        "top3": top3,
    }
