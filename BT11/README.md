# Bài tập 11. Đọc dữ liệu đầu vào từ HDFS (Nâng cao)

## 1. Yêu cầu

Chạy `wordCount.py` đọc tệp từ `hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt`, so sánh với đường dẫn cục bộ `file:///home/hadoopuser/only_on_master.txt` (chỉ có trên máy master). Ghi nhận kết quả, giải thích nguyên nhân và rút ra kết luận.

## 2. Cách làm

Tạo tệp `/home/hadoopuser/only_on_master.txt` chỉ tồn tại trên `hadoop-master` (không sao chép sang 2 slave), chạy `BT11/wordCount.py` với `file:///...` để ghi nhận lỗi; sau đó chạy lại cùng chương trình với đường dẫn `hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt`.

## 3. Kết quả

Đọc tệp `file://` chỉ có trên master gây lỗi `SparkFileNotFoundException` và hủy toàn bộ job sau 4 lần thử lại; trong khi đọc từ `hdfs://` thành công ngay lập tức.

| Trường hợp | Đường dẫn đầu vào | Kết quả thực thi | Nguyên nhân |
| --- | --- | --- | --- |
| 1. Cục bộ chỉ trên master | `file:///home/hadoopuser/only_on_master.txt` | **THẤT BẠI:** `org.apache.spark.SparkFileNotFoundException: File file:/home/hadoopuser/only_on_master.txt does not exist` (Task 0 thất bại 4 lần trên executor 0 & 1) | Driver đọc metadata được trên master, nhưng các Executor chạy trên `hadoop-slave1` (172.28.0.11) và `hadoop-slave2` (172.28.0.12) tìm tệp trên ổ đĩa cục bộ của chính chúng và không thấy. |
| 2. Lưu trữ phân tán trên HDFS | `hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt` | **THÀNH CÔNG:** In đầy đủ bảng tần suất từ (`Spark: 4`, `and: 4`, `Hadoop: 3`...) | Mọi Executor trên các worker đều truy cập thống nhất vào không gian tên HDFS thông qua NameNode và đọc trực tiếp block cục bộ (data locality). |

![Hình 11.1: Lỗi SparkFileNotFoundException khi đọc file:// chỉ tồn tại trên master](./bt11_1.png)

*Hình 11.1: Lỗi SparkFileNotFoundException khi đọc file:// chỉ tồn tại trên master*

![Hình 11.2: Chạy WordCount thành công khi đọc trực tiếp từ HDFS](./bt11_2.png)

*Hình 11.2: Chạy WordCount thành công khi đọc trực tiếp từ HDFS*

## 4. Nhận xét ngắn

**Kết luận:** Khi chạy ứng dụng phân tán trên cụm nhiều máy, dữ liệu đầu vào/đầu ra nên luôn được lưu trên hệ thống tệp phân tán dùng chung như **HDFS** (hoặc S3/NFS) thay vì ổ đĩa cục bộ, vừa tránh lỗi thiếu file trên worker vừa tận dụng được tính địa phương dữ liệu (data locality).
