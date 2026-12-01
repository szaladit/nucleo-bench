"""StarDist szegmentalas: sejtmag + mirigy, egyesitett maszkba.

A referencia a felhasznalo Godot 4.6-os projektjenek StarDistProcessor
osztalya. Ket kulonbozo parameterezessel futtatjuk ugyanazt a modellt:

  sejtmag  - scale 1.0,  prob_thresh 0.5   (eredeti felbontas)
  mirigy   - scale 0.15, prob_thresh 0.25  (eros kicsinyites)

A mirigyeknel a kicsinyites attol mukodik, hogy a nagy mirigyek igy
sejtmag-meretunek latszanak a modell szemeben.

GPU-N FUT, TENSORFLOW NELKUL. A halo (2D_versatile_he U-Net) ONNX-ba
exportalva fut ONNX Runtime + DirectML-lel (barmely DirectX 12-es GPU), a
normalizalassal es FP16 szamitassal egyutt (tools/export_onnx.py). Az
utofeldolgozas a StarDist sajat, TensorFlow-mentes NMS-e. Merve egy suru,
2048 px-es teruleten (i7-13700K, RTX A4500):

    korabban (TensorFlow, CPU, csempezve)  5.4 s  6847 sejtmag
    most     (ONNX + DirectML)             ~0.3 s  6837 sejtmag

A GPU-n nincs "gyorsitotar-szakadek", ezert a kepet egyben futtatjuk, nem
csempezve. A maszkhoz csak a sokszogek unioja kell (nem cimkezett kep), ezert
a StarDist polygons_to_label-je (sokszogenkenti Python-ciklus) helyett egyetlen
PIL-rajzolassal keszul.
"""
import io
import logging
import os
import threading

import numpy as np
from PIL import Image, ImageDraw

from . import config

log = logging.getLogger(__name__)

# A halo bemenete 16 tobbszorose kell legyen (4 db 2x2-es pooling).
_NET_DIV = 16
# A halo kimenete a bemenet felenek felbontasan van (a modell "grid" erteke).
_GRID = 2
# A StarDist a kep szelen ennyi (racs-)keppontot kihagy a jeloltek kozul.
_BORDER = 2
# csbdeep.utils.normalize alapertelmezese
_NORM_PMIN = 3.0
_NORM_PMAX = 99.8


class SegmentationError(RuntimeError):
    """A szegmentalas nem futott le; a hivo ures maszkot kap es uzenetet."""


