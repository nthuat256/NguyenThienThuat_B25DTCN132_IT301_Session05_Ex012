# Phân tích và thiết kế: dọn danh sách đơn tại chỗ

## 1. Phân tích Input / Output

| Hàm | Đầu vào | Kết quả thông thường | Kết quả ở các trường hợp biên |
|---|---|---|---|
| `is_cancelled(status)` (có sẵn) | `status`: chuỗi `str` | Trả `True` nếu sau khi bỏ khoảng trắng hai đầu và đổi thành chữ hoa, trạng thái là `CANCELLED`; ngược lại trả `False`. | Nhận đúng cả `"CANCELLED"`, `" cancelled "`, `"Cancelled"`. Hàm không sửa chuỗi đầu vào. |
| `remove_cancelled(orders)` | `orders`: list các tuple `(mã: str, trạng thái: str)` | Sửa chính list đầu vào, giữ nguyên thứ tự đơn không hủy; trả số đơn hủy đã xóa (`int`). | Không có đơn hủy: trả `0`, list không đổi. Tất cả bị hủy: trả số phần tử ban đầu, list thành `[]`. Đơn hủy liền nhau đều bị xóa. Biến khác cùng tham chiếu vẫn thấy list đã sửa (`same is orders` là `True`). |
| `keep_last(orders, k)` | `orders`: list; `k`: số nguyên `int` | Sửa chính list, giữ đúng `k` phần tử cuối theo thứ tự; trả số phần tử bị bỏ (`int`). | `k >= len(orders)`: giữ nguyên, trả `0`. `k == 0` hoặc `k < 0`: xóa hết, trả độ dài ban đầu. List rỗng luôn trả `0`. Vẫn giữ nguyên identity của list. |
| `cleanup_message(orders, k)` | `orders`: list tuple đơn hàng; `k`: `int` | Gọi lần lượt hai hàm trên và trả chuỗi thông báo có số đơn hủy, số đơn cũ bỏ đi và số đơn còn lại. | Không có đơn hủy thì số đầu là `0`; nếu `k <= 0` thì số đơn còn lại là `0`; nếu `k` lớn hơn số đơn sau lọc thì số đơn cũ là `0`. List truyền vào vẫn được sửa tại chỗ. |

## 2. Bản cũ dùng `remove`: bỏ sót và số tham chiếu phải dịch

Ví dụ ban đầu:

`[GF1, GF2(hủy), GF3(hủy), GF4, GF5, GF6(hủy), GF7]`

Nếu duyệt bằng `for order in orders` rồi gọi `orders.remove(order)` khi gặp đơn hủy:

1. Gặp `GF2` ở vị trí 1, `remove` xóa nó. Các phần tử phía sau dồn trái; `GF3` chuyển từ vị trí 2 sang vị trí 1.
2. Bộ duyệt chuyển sang vị trí kế tiếp (vị trí 2), nên gặp `GF4`, bỏ qua `GF3` đang bị đẩy về vị trí 1.
3. Tiếp tục đến `GF6`, xóa nó; `GF7` dồn trái một vị trí.
4. Kết quả còn `GF3` dù đây là đơn hủy.

Số tham chiếu phải dịch trong ví dụ: xóa `GF2` làm 5 tham chiếu (`GF3` đến `GF7`) dịch trái; xóa `GF6` làm 1 tham chiếu (`GF7`) dịch trái. Tổng cộng **6 lượt dịch tham chiếu**. Ngoài việc bỏ sót phần tử liền nhau, mỗi lần `remove` còn phải tìm phần tử và dồn phần đuôi, nên nhiều lần xóa có thể tốn bậc hai.

## 3. Dọn một lượt bằng hai chỉ số

Dùng `read_index` để đọc từng phần tử và `write_index` để đánh dấu vị trí ghi tiếp theo:

- Nếu phần tử tại `read_index` bị hủy: bỏ qua, không tăng `write_index`.
- Nếu không bị hủy: ghi nó vào `orders[write_index]` (chỉ cần gán khi hai chỉ số khác nhau), rồi tăng `write_index`.
- Sau vòng lặp, các phần tử hợp lệ nằm liên tục từ đầu đến `write_index - 1`. Cắt `del orders[write_index:]` để bỏ phần đuôi thừa. Số bị xóa bằng độ dài ban đầu trừ `write_index`.

Chạy tay trên ví dụ (ghi dạng mã đơn; `H` là hủy):

| Lượt | `read_index` | Phần tử đọc | `write_index` sau xử lý | Phần đầu list sau xử lý |
|---:|---:|---|---:|---|
| 0 | 0 | GF1 | 1 | GF1 |
| 1 | 1 | GF2 (H) | 1 | GF1 |
| 2 | 2 | GF3 (H) | 1 | GF1 |
| 3 | 3 | GF4 | 2 | GF1, GF4 |
| 4 | 4 | GF5 | 3 | GF1, GF4, GF5 |
| 5 | 5 | GF6 (H) | 3 | GF1, GF4, GF5 |
| 6 | 6 | GF7 | 4 | GF1, GF4, GF5, GF7 |

