"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"]
        if not cid:
            rule, detail = "thieu_phieu", "clip thật thiếu consent_id"
        elif cid not in L["phieu"]:
            rule, detail = "phieu_khong_ton_tai", f"không tìm thấy {cid}"
        else:
            p = L["phieu"][cid]
            if p["person_id"] != r["person_id"]:
                rule, detail = "phieu_sai_nguoi", f"{cid}: {p['person_id']} != {r['person_id']}"
            else:
                bad = [k for k in ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi") if p[k] != "1"]
                if p["nguoi_tick"] != "nguoi_tham_gia": bad.append("nguoi_tick")
                if p["trang_thai"] != "hieu_luc": bad.append("trang_thai")
                if not bad: continue
                rule, detail = "phieu_khong_hop_le", f"{cid}: " + ",".join(bad)
        flag("hoso", r["file"], "consent_id", rule, "cao", "Ô 2", detail)

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    by_person = defaultdict(set)
    cover = Counter()
    target = L["muc_tieu"]
    for r in L["manifest"]:
        split = L["chia_tap"].get(r["file"], "")
        if r["source"] != "real":
            if split == "test":
                flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3", "synthetic ở test")
            continue
        if r["person_id"]:
            by_person[r["person_id"]].add(split)
        person = L["nguoi"].get(r["person_id"], {})
        cover[(person.get("phu_kien"), r["light"])] += 1
    for pid, splits in by_person.items():
        if "train" in splits and "test" in splits:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", "một người ở train và test")
    for accessory in target["hang"]:
        for light in target["cot"]:
            n = cover[(accessory, light)]
            if n < target["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{accessory}|{light}", "o_thieu", "cao", "Ô 1",
                     f"{n}/{target['muc_tieu_moi_o']} clip thật")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    fields = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, frames in L["frames"].items():
        evs = L["events"].get(clip, [])
        by_number = {int(r["frame"]): r for r in frames}
        invalid = defaultdict(list)
        for r in frames:
            for k, allowed in GIA_TRI.items():
                if r[k] not in allowed: invalid[k].append(int(r["frame"]))
        for k, nums in invalid.items():
            for a, b in gop_frame(nums):
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS", f"{k} ngoài tập giá trị")
        for e in evs:
            if e["event"] not in fields: continue
            a, b = int(e["start"]), int(e["end"])
            if b < a: continue
            field, value = fields[e["event"]]
            part = [by_number[n] for n in range(a, b + 1) if n in by_number]
            if not part: continue
            if e["event"] == "eyes_closed":
                mismatch = any(r["eye"] == "open" for r in part)
            else:
                mismatch = sum(r[field] == value for r in part) < len(part) / 2
            if mismatch:
                flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS", f"{e['event']} lệch {field}")
        for event, (field, value) in fields.items():
            indexes = [int(r["frame"]) for r in frames if r[field] == value]
            for a, b in gop_frame(indexes):
                if b - a + 1 < SO_FRAME_TOI_THIEU[event]: continue
                covered = any(e["event"] == event and int(e["end"]) >= int(e["start"]) and
                              max(0, min(b, int(e["end"])) - max(a, int(e["start"])) + 1) >= (b-a+1)/2 for e in evs)
                if not covered:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS", f"thiếu {event}")
            same = sorted((int(e["start"]), int(e["end"])) for e in evs if e["event"] == event and int(e["end"]) >= int(e["start"]))
            for (_, end), (start, finish) in zip(same, same[1:]):
                if start <= end:
                    flag("dms", clip, f"{start}-{min(end, finish)}", "chong_lan", "cao", "DMS", f"{event} chồng sự kiện")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frames in L["frames"].items():
        values = {eye: {} for eye in EAR_DIEM}
        for r in frames:
            n = int(r["frame"])
            points = diem_dung_duoc(L, clip, n)
            for eye in EAR_DIEM:
                v = ear_mat(points, eye)
                if v is not None: values[eye][n] = v
        for eye, vals in values.items():
            opened = [vals[int(r["frame"])] for r in frames if r["eye"] == "open" and int(r["frame"]) in vals]
            if len(opened) < 10: continue
            baseline = statistics.median(opened)
            suspects = [int(r["frame"]) for r in frames if r["eye"] == "open" and
                        vals.get(int(r["frame"]), math.inf) < .45 * baseline]
            for a, b in gop_frame(suspects):
                if b-a+1 >= 5:
                    flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "DMS × Bài 3", f"{eye}: EAR < 45% trung vị mở {baseline:.3f}")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    findings = defaultdict(lambda: defaultdict(list))
    for (clip, frame), rows in L["diem"].items():
        ids = [int(p["point_id"]) for p in rows]
        if len(ids) != len(set(ids)): findings[clip]["trung_point_id"].append(frame)
        if any(p["occluded"] == "1" and p["outside"] == "1" for p in rows):
            findings[clip]["occ_va_out"].append(frame)
        for skeleton, expected in SKELETON.items():
            if not set(expected).intersection(ids):
                findings[clip]["thieu_skeleton"].append(frame)
        pts = diem_dung_duoc(L, clip, frame)
        for left, right in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            lx = [pts[p][0] for p in SKELETON[left] if p in pts]
            rx = [pts[p][0] for p in SKELETON[right] if p in pts]
            if len(lx) >= 2 and len(rx) >= 2 and statistics.mean(lx) >= statistics.mean(rx):
                findings[clip]["dao_trai_phai"].append(frame)
    for clip, rules in findings.items():
        for rule, nums in rules.items():
            for a, b in gop_frame(nums):
                flag("dms", clip, f"{a}-{b}", rule, "cao", "Bài 3", rule)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    def polygons(a):
        return [list(zip(poly[::2], poly[1::2])) for poly in a.get("segmentation", []) if len(poly) >= 6]
    def inside(x, y, poly):
        hit = False
        for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
            if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1:
                hit = not hit
        return hit
    def mask(a):
        pixels = set()
        for poly in polygons(a):
            xs, ys = zip(*poly)
            for y in range(max(0, int(min(ys))), min(800, math.ceil(max(ys))) + 1, 2):
                for x in range(max(0, int(min(xs))), min(1280, math.ceil(max(xs))) + 1, 2):
                    if inside(x+.5, y+.5, poly): pixels.add((x, y))
        return pixels
    for img, anns in L["anh"].items():
        belts = [a for a in anns if L["ten_lop"][a["category_id"]] == "seatbelt" and a.get("attributes", {}).get("part") == "diagonal"]
        masks = {a["id"]: mask(a) for a in belts}
        for a in anns:
            if L["ten_lop"][a["category_id"]] != "person": continue
            at = a.get("attributes", {})
            same = [b for b in belts if b.get("attributes", {}).get("seat") == at.get("seat")]
            if at.get("belt") == "fastened" and at.get("seat") and not same:
                flag("oms", img, f"ann={a['id']}", "thieu_mat_na", "cao", "Bài 2", "fastened thiếu diagonal")
            for p in (10, 11):
                point = L["pose"].get(a["id"], {}).get(p)
                if not point or point["outside"] != "0" or point["occluded"] != "0" or not point["x"]: continue
                x, y = float(point["x"]), float(point["y"])
                for belt in same:
                    if any(inside(x, y, poly) for poly in polygons(belt)):
                        flag("oms", img, f"ann={belt['id']};{a['id']}", "mat_na_phu_tay", "cao", "Bài 2", f"cổ tay {p} trong mask")
                        break
        for i, a in enumerate(belts):
            for b in belts[i+1:]:
                ma, mb = masks[a["id"]], masks[b["id"]]
                if min(len(ma), len(mb)) and len(ma & mb) / min(len(ma), len(mb)) > .30:
                    flag("oms", img, f"ann={a['id']};{b['id']}", "mat_na_trung", "cao", "Bài 2", "diagonal trùng >30%")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    for img, anns in L["anh"].items():
        for a in anns:
            if L["ten_lop"][a["category_id"]] != "person": continue
            pts = L["pose"].get(a["id"], {})
            pos = f"ann={a['id']}"
            if not pts:
                flag("oms", img, pos, "thieu_pose", "cao", "Bài 4", "person không có pose")
                continue
            if any(p["occluded"] == "1" and p["outside"] == "1" for p in pts.values()):
                flag("oms", img, pos, "pose_occ_out", "cao", "Bài 4", "Occluded và Outside đồng thời")
            visible = {i: p for i, p in pts.items() if p["outside"] == "0" and p["occluded"] == "0" and p["x"]}
            if len(visible) < NGUONG_POSE_VISIBLE and any(i in visible for i in MOC_DAU) and not any(p["scope"] == "UNCERTAIN_SCOPE" for p in pts.values()):
                flag("oms", img, pos, "pose_thieu_scope", "cao", "Bài 4", f"{len(visible)} Visible, thiếu UNCERTAIN_SCOPE")
            for right, left in ((6, 7), (12, 13)):
                if right in visible and left in visible and float(visible[left]["x"]) >= float(visible[right]["x"]):
                    flag("oms", img, pos, "pose_dao_lr", "cao", "Bài 4", f"điểm {left} phải bên trái {right}")
                    break

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    name = re.compile(r"\b(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do)\.[a-z]+\.[a-z]+", re.I)
    gps = re.compile(r"(?<!\d)(?:1[0-7]\d|\d{1,2})\.\d{3,}\s*[,;]\s*(?:1[0-7]\d|\d{1,2})\.\d{3,}")
    plate = re.compile(r"\b\d{2}[A-Z]-\d{3}\.\d{2}\b")
    for r in L["manifest"]:
        for field in ("file", "ghi_chu"):
            value = r[field]
            for regex, rule in ((name, "danh_tinh_ten_nang_cao"), (gps, "danh_tinh_gps_nang_cao"), (plate, "danh_tinh_bien_so")):
                if regex.search(value): flag("hoso", r["file"], field, rule, "cao", "Ô 2", "dấu hiệu danh tính trong " + field)

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    scenario = {r["file"].removesuffix(".mp4"): r["scenario"] for r in L["manifest"]}
    for clip, frames in L["frames"].items():
        suspect = []
        for r in frames:
            value = mar(diem_dung_duoc(L, clip, int(r["frame"])))
            if value is not None and value > .55 and r["mouth"] != "yawn" and r["mouth"] != "occluded":
                suspect.append(int(r["frame"]))
        for a, b in gop_frame(suspect):
            if b-a+1 >= 10:
                flag("dms", clip, f"{a}-{b}", "mar_vs_nhan", "tb", "DMS × Bài 3", "MAR cao, mouth không yawn")
        expected = L["kich_ban"].get(scenario.get(clip), {}).get("su_kien_ky_vong", "")
        match = re.fullmatch(r"(yawn|eyes_closed|phone)=(\d+)", expected)
        if match:
            actual = sum(e["event"] == match[1] for e in L["events"].get(clip, []))
            if actual != int(match[2]):
                flag("dms", clip, "", "lech_kich_ban", "tb", "DMS", f"{match[1]} {actual}/{match[2]}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    for img, anns in L["anh"].items():
        persons = [a for a in anns if L["ten_lop"][a["category_id"]] == "person"]
        children = [a for a in anns if L["ten_lop"][a["category_id"]] == "child_seat"]
        for a in persons:
            at = a.get("attributes", {})
            pts = L["pose"].get(a["id"], {})
            visible = lambda n: n in pts and pts[n]["outside"] == "0" and pts[n]["occluded"] == "0" and pts[n]["x"] != ""
            if visible(12) and visible(13):
                x = (float(pts[12]["x"]) + float(pts[13]["x"])) / 2
                y = (float(pts[12]["y"]) + float(pts[13]["y"])) / 2
                seat = next((s for s, (x1,y1,x2,y2) in L["vung_ghe"].items() if x1 <= x <= x2 and y1 <= y <= y2), None)
                if seat and at.get("seat") and seat != at["seat"]:
                    flag("oms", img, f"ann={a['id']}", "seat_theo_hong", "tb", "Bài 1 × Bài 4", f"hông ở {seat}, nhãn {at['seat']}")
            if at.get("belt") == "fastened" and not visible(6) and not visible(7):
                flag("oms", img, f"ann={a['id']}", "belt_khong_can_cu", "tb", "Bài 1", "hai vai khuất, kiểm căn cứ belt")
        for child in children:
            seat = child.get("attributes", {}).get("seat")
            box = child["bbox"]
            occupants = [p for p in persons if p.get("attributes", {}).get("seat") == seat and p.get("attributes", {}).get("age") == "child"]
            for p in persons:
                x,y,w,h = p["bbox"]
                cx,cy = x+w/2,y+h/2
                if box[0] <= cx <= box[0]+box[2] and box[1] <= cy <= box[1]+box[3] and p.get("attributes", {}).get("seat") != seat:
                    flag("oms", img, f"ann={child['id']};{p['id']}", "ghe_tre_lech", "tb", "Bài 1", "person trong child_seat khác seat")
            if not occupants:
                flag("oms", img, f"ann={child['id']}", "ghe_tre_khong_tre", "thap", "Bài 1", "ghế trẻ em không có person child")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    boxes = {(clip, int(r["frame"])): r for clip, frames in L["frames"].items() for r in frames}
    by_clip = defaultdict(list)
    for (clip, frame), rows in L["diem"].items():
        box = boxes.get((clip, frame))
        if not box: continue
        x1,y1,x2,y2 = (float(box[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
        pts = diem_dung_duoc(L, clip, frame)
        if any(not (x1 <= x <= x2 and y1 <= y <= y2) for x,y in pts.values()):
            flag("dms", clip, str(frame), "diem_ngoai_hop", "tb", "Bài 3", "điểm ngoài face box")
        by_clip[clip].append((frame, pts, x2-x1))
    for clip, frames in by_clip.items():
        for (a, pa, width), (b, pb, _) in zip(sorted(frames), sorted(frames)[1:]):
            if b != a+1: continue
            if any(math.dist(pa[i], pb[i]) > .10*width for i in SKELETON["mattrai"] if i in pa and i in pb):
                flag("dms", clip, str(b), "nhay_diem", "tb", "Bài 3", "mắt trái nhảy >10% bề rộng mặt")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