class StarDistSegmenter:
    """Betolti a modellt egyszer, es kiszolgalja a kereseket.

    Egy peldany egy GPU-munkamenet; egy peldanyon belul a futtatasokat zar
    sorosítja. A szolgaltatasban csak a GPU-folyamatnak van munkamenete
    (gpu_server.py): a munkafolyamatok peldanyai predictor-t kapnak, ami a
    halo futtatasat oda kuldi at - igy nem tartanak sajat GPU-memoriat.
    """

    def __init__(self, model_path=None, providers=None, predictor=None):
        self._model_path = model_path or config.onnx_model_path()
        self._providers = providers or config.ONNX_PROVIDERS
        self._session = None
        self._lock = threading.Lock()
        # A predict_candidates helyett hivott fuggveny, azonos parameterekkel.
        self._predictor = predictor

    # -- betoltes ---------------------------------------------------------

    def load(self):
        """A modell betoltese (par szaz ms), ezert egyszer hivjuk."""
        if self._session is not None:
            return self._session
        import onnxruntime as ort

        if not os.path.isfile(self._model_path):
            raise SegmentationError("A modell nem talalhato: %s (tools/export_onnx.py keszit egyet)"
                                    % self._model_path)
        available = ort.get_available_providers()
        providers = [p for p in self._providers if p in available] or ["CPUExecutionProvider"]
        options = ort.SessionOptions()
        options.log_severity_level = 3
        self._session = ort.InferenceSession(self._model_path, sess_options=options, providers=providers)
        log.info("Modell kesz: %s (%s)", os.path.basename(self._model_path), self._session.get_providers()[0])
        return self._session

    @property
    def is_loaded(self):
        return self._session is not None

    @property
    def provider(self):
        return self._session.get_providers()[0] if self._session is not None else None

    # -- publikus API -----------------------------------------------------

    def segment(self, image, channel_order=(0, 1, 2)):
        """Egyesitett osztalycimkezett maszk egy HxWx3 uint8 tombbol.

        channel_order: melyik bemeneti csatorna az R, G, B (a SAC BGR-t ad:
        (2, 1, 0)). A csere a GPU-n tortenik, masolas nelkul.

        Visszaad: (mask uint8 HxW, counts dict)
          0 = hatter, 1 = sejtmag, 2 = mirigy
        """
        if image.ndim != 3 or image.shape[2] < 3:
            raise SegmentationError("RGB kep szukseges, ez %s alaku" % (image.shape,))

        image = np.ascontiguousarray(image[:, :, :3], dtype=np.uint8)
        # Vegso vedvonal a futasido ellen (a PathoVR maga is korlatoz).
        longest = max(image.shape[0], image.shape[1])
        if longest > config.MAX_INPUT_PX:
            ratio = float(config.MAX_INPUT_PX) / longest
            new_size = (max(1, int(round(image.shape[1] * ratio))),
                        max(1, int(round(image.shape[0] * ratio))))
            log.info("A bemenet %d px, a korlat %d - kicsinyites %sx%s-re",
                     longest, config.MAX_INPUT_PX, new_size[0], new_size[1])
            image = np.asarray(Image.fromarray(image).resize(new_size, Image.BILINEAR))
        height, width = image.shape[:2]

        if self._predictor is None:
            self.load()
        glands =self._polygons(image, channel_order, config.GLANDS_SCALE, config.GLANDS_PROB_THRESH)
        nuclei = self._polygons(image, channel_order, config.NUCLEI_SCALE, config.NUCLEI_PROB_THRESH)

        # A mirigy megy fel eloszor, a sejtmag utana - igy a mirigyen BELULI
        # sejtmagok megmaradnak es felul latszanak.
        canvas = Image.new("L", (width, height), config.CLASS_BACKGROUND)
        draw = ImageDraw.Draw(canvas)
        _draw_polygons(draw, glands, config.CLASS_GLANDS)
        _draw_polygons(draw, nuclei, config.CLASS_NUCLEI)
        mask = np.asarray(canvas, dtype=np.uint8)

        counts = {"nuclei": len(nuclei), "glands": len(glands)}
        log.debug("Szegmentalas kesz: %d sejtmag, %d mirigy (%dx%d)",
                  counts["nuclei"], counts["glands"], width, height)
        return mask, counts

    def segment_png(self, png_bytes):
        """PNG bajtokbol PNG bajtok: bemenet RGB, kimenet L8 maszk."""
        image_rgb = decode_png_rgb(png_bytes)
        mask, counts = self.segment(image_rgb)
        return encode_mask_png(mask), counts, mask.shape[1], mask.shape[0]

    def predict_candidates(self, work, channel_order, lo, norm_scale, prob_thresh, out_h, out_w):
        """A halo egy futtatasa: a kuszob feletti jeloltek.

        work: a mar 16 tobbszorosere kiegeszitett uint8 kep. Csak a ritka
        jelolteket adja vissza (a teljes dist kimenet ~64 MB lenne), igy a
        GPU-folyamatbol olcson atkuldheto.

        Visszaad: (ys, xs, prob, dist) - racskoordinatak, valoszinusegek es
        a (n, 32) sugarhosszak (float16).
        """
        self.load()
        with self._lock:
            prob, dist = self._session.run(None, {
                "image": work[None],
                "channels": np.asarray(channel_order, dtype=np.int64),
                "lo": np.array([lo], dtype=np.float32),
                "scale": np.array([norm_scale], dtype=np.float32),
            })
        prob = prob[0, :out_h, :out_w]

        # Ritka (sparse) jeloltek, mint a StarDist predict_instances-e: a
        # kuszob feletti pontok, a kep szelen _BORDER racspontot kihagyva.
        candidates = prob > prob_thresh
        candidates[:_BORDER, :] = False
        candidates[-_BORDER:, :] = False
        candidates[:, :_BORDER] = False
        candidates[:, -_BORDER:] = False
        ys, xs = np.nonzero(candidates)
        return ys.astype(np.int32), xs.astype(np.int32), prob[ys, xs], dist[0, ys, xs]

    # -- belso ------------------------------------------------------------

    def _polygons(self, image, channel_order, scale, prob_thresh):
        """Egy StarDist futtatas; a sokszogek csucsai (n, 32, 2) x,y-ban, az
        EREDETI kep keppontjaiban."""
        from stardist.geometry import dist_to_coord
        from stardist.nms import non_maximum_suppression_sparse

        height, width = image.shape[:2]
        work = image
        if scale != 1.0:
            target = (max(1, int(round(width * scale))), max(1, int(round(height * scale))))
            work = np.asarray(Image.fromarray(image).resize(target, Image.BILINEAR))
        work_h, work_w = work.shape[:2]

        lo, hi = _percentiles_uint8(work, _NORM_PMIN, _NORM_PMAX)
        pad_h, pad_w = (-work_h) % _NET_DIV, (-work_w) % _NET_DIV
        if pad_h or pad_w:
            work = np.pad(work, ((0, pad_h), (0, pad_w), (0, 0)), mode="reflect")
        out_h, out_w = work_h // _GRID, work_w // _GRID
        predict = self._predictor or self.predict_candidates
        ys, xs, point_prob, point_dist = predict(
            work, channel_order, lo, 1.0 / max(hi - lo, 1e-20), prob_thresh, out_h, out_w)
        if len(ys) == 0:
            return np.zeros((0, 32, 2), dtype=np.float32)
        point_dist = np.maximum(1e-3, point_dist.astype(np.float32))
        points = np.stack((ys, xs), axis=1).astype(np.int64) * _GRID
        points, _, disti, _ = non_maximum_suppression_sparse(
            point_dist, point_prob, points, nms_thresh=config.NMS_THRESH)

        coord = dist_to_coord(disti, points)  # (n, 2, rays), (y, x)
        if work_h != height or work_w != width:
            coord[:, 0] *= float(height) / work_h
            coord[:, 1] *= float(width) / work_w
        return np.ascontiguousarray(np.transpose(coord[:, ::-1, :], (0, 2, 1)))


