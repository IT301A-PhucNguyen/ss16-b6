from gio_hang import (add_item, add_many, make_cart, measure_memory, remove_item,
                      to_text)

MAIN_MENU = """===== HASAKI - GIỎ HÀNG =====
1. Xem giỏ
2. Thêm sản phẩm
3. Bỏ sản phẩm
4. Dán nhiều dòng từ bảng tính
5. Đo bộ nhớ list, set, dict
6. Thoát"""
BAD_MAIN = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."


def add(cart):
    sku, total = add_item(cart, input("Sản phẩm: "))
    print(f"Giỏ có {sku} x{total}.")


def remove(cart):
    sku = remove_item(cart, input("SKU: "))
    print(f"Đã bỏ {sku} khỏi giỏ.")


def paste(cart):
    count = add_many(cart, input("Các dòng (cách nhau dấu chấm phẩy): "))
    print(f"Đã thêm {count} dòng vào giỏ.")


def measure():
    print("n | list (byte) | set (byte) | dict (byte)")
    for n, list_bytes, set_bytes, dict_bytes in measure_memory():
        print(f"{n} | {list_bytes} | {set_bytes} | {dict_bytes}")


def main():
    cart = make_cart()
    first = True
    while True:
        if not first:
            print()
        first = False
        print(MAIN_MENU)
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
            match choice:
                case "1":
                    print(to_text(cart))
                case "2":
                    add(cart)
                case "3":
                    remove(cart)
                case "4":
                    paste(cart)
                case "5":
                    measure()
                case "6":
                    print("Tạm biệt!")
                    return
                case _:
                    print(BAD_MAIN)
        except ValueError as error:          # mọi lỗi dữ liệu: in ra, không dừng chương trình
            print(f"Lỗi: {error}")
        except EOFError:
            return


if __name__ == "__main__":
    main()
