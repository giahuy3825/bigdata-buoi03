# Bài tập 12. Chạy Spark trên YARN (Nâng cao)

## 1. Yêu cầu

Thiết lập `HADOOP_CONF_DIR=/usr/local/hadoop/etc/hadoop`, chạy `wordCount.py` với `--master yarn` ở hai chế độ `--deploy-mode client` và `--deploy-mode cluster`. Ghi nhận nơi chạy driver, nơi xem log, cổng hiển thị và so sánh với Standalone.

## 2. Cách làm

Chạy `BT12/wordCount.py` đọc từ HDFS lần lượt ở chế độ `yarn client` và `yarn cluster` với tài nguyên `--driver-memory 512m --executor-memory 512m --executor-cores 1 --num-executors 2`. Với chế độ `cluster`, dùng `yarn logs -applicationId <id> -log_files stdout` để xem kết quả driver và chụp trang YARN `:8088`.

## 3. Kết quả

Cả hai chế độ `--deploy-mode client` (`application_..._0002`, 25.52s) và `--deploy-mode cluster` (`application_..._0003`, 25.03s) đều hoàn tất với trạng thái `FINISHED / SUCCEEDED` trên YARN (`:8088`) và trả về kết quả WordCount chính xác.

| Tiêu chí so sánh | YARN — `client` mode | YARN — `cluster` mode | Spark Standalone (`spark://...`) |
| --- | --- | --- | --- |
| Application ID thực tế | `application_1796377199370_0002` (`PythonWordCount`) | `application_1796377199370_0003` (`wordCount.py`) | `app-20261204094140-0002` (`PythonWordCount`) |
| Nơi chạy Driver | Chạy ngay trên máy gửi lệnh (`hadoop-master`, tiến trình `spark-submit`) | Chạy bên trong container ApplicationMaster trên 1 slave do YARN chọn | Chạy trên máy gửi lệnh (`hadoop-master`) ở client mode mặc định |
| Nơi xem kết quả / log stdout | In trực tiếp ra màn hình terminal nơi chạy `spark-submit` | Không in ra terminal client; xem qua `yarn logs -applicationId ...` hoặc giao diện `:8088` | In trực tiếp ra terminal; chi tiết executor xem tại `:8080` / `:8081` |
| Giao diện web theo dõi | YARN ResourceManager cổng **8088** (loại `SPARK`) | YARN ResourceManager cổng **8088** (loại `SPARK`) | Spark Master cổng **8080** (không xuất hiện ở `:8088`) |
| Thời gian chạy đo được | **25.52 giây** (wall time) | **25.03 giây** (wall time) | **11.15 giây** (wall time, BT09) |

![Hình 12.1: Chạy Spark trên YARN với --deploy-mode client](./bt12_1.png)

*Hình 12.1: Chạy Spark trên YARN với --deploy-mode client*

![Hình 12.2: Chạy Spark trên YARN với --deploy-mode cluster, xem yarn logs và danh sách ứng dụng YARN](./bt12_2.png)

*Hình 12.2: Chạy Spark trên YARN với --deploy-mode cluster, xem yarn logs và danh sách ứng dụng YARN*

![Hình 12.3: Giao diện YARN (:8088) hiển thị cả 2 ứng dụng SPARK và 1 MAPREDUCE đều SUCCEEDED](./bt12_3.png)

*Hình 12.3: Giao diện YARN (:8088) hiển thị cả 2 ứng dụng SPARK và 1 MAPREDUCE đều SUCCEEDED*

## 4. Nhận xét ngắn

Chạy trên YARN tốn thêm thời gian khởi tạo container ApplicationMaster (~25s so với ~11s ở Standalone với tệp nhỏ), nhưng đổi lại YARN quản lý tài nguyên tập trung cho cả MapReduce và Spark. `client` mode phù hợp phát triển/gỡ lỗi tương tác, còn `cluster` mode phù hợp chạy sản phẩm (production) vì không phụ thuộc vào kết nối của máy gửi lệnh.
