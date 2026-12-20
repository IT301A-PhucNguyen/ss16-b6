"""Kiểm tra bài Hasaki (tự viết). Chạy: python3 kiem_tra.py"""
import subprocess
import sys
import time

from gio_hang import (add_item, add_many, make_cart, measure_memory, parse_line,
                      remove_item, to_text)

n_ok = 0


def check(name, cond):
    global n_ok
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        sys.exit(1)
    n_ok += 1


def err(func, *args):
    try:
        func(*args)
    except ValueError as e:
        return str(e)
    return None


# 1. giỏ ban đầu, thêm, gộp
c = make_cart()
check("1 giỏ ban đầu", to_text(c) == "SRM0101 x2, TONER22 x1")
check("1 bẫy 1: trùng viết khác kiểu, giữ vị trí đầu", add_item(c, "srm0101 x3") == ("SRM0101", 5) and list(c) == ["SRM0101", "TONER22"])
check("1 thêm SKU mới nối cuối", add_item(c, " abcd x1 ") == ("ABCD", 1) and to_text(c) == "SRM0101 x5, TONER22 x1, ABCD x1")
check("1 đúng 50 thì được", add_item(c, "SRM0101 x45") == ("SRM0101", 50))
check("1 SKU 10 ký tự, số lượng 50", add_item(c, "ABCDEFGHIJ x50") == ("ABCDEFGHIJ", 50))

# 2. vượt 50 và sai dạng
c = make_cart()
check("2 bẫy 2: vượt 50 bị từ chối", err(add_item, c, "SRM0101 x49") == "Mỗi sản phẩm tối đa 50 cái: SRM0101" and c["SRM0101"] == 2)
check("2 mẫu: x46 vào 5 thì vượt", add_item(c, "srm0101 x3") and err(add_item, c, "SRM0101 x46") == "Mỗi sản phẩm tối đa 50 cái: SRM0101" and c["SRM0101"] == 5)
for bad in ["KEM x2", "SRM0101 2", "SRM0101", "AB x1", "ABCDEFGHIJK x1", "SR@M01 x1", "SRM0101 x0", "SRM0101 x51", "SRM0101 x2.5", "SRM0101 x-1", "SRM0101 x", "", "   ", "SRM0101 x1 x2"]:
    e = err(add_item, c, bad)
    check(f"2 bẫy 4 sai dạng {bad!r}", e == f"Dòng sản phẩm sai dạng: {bad.strip()}")
check("2 sai dạng không làm đổi giỏ", to_text(c) == "SRM0101 x5, TONER22 x1")

# 3. bỏ sản phẩm
check("3 bỏ", remove_item(c, " toner22 ") == "TONER22" and to_text(c) == "SRM0101 x5")
check("3 bỏ không có", err(remove_item, c, "TONER22") == "Giỏ không có TONER22")
remove_item(c, "SRM0101")
check("3 giỏ rỗng", to_text(c) == "Giỏ trống")

# 4. dán nhiều dòng
c = make_cart()
check("4 dán hợp lệ, trùng trong lần dán cộng dồn", add_many(c, "srm0101 x1; NEW1 x2 ; new1 x3;TONER22 x4") == 4
      and to_text(c) == "SRM0101 x3, TONER22 x5, NEW1 x5")
before = dict(c)
check("4 bẫy 3: có dòng lỗi thì giỏ không đổi (dòng đúng đứng trước cũng không thêm)",
      err(add_many, c, "AAAA x1; BBBB x2; CCC x3") == "Dòng sản phẩm sai dạng: CCC x3" and c == before and list(c) == list(before))
check("4 dán vượt 50 do cộng nhiều dòng", err(add_many, c, "ZZZZ x30; ZZZZ x21") == "Mỗi sản phẩm tối đa 50 cái: ZZZZ" and c == before)
check("4 dán vượt 50 với SKU đã có", err(add_many, c, "SRM0101 x48") == "Mỗi sản phẩm tối đa 50 cái: SRM0101" and c == before)
check("4 dòng rỗng giữa hai dấu chấm phẩy", err(add_many, c, "AAAA x1;;BBBB x1") == "Dòng sản phẩm sai dạng: " and c == before)
check("4 dấu chấm phẩy ở cuối", err(add_many, c, "AAAA x1;") == "Dòng sản phẩm sai dạng: " and c == before)

# 5. số đo bộ nhớ
rows = measure_memory()
check("5 đúng ba dòng n = 1000, 10000, 100000", [r[0] for r in rows] == [1000, 10000, 100000])
check("5 list < dict < set", all(r[1] < r[3] < r[2] for r in rows))
check("5 khớp bảng mẫu của đề (Python 3.13)", rows[0][1:] == (8856, 32984, 26032) or sys.version_info < (3, 13))

# 6. giỏ sỉ: 100.000 lần thêm vào giỏ 20.000 sản phẩm
big = {f"P{i:06d}": 1 for i in range(20000)}
start = time.perf_counter()
for i in range(100000):
    add_item(big, f"p{i % 20000:06d} x1")
elapsed = time.perf_counter() - start
check(f"6 bẫy 5: 100000 lần thêm vào giỏ 20000 sản phẩm ({elapsed:.2f}s < 2s)", elapsed < 2 and len(big) == 20000 and big["P000000"] == 6)


# 7. main.py
def run(text):
    return subprocess.run([sys.executable, "main.py"], input=text, capture_output=True, text=True).stdout


out = run("1\n2\nsrm0101 x3\n2\nSRM0101 x46\n2\nKEM x2\n4\n6\n")
check("7 màn hình mẫu", "SRM0101 x2, TONER22 x1" in out and "Giỏ có SRM0101 x5." in out
      and "Lỗi: Mỗi sản phẩm tối đa 50 cái: SRM0101" in out and "Lỗi: Dòng sản phẩm sai dạng: KEM x2" in out)
out = run("4\nAAAA x1; BBBB x2; CCC x3\n1\n4\nAAAA x1; BBBB x2\n1\n3\nbbbb\n3\nbbbb\n9\n\n5\n6\n")
check("7 dán lỗi giỏ không đổi, dán đúng, bỏ, bỏ lại, menu sai", "Lỗi: Dòng sản phẩm sai dạng: CCC x3\nSRM0101" not in out
      and "SRM0101 x2, TONER22 x1\n\n" in out and "Đã thêm 2 dòng vào giỏ." in out
      and "SRM0101 x2, TONER22 x1, AAAA x1, BBBB x2" in out and "Đã bỏ BBBB khỏi giỏ." in out
      and "Lỗi: Giỏ không có BBBB" in out and "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6." in out
      and "n | list (byte) | set (byte) | dict (byte)\n1000 | " in out and out.rstrip().endswith("Tạm biệt!"))
check("7 hết input không lỗi", subprocess.run([sys.executable, "main.py"], input="", capture_output=True, text=True).returncode == 0)
print(f"\nTất cả {n_ok} mục đạt.")
