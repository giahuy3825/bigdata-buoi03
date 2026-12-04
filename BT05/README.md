# Bài tập 5. Quan sát việc lưu trữ block

## 1. Yêu cầu

Chạy `hdfs fsck /user/hadoopuser/input -files -blocks -locations`. Cho biết tệp chia thành mấy block, mỗi block có mấy bản sao, nằm ở máy nào và có khớp `dfs.replication` trong `hdfs-site.xml` hay không.

## 2. Cách làm

Chạy lệnh `hdfs fsck` với 3 cờ `-files -blocks -locations` trên thư mục `/user/hadoopuser/input` để kiểm tra metadata block và vị trí lưu trữ thực tế của từng bản sao.

## 3. Kết quả

Tệp `input.txt` (359 B < kích thước block mặc định 128 MB) chỉ chiếm đúng **1 block**, có **2 bản sao sống (`Live_repl=2`)** nằm trên cả hai máy `hadoop-slave1` và `hadoop-slave2`, trạng thái `HEALTHY`.

| Tiêu chí kiểm tra | Kết quả ghi nhận từ `hdfs fsck` |
| --- | --- |
| Đường dẫn & kích thước tệp | `/user/hadoopuser/input/input.txt` — 359 bytes |
| Số lượng block | 1 block (`blk_1073741825_1001`, `len=359`) |
| Số bản sao thực tế (`Live_repl`) | 2 bản sao (`Average block replication: 2.0`) |
| Vị trí lưu trữ các bản sao | `172.28.0.11:9866` (`hadoop-slave1`) và `172.28.0.12:9866` (`hadoop-slave2`) |
| Đối chiếu `dfs.replication` | Hoàn toàn phù hợp với `dfs.replication = 2` trong `hdfs-site.xml`; trạng thái `HEALTHY` |

![Hình 5.1: Kết quả lệnh hdfs fsck -files -blocks -locations trên /user/hadoopuser/input](./bt05_1.png)

*Hình 5.1: Kết quả lệnh hdfs fsck -files -blocks -locations trên /user/hadoopuser/input*

## 4. Nhận xét ngắn

HDFS tự động phân bổ 2 bản sao của block lên 2 DataNode khác nhau đúng theo `dfs.replication=2`, đảm bảo nếu 1 DataNode gặp sự cố thì dữ liệu vẫn đọc được từ DataNode còn lại.
