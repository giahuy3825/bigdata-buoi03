# Bài tập 7. Các giao diện web của cụm

## 1. Yêu cầu

Lập bảng các giao diện web của cụm (tên dịch vụ, cổng mặc định, máy chạy, thông tin chính: NameNode 9870, ResourceManager 8088, Spark Master 8080, Spark Worker 8081) và giải thích vì sao Spark Standalone không hiện trên trang 8088.

## 2. Cách làm

Sao chép `input.txt` sang 2 slave bằng `scp`, chạy `wordCount.py` ở chế độ Standalone (`--master spark://172.28.0.10:7077`), sau đó truy cập và chụp ảnh đồng thời cả 4 giao diện web: `:9870`, `:8088`, `:8080`, `:8081`.

## 3. Kết quả

Chạy `wordCount.py` ở chế độ Standalone thành công (`Spark: 4`, `and: 4`, `Hadoop: 3`...). Ứng dụng `PythonWordCount` xuất hiện trong mục `Completed Applications` trên Spark Master (`:8080`), nhưng **không** xuất hiện trên YARN ResourceManager (`:8088`).

| Dịch vụ | Cổng mặc định | Máy chạy | Thông tin chính hiển thị |
| --- | --- | --- | --- |
| HDFS NameNode | 9870 | hadoop-master (172.28.0.10) | Tổng dung lượng HDFS, Live/Dead DataNodes (2 Live), trạng thái SafeMode, duyệt tệp HDFS |
| YARN ResourceManager | 8088 | hadoop-master (172.28.0.10) | Active Nodes (2), tổng RAM/vCores YARN, danh sách ứng dụng MapReduce và Spark on YARN |
| Spark Master | 8080 | hadoop-master (172.28.0.10) | Master URL (`spark://172.28.0.10:7077`), 2 Worker ALIVE, Running/Completed Applications (`PythonWordCount`) |
| Spark Worker | 8081 | hadoop-slave1 / hadoop-slave2 | Số core (2), bộ nhớ cấp phát (1.5 GiB), danh sách Running/Finished Executors và log stdout/stderr |

![Hình 7.1: Giao diện HDFS NameNode (:9870)](./bt07_1.png)

*Hình 7.1: Giao diện HDFS NameNode (:9870)*

![Hình 7.2: Giao diện YARN ResourceManager (:8088) — không có ứng dụng Spark Standalone](./bt07_2.png)

*Hình 7.2: Giao diện YARN ResourceManager (:8088) — không có ứng dụng Spark Standalone*

![Hình 7.3: Giao diện Spark Master (:8080) — 2 Workers ALIVE và PythonWordCount FINISHED](./bt07_3.png)

*Hình 7.3: Giao diện Spark Master (:8080) — 2 Workers ALIVE và PythonWordCount FINISHED*

![Hình 7.4: Giao diện Spark Worker trên hadoop-slave1 (:8081)](./bt07_4.png)

*Hình 7.4: Giao diện Spark Worker trên hadoop-slave1 (:8081)*

![Hình 7.5: Kết quả terminal chạy Standalone WordCount và tóm tắt JSON Master](./bt07_5.png)

*Hình 7.5: Kết quả terminal chạy Standalone WordCount và tóm tắt JSON Master*

## 4. Nhận xét ngắn

**Giải thích:** Khi chạy ở chế độ **Standalone** (`--master spark://172.28.0.10:7077`), Spark sử dụng bộ quản lý cụm riêng (Spark Master & Spark Worker) để tự cấp phát executor mà hoàn toàn không gửi yêu cầu tài nguyên tới YARN ResourceManager. Do đó trang `:8088` của YARN không hề ghi nhận ứng dụng này; chỉ khi chạy với `--master yarn` (BT12) ứng dụng mới xuất hiện trên `:8088`.
