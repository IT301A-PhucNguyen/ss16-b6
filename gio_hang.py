"""Hasaki: giỏ hàng gộp sản phẩm trùng bằng dict SKU -> số lượng (dict giữ thứ tự thêm khóa).

Hàm nghiệp vụ không gọi input()/print(); lỗi báo bằng ValueError với đúng thông báo của đề.
"""
import re
import sys

MAX_PER_ITEM = 50
LINE_PATTERN = re.compile(r"([A-Za-z0-9]{4,10})\s+[xX]\s*([0-9]+)")   # SKU 4-10 chữ/số, chữ x, số lượng


def parse_line(text):
    # "srm0101 x3" -> ("SRM0101", 3). Số lượng phải từ 1 đến 50, không thì "sai dạng"
    line = text.strip()
    match = LINE_PATTERN.fullmatch(line)
    if match is None or not 1 <= int(match.group(2)) <= MAX_PER_ITEM:
        raise ValueError(f"Dòng sản phẩm sai dạng: {line}")
    return match.group(1).upper(), int(match.group(2))


def make_cart():
    # Giỏ ban đầu; thứ tự khóa trong dict là thứ tự thêm lần đầu
    return {"SRM0101": 2, "TONER22": 1}


def add_item(cart, line_text):
    # Thêm một dòng: trùng thì cộng dồn và giữ vị trí cũ (gán lại khóa đã có không đổi thứ tự). O(1) trung bình
    sku, quantity = parse_line(line_text)
    total = cart.get(sku, 0) + quantity
    if total > MAX_PER_ITEM:
        raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")   # từ chối, số lượng cũ giữ nguyên
    cart[sku] = total
    return sku, total


def remove_item(cart, sku_text):
    # Bỏ sản phẩm khỏi giỏ, trả SKU chuẩn hóa; không có thì ValueError
    sku = sku_text.strip().upper()
    if sku not in cart:
        raise ValueError(f"Giỏ không có {sku}")
    del cart[sku]
    return sku


def add_many(cart, text):
    # Dán nhiều dòng cách nhau dấu chấm phẩy. Kiểm tra HẾT trước (dùng dict `pending` ghi tổng mới),
    # chỉ khi mọi dòng đúng mới ghi vào giỏ: có dòng lỗi thì giỏ không đổi. Trả số dòng đã thêm.
    pending = {}                                  # SKU -> tổng mới, theo thứ tự xuất hiện trong lần dán
    parts = text.split(";")
    for part in parts:
        sku, quantity = parse_line(part)          # dòng rỗng cũng là sai dạng
        total = pending.get(sku, cart.get(sku, 0)) + quantity
        if total > MAX_PER_ITEM:
            raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")
        pending[sku] = total
    for sku, total in pending.items():            # SKU cũ giữ vị trí; SKU mới nối vào cuối
        cart[sku] = total
    return len(parts)


def to_text(cart):
    # "SRM0101 x2, TONER22 x1"; giỏ rỗng in "Giỏ trống"
    if not cart:
        return "Giỏ trống"
    return ", ".join(f"{sku} x{quantity}" for sku, quantity in cart.items())


def measure_memory(sizes=(1000, 10000, 100000)):
    # Với mỗi n: sys.getsizeof của list, set, dict chứa cùng n SKU (chỉ tính vùng chứa, không tính các chuỗi).
    # Trả list (n, list_byte, set_byte, dict_byte)
    rows = []
    for n in sizes:
        skus = [f"SKU{i:06d}" for i in range(n)]
        as_list = []
        for sku in skus:                          # list lớn dần bằng append, như giỏ cũ
            as_list.append(sku)
        as_set = set(skus)
        as_dict = {sku: 1 for sku in skus}
        rows.append((n, sys.getsizeof(as_list), sys.getsizeof(as_set), sys.getsizeof(as_dict)))
    return rows
