# Phân tích: Hasaki Cart Merge CLI (giỏ hàng bằng dict)

> Đề không kèm file mẫu nên tên hàm (`parse_line`, `add_item`, `remove_item`, `add_many`, `to_text`, `measure_memory`) và các thông báo đề không ghi chữ (bỏ sản phẩm thành công, dán thành công, giỏ trống) do mình tự đặt. Có thể khác bản của thầy.

## 1. Input / Output

| Chức năng | Vào | Ra (thường) | Bẫy |
|---|---|---|---|
| 1. Xem giỏ | không | `SRM0101 x2, TONER22 x1` | giỏ rỗng: `Giỏ trống` |
| 2. Thêm | một dòng `SKU xSỐ` | `Giỏ có SRM0101 x5.` | bẫy 1: `srm0101 x3` cộng vào `SRM0101`, vẫn đứng đầu; bẫy 2: tổng > 50: `Lỗi: Mỗi sản phẩm tối đa 50 cái: SRM0101`, số lượng cũ giữ; bẫy 4: `Lỗi: Dòng sản phẩm sai dạng: <dòng>` |
| 3. Bỏ | SKU | `Đã bỏ <SKU> khỏi giỏ.` | không có: `Lỗi: Giỏ không có <SKU>` (SKU in chuẩn hóa viết hoa) |
| 4. Dán nhiều dòng | các dòng cách nhau `;` | `Đã thêm <k> dòng vào giỏ.` | bẫy 3: có dòng lỗi thì **giỏ không đổi**; cùng SKU lặp trong lần dán thì cộng dồn; tổng > 50 cũng bị từ chối cả lần dán |
| 5. Đo bộ nhớ | không | bảng `n \| list (byte) \| set (byte) \| dict (byte)` cho n = 1000, 10000, 100000 | |
| 6. Thoát | | `Tạm biệt!` | menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Bẫy 4 (dòng sai dạng) gồm: thiếu `x`, SKU dưới 4 hoặc trên 10 ký tự, ký tự lạ, số lượng 0 hoặc 51, số thập phân, dòng rỗng (kể cả giữa hai dấu chấm phẩy hoặc thừa dấu `;` ở cuối). Phân biệt: một dòng có số lượng 51 trở lên là *sai dạng*; còn từng dòng hợp lệ nhưng **tổng** vượt 50 là *tối đa 50 cái*.

## 2. Luồng chương trình

```
cart = {"SRM0101": 2, "TONER22": 1}      # dict SKU -> số lượng
lặp: in menu, đọc lựa chọn (match-case)
  2 -> parse_line (SKU viết hoa, số lượng 1..50) ; tổng = cart.get(sku, 0) + số lượng ;
       tổng > 50 thì lỗi ; ngược lại cart[sku] = tổng
  3 -> chuẩn hóa SKU ; không có thì lỗi ; del cart[sku]
  4 -> pending = {} ; với mỗi dòng: parse_line, tổng = pending.get(sku) hoặc cart.get(sku) + số lượng,
       tổng > 50 thì lỗi ; pending[sku] = tổng
       CHỈ KHI mọi dòng đúng: ghi pending vào cart
  5 -> đo sys.getsizeof của list, set, dict n SKU
mọi ValueError in thành "Lỗi: <thông báo>", chương trình chạy tiếp
```
Chức năng 4 gom kết quả vào `pending` rồi mới ghi vào giỏ nên dòng lỗi ở bất cứ vị trí nào cũng không để lại dòng đúng đứng trước.

## 3. Vì sao dict vừa gộp trùng O(1) vừa giữ thứ tự thêm

- **Gộp trùng O(1)**: dict là bảng băm, tìm SKU bằng `cart.get(sku)` chỉ xét ô tương ứng với mã băm của SKU, không phải duyệt cả giỏ.
- **Giữ thứ tự**: từ Python 3.7 dict lưu các mục (khóa, giá trị) trong một mảng gọn theo **thứ tự chèn**, còn bảng băm chỉ chứa chỉ số trỏ vào mảng đó. Gán lại giá trị cho khóa đã có (`cart[sku] = total`) chỉ đổi giá trị tại chỗ, **không đổi vị trí** khóa, nên SKU được cộng dồn vẫn đứng ở chỗ thêm lần đầu. Khóa mới được nối vào cuối.

| Cách | Mỗi lần thêm | 100 000 lần thêm vào giỏ 20 000 sản phẩm |
|---|---|---|
| list các cặp, tìm trùng bằng vòng lặp | O(n) (quét tới khi gặp hoặc hết giỏ) | ước 17 giây (đo 2 000 lần thêm mất 0,34 s, nhân 50) |
| dict SKU -> số lượng | O(1) trung bình | 0,07 giây (trong `kiem_tra.py`) |

(Các số giây đo trên máy soạn bài, Python 3.13; bạn đo lại trên máy bạn.)

## 4. Số đo bộ nhớ (chức năng 5; máy soạn bài, Python 3.13.18; chỉ tính vùng chứa, không tính các chuỗi)

| n | list (byte) | set (byte) | dict (byte) | set / list | dict / list |
|---|---|---|---|---|---|
| 1000 | 8856 | 32984 | 26032 | 3,7 lần | 2,9 lần |
| 10000 | 85176 | 524504 | 207616 | 6,2 lần | 2,4 lần |
| 100000 | 800984 | 4194520 | 3844864 | 5,2 lần | 4,8 lần |

Số này khớp bảng của đề. **Nhận xét**: set tốn khoảng 4–6 lần list, dict khoảng 2,4–4,8 lần list. Lý do: list chỉ giữ một mảng con trỏ (8 byte mỗi phần tử, cộng chỗ dư); bảng băm phải để thừa nhiều ô trống (để ít đụng độ) và dict còn giữ cả giá trị. Số lần không cố định vì bảng băm nhân đôi theo bậc nên có lúc đầy hơn, lúc thưa hơn.

**Có đáng không?** Có. Giỏ sỉ 20 000 sản phẩm chỉ tốn dưới 1 MB cho dict, đổi lại mỗi lần thêm từ O(n) xuống O(1) (khoảng 17 giây xuống 0,07 giây cho 100 000 lần thêm). Bộ nhớ vài trăm KB đến MB so với RAM hiện nay là rất nhỏ; còn thời gian chờ của khách thì nhìn thấy ngay. Chỉ khi phải giữ hàng triệu giỏ cùng lúc và rất ít khi tra cứu thì mới nên cân nhắc list.

## 5. Độ phức tạp

| Hàm | Thời gian |
|---|---|
| `add_item`, `remove_item` | O(1) trung bình |
| `add_many` (k dòng) | O(k) trung bình |
| `to_text` | O(n) với n là số sản phẩm trong giỏ |
| `measure_memory` | O(tổng các n) |

## 6. Kiểm tra

`python3 kiem_tra.py`: 38 mục (thêm và gộp, vượt 50, sai dạng, bỏ, dán nhiều dòng, số đo bộ nhớ, giỏ sỉ 100 000 lần thêm trong 2 giây, chạy `main.py` với màn hình mẫu, dữ liệu sai, menu sai, hết input). Tất cả đạt.
