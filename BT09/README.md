# Bài tập 9. Giới hạn tài nguyên khi chạy spark-submit

## 1. Yêu cầu

Chạy lại `wordCount.py` bằng `spark-submit` với `--executor-memory 512m --total-executor-cores 2`. Ghi lại số executor, tổng số core đã dùng và thời gian chạy từ giao diện Spark Master.

## 2. Cách làm

Gửi ứng dụng `BT09/wordCount.py` lên cụm Standalone với cờ giới hạn `--executor-memory 512m --total-executor-cores 2`, đọc dữ liệu từ HDFS, đo thời gian thực thi (wall time) và truy vấn API `http://hadoop-master:8080/json/` + chụp giao diện `:8080`.

## 3. Kết quả

Ứng dụng `PythonWordCount` chạy thành công (`FINISHED`) với đúng 2 cores và 512 MiB RAM/executor, thời gian xử lý trên cụm là 7.36 s (tổng wall time 11.15 s).

| Tham số / Thông số ghi nhận | Giá trị thực tế |
| --- | --- |
| Lệnh thực thi | `bin/spark-submit --master spark://172.28.0.10:7077 --executor-memory 512m --total-executor-cores 2 /home/hadoopuser/wordCount.py hdfs://.../input.txt` |
| Số Executor được cấp | 2 executors (mỗi worker 1 core, 512 MiB RAM) |
| Tổng số Core đã dùng (`cores`) | 2 cores (khớp `--total-executor-cores 2`, dù cụm có 4 cores) |
| Bộ nhớ mỗi Executor (`memoryperexecutor`) | 512 MiB (khớp `--executor-memory 512m`) |
| Thời gian chạy trên Master UI (`duration_ms`) | 7,358 ms (~7.36 giây); tổng Wall time phía client: 11.15 giây |

![Hình 9.1: Kết quả chạy spark-submit giới hạn 512m RAM / 2 cores và JSON từ Spark Master](./bt09_1.png)

*Hình 9.1: Kết quả chạy spark-submit giới hạn 512m RAM / 2 cores và JSON từ Spark Master*

![Hình 9.2: Giao diện Spark Master (:8080) xác nhận 2 Cores và 512 MiB Memory per Executor](./bt09_2.png)

*Hình 9.2: Giao diện Spark Master (:8080) xác nhận 2 Cores và 512 MiB Memory per Executor*

## 4. Nhận xét ngắn

Mặc định trong chế độ Standalone, một ứng dụng sẽ chiếm toàn bộ core của cụm (4 cores). Việc truyền `--total-executor-cores 2` và `--executor-memory 512m` giúp giới hạn chính xác tài nguyên cấp phát, cho phép nhiều ứng dụng chia sẻ cụm đồng thời.
