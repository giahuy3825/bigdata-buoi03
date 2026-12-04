# Bài tập 3. Thao tác cơ bản với HDFS

## 1. Yêu cầu

Thực hiện lần lượt 5 lệnh HDFS: `hdfs dfs -mkdir -p /user/hadoopuser/input`, `-put input.txt`, `-ls`, `-cat`, và `-get /user/hadoopuser/input/input.txt ~/input_copy.txt`.

## 2. Cách làm

Tạo tệp văn bản `/home/hadoopuser/spark-3.5.3/input.txt` gồm 5 dòng (359 bytes) trên máy master, sau đó thực thi tuần tự 5 lệnh `hdfs dfs` và kiểm tra tệp tải về `~/input_copy.txt` bằng `ls -l`.

## 3. Kết quả

Tệp `input.txt` (359 bytes) được lưu trên HDFS với hệ số sao lưu hiển thị ở cột thứ 2 của `-ls` là `2`, nội dung đọc lại bằng `-cat` và tải về bằng `-get` hoàn toàn khớp bản gốc.

| Lệnh HDFS | Kết quả thực thi thực tế |
| --- | --- |
| hdfs dfs -mkdir -p /user/hadoopuser/input | Tạo thành công thư mục trên HDFS |
| hdfs dfs -put .../input.txt /user/hadoopuser/input/ | Đưa tệp 359 bytes lên HDFS thành công |
| hdfs dfs -ls /user/hadoopuser/input | Found 1 items: -rw-r--r-- 2 hadoopuser supergroup 359 .../input.txt |
| hdfs dfs -cat /user/hadoopuser/input/input.txt | Hiển thị nguyên vẹn 5 dòng văn bản đầu vào |
| hdfs dfs -get .../input.txt ~/input_copy.txt | Tải tệp về máy cục bộ đúng kích thước 359 bytes |

![Hình 3.1: Kết quả thực hiện chuỗi 5 lệnh thao tác HDFS cơ bản](./bt03_1.png)

*Hình 3.1: Kết quả thực hiện chuỗi 5 lệnh thao tác HDFS cơ bản*

## 4. Nhận xét ngắn

Các lệnh `hdfs dfs` có cú pháp tương đồng với lệnh shell Linux, giúp thao tác với hệ thống tệp phân tán HDFS trực quan; cột replication=2 xác nhận cấu hình `dfs.replication=2` đã có hiệu lực.