Cuối cùng cắt từ chỉ số 4 trở đi. Kết quả là `[GF1, GF4, GF5, GF7]`, xóa chính xác 3 đơn. Mỗi đơn chỉ được đọc một lần; thứ tự được giữ nguyên.

## 4. `keep_last`: có ghi đè phần tử chưa dời không?

Gọi `n = len(orders)`. Khi `0 < k < n`, nguồn bắt đầu tại `start_index = n - k`; đích lần lượt là `0, 1, ..., k-1`. Với mỗi phần tử, chỉ số đích luôn nhỏ hơn chỉ số nguồn (`read_index - start_index < read_index`). Vì duyệt nguồn từ trái sang phải, thao tác ghi chỉ chạm vùng nằm trước nguồn hiện tại, không ghi đè phần tử nguồn nào chưa đọc. Sau khi dời xong, `del orders[k:]` bỏ phần đuôi.

Ví dụ `[A, B, C, D, E]`, `k=3`: dời `C` từ 2 đến 0, `D` từ 3 đến 1, `E` từ 4 đến 2; kết quả phần đầu là `[C, D, E]`, sau khi cắt đuôi list còn đúng `[C, D, E]`.

## 5. Vì sao không dùng phép gán list comprehension?

Cách `orders = [o for o in orders if not is_cancelled(o[1])]` tạo một list mới rồi chỉ đổi biến cục bộ `orders` trỏ sang list mới. Biến `same` ở bên ngoài vẫn trỏ tới list cũ, nên `same is orders` (ở phạm vi bên ngoài) không còn phản ánh cùng một list đã dọn; nội dung list cũ cũng không thay đổi. Yêu cầu cần giữ nguyên identity của list, vì vậy phải ghi đè các phần tử và xóa phần đuôi ngay trên list gốc.

## 6. Chi phí cắt đuôi và Big-O

`del orders[write_index:]` hoặc `del orders[k:]` xóa `m` tham chiếu ở cuối list. Có tối đa `m` tham chiếu cần giải phóng, nên chi phí là `O(m)` (tối đa `O(n)`); không phải dồn các phần tử còn lại vì vùng bị xóa nằm ở cuối. Vòng duyệt/ghi vốn đã `O(n)` hoặc `O(k)`, do đó cộng thêm tối đa `O(n)` vẫn là `O(n)`, không làm đổi Big-O tổng thể. Xóa slice cũng không tạo list mới chứa dữ liệu kết quả.

## 7. Bộ dữ liệu thử: kết quả tính tay và chạy thật

| Trường hợp đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|
| 7 đơn mẫu: GF2, GF3, GF6 hủy liền nhau/khác vị trí | `remove_cancelled`: trả `3`, còn GF1, GF4, GF5, GF7 | Đúng: trả `3`, còn GF1, GF4, GF5, GF7 |
| Không có đơn hủy: `[(A, DONE)]` | Trả `0`, list giữ nguyên | Đúng: trả `0`, list giữ nguyên |
| Tất cả đều hủy: `[(A, CANCELLED), (B, cancelled)]` | Trả `2`, list thành `[]` | Đúng: trả `2`, list thành `[]` |
| `keep_last([1,2,3], 5)` và `keep_last([1,2,3], 3)` | Mỗi lần trả `0`, list giữ nguyên | Đúng: trả `0`, list giữ nguyên |
| `keep_last([1,2,3], 0)` và `keep_last([1,2], -4)` | Lần lượt trả `3` và `2`, list thành `[]` | Đúng: trả `3` và `2`, list thành `[]` |
| Hai biến cùng trỏ list; gọi lọc rồi giữ 2 đơn | `same is orders` là `True`, còn GF5, GF7 | Đúng: `True`, còn GF5, GF7 |
| 200.000 đơn, giữ 1.000 đơn cuối | Xóa 66.667 đơn hủy, bỏ 132.333 đơn cũ, còn 1.000; đầu GF198500, cuối GF199999 | Đúng theo test giới hạn 1 giây: thông báo và hai mã đầu/cuối khớp |

## 8. Độ phức tạp

Gọi `n` là số đơn ban đầu, `c` là số đơn hủy, `k` là số đơn muốn giữ.

| Cách | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản cũ: duyệt và gọi `remove` cho từng đơn hủy | Xấu nhất `O(n²)`: mỗi lần xóa có thể tìm kiếm và dịch một đoạn dài; với `c` lần xóa có thể tốn `O(cn)`. | `O(1)` nếu xóa trực tiếp trên list. |
| `remove_cancelled` | `O(n)`: đọc mỗi đơn một lần, ghi đè tối đa mỗi đơn một lần, cắt đuôi tối đa `O(n)`. | `O(1)`. |
| `keep_last` | `O(k + (n-k)) = O(n)` khi `0 < k < n`; `O(1)` nếu `k >= n`; `O(n)` nếu `k <= 0` do xóa toàn bộ. | `O(1)`. |

Hai hàm mới không gọi `remove`, `pop`, `insert`, không tạo list kết quả mới và chỉ dùng một số biến chỉ số, nên phù hợp với list 200.000 đơn.
