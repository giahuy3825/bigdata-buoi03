# Bài tập 6. Kiểm tra YARN bằng WordCount MapReduce

## 1. Yêu cầu

Chạy chương trình WordCount MapReduce có sẵn (`hadoop-mapreduce-examples-3.3.6.jar`) qua `yarn jar`, đọc kết quả `/user/hadoopuser/out_mr/part-r-00000`, kiểm tra ứng dụng trên giao diện YARN ResourceManager (`:8088`).

## 2. Cách làm

Đảm bảo `mapred-site.xml` đã cấu hình `mapreduce.framework.name=yarn` cùng các biến `HADOOP_MAPRED_HOME=/usr/local/hadoop` và `yarn-site.xml` có `yarn.nodemanager.aux-services=mapreduce_shuffle`. Sau đó chạy `yarn jar ... wordcount` và chụp trang `:8088`.

## 3. Kết quả

Job MapReduce chạy thành công trên YARN (không bị rơi về chế độ local), sinh kết quả chính xác gồm 41 từ khác nhau tại `/user/hadoopuser/out_mr/part-r-00000` và hiển thị `SUCCEEDED` trên cổng `8088`.

| Thông số Job MapReduce | Giá trị ghi nhận thực tế |
| --- | --- |
| Application ID trên YARN | `application_1796377199370_0001` (`word count`, loại `MAPREDUCE`) |
| Tiến độ & Trạng thái | `map 100% reduce 100%` → `FINISHED / SUCCEEDED` |
| Bộ đếm Map-Reduce | `Map input records = 5` dòng; `Reduce output records = 41` từ duy nhất |
| Top từ xuất hiện nhiều nhất | `Spark: 4`, `and: 4`, `Hadoop: 3`, `Big: 2`, `Data: 2`, `YARN: 2`, `cluster: 2` |

![Hình 6.1: Kết quả chạy yarn jar wordcount và nội dung part-r-00000](./bt06_1.png)

*Hình 6.1: Kết quả chạy yarn jar wordcount và nội dung part-r-00000*

![Hình 6.2: Giao diện YARN ResourceManager (:8088) hiển thị ứng dụng word count SUCCEEDED](./bt06_2.png)

*Hình 6.2: Giao diện YARN ResourceManager (:8088) hiển thị ứng dụng word count SUCCEEDED*

## 4. Nhận xét ngắn

Cấu hình `mapreduce.framework.name=yarn` và `mapreduce_shuffle` hoạt động đúng chuẩn Hadoop 3, chứng minh YARN đã cấp container và điều phối thành công tác vụ phân tán trên 2 NodeManager.
