# Bài tập 8. PySpark tương tác trên cụm

## 1. Yêu cầu

Trên master, chạy `bin/pyspark --master spark://<IP-master>:7077`, đọc `input.txt`, đếm số dòng và số từ, thoát bằng `exit()` và kiểm tra phiên làm việc trên giao diện Spark Master (`:8080`).

## 2. Cách làm

Khởi chạy phiên tương tác `bin/pyspark --master spark://172.28.0.10:7077` (xem mã nguồn `BT08/bt08_pyspark.py`), dùng `sc.textFile('hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt')` để đếm dòng (`rdd.count()`) và đếm từ (`rdd.flatMap(lambda line: line.split()).count()`), sau đó gọi `exit()` và chụp giao diện `:8080`.

## 3. Kết quả

Phiên `pyspark` kết nối thành công vào cụm Standalone (`app-20261204094129-0001`), trả về đúng **5 dòng** và **56 từ**, đồng thời xuất hiện trong `Completed Applications` trên cổng `8080` sau khi thoát.

| Chỉ số | Kết quả đo thực tế từ PySpark Shell |
| --- | --- |
| Phiên bản Spark / Python | Apache Spark 3.5.3 / Python 3.10.12 |
| Master URL & Application ID | `spark://172.28.0.10:7077` — `app-20261204094129-0001` (`PySparkShell`) |
| Số dòng (`rdd.count()`) | 5 dòng |
| Số từ (`flatMap(split).count()`) | 56 từ |
| Trạng thái trên Spark Master `:8080` | Hiển thị `PySparkShell` trong mục `Completed Applications` sau khi `exit()` |

![Hình 8.1: Phiên PySpark tương tác trên cụm đếm số dòng (5) và số từ (56)](./bt08_1.png)

*Hình 8.1: Phiên PySpark tương tác trên cụm đếm số dòng (5) và số từ (56)*

![Hình 8.2: Giao diện Spark Master (:8080) ghi nhận PySparkShell trong Completed Applications](./bt08_2.png)

*Hình 8.2: Giao diện Spark Master (:8080) ghi nhận PySparkShell trong Completed Applications*

## 4. Nhận xét ngắn

Chế độ tương tác `pyspark --master spark://...` rất thuận tiện để khám phá dữ liệu trực tiếp trên cụm phân tán; cần luôn gọi `exit()` hoặc `spark.stop()` để giải phóng core và RAM cho các ứng dụng khác.