def _percentiles_uint8(image, pmin, pmax):
    """np.percentile(image, (pmin, pmax)) pontosan, de hisztogrammal: uint8-on
    nagysagrenddel gyorsabb, mint a teljes tomb rendezese."""
    counts = np.bincount(image.reshape(-1), minlength=256)
    cumulative = np.cumsum(counts)
    total = cumulative[-1]

    def at(q):
        # A numpy "linear" modszere: a (total-1)*q/100. helyen interpolal.
        rank = (total - 1) * q / 100.0
        lower = int(np.floor(rank))
        frac = rank - lower
        v_lower = int(np.searchsorted(cumulative, lower, side="right"))
        v_upper = int(np.searchsorted(cumulative, min(lower + 1, total - 1), side="right"))
        return v_lower + (v_upper - v_lower) * frac

    return float(at(pmin)), float(at(pmax))


def _draw_polygons(draw, polygons, value):
    for polygon in polygons:
        draw.polygon(polygon.ravel().tolist(), fill=value)


# --- kep ki/be ------------------------------------------------------------

def decode_png_rgb(png_bytes):
    """PNG bajtok -> HxWx3 uint8 tomb.

    A PathoVR a nagyitott blokkot RGBA-kent kuldi, es a hianyzo csempek helye
    ATLATSZO. Egy sima .convert("RGB") ezeket FEKETERE hagyna - a StarDist
    szemeben az sotet szovet, amire hamis talalatokat adhat. Ezert az alfat
    FEHERRE kompozitaljuk: az ures hely igy ures tárgylemeznek latszik.
    """
    with Image.open(io.BytesIO(png_bytes)) as im:
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            rgba = np.asarray(im.convert("RGBA"), dtype=np.uint8)
            alpha = rgba[:, :, 3:4].astype(np.float32) / 255.0
            rgb = rgba[:, :, :3].astype(np.float32)
            blended = rgb * alpha + 255.0 * (1.0 - alpha)
            return blended.astype(np.uint8)
        return np.asarray(im.convert("RGB"), dtype=np.uint8)


def encode_mask_png(mask):
    """HxW uint8 osztalymaszk -> egycsatornas (L8) PNG bajtok."""
    return _to_png(Image.fromarray(np.ascontiguousarray(mask, dtype=np.uint8), mode="L"))


def empty_mask_png(width, height):
    """Csupa hatter maszk - hibanal ezt adjuk vissza, hogy a hivo ne ragadjon be."""
    return encode_mask_png(np.zeros((max(1, int(height)), max(1, int(width))), dtype=np.uint8))


def decode_raw_rgb(raw_bytes, width, height, channels):
    """Tomorites nelkuli keppontok -> HxWx3 uint8.

    A PathoVR ezt hasznalja a PNG helyett: a nagyitott blokk natív meretben
    ~28 MB, aminek a PNG-be tomoritese a Godot FO SZALAN masodperceket enne
    meg - lathato akadas VR-ben. Nyersen a kodolas ingyen van.

    A hianyzo csempek helye mar a Godot oldalon FEHER (a kompozit feherrel
    indul), ezert itt nincs alfa-kezeles.
    """
    expected = int(width) * int(height) * int(channels)
    if len(raw_bytes) < expected:
        raise SegmentationError(
            "A nyers kep tul rovid: %d bajt, %d kellene (%dx%dx%d)"
            % (len(raw_bytes), expected, width, height, channels))
    array = np.frombuffer(raw_bytes[:expected], dtype=np.uint8)
    array = array.reshape(int(height), int(width), int(channels))
    return np.ascontiguousarray(array[:, :, :3])


def encode_mask_raw(mask):
    """A maszk nyers bajtjai - a Godot Image.create_from_data ingyen veszi at."""
    return np.ascontiguousarray(mask, dtype=np.uint8).tobytes()


def _to_png(pil_image):
    buffer = io.BytesIO()
    pil_image.save(buffer, format="PNG", optimize=False)
    return buffer.getvalue()
