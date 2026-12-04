# BT08 - Cac lenh chay trong phien PySpark tuong tac tren cum Standalone
# Chay bang: bin/pyspark --master spark://172.28.0.10:7077

rdd = sc.textFile("hdfs://hadoop-master:9000/user/hadoopuser/input/input.txt")
num_lines = rdd.count()
num_words = rdd.flatMap(lambda line: line.split()).count()
print("So dong trong input.txt:", num_lines)
print("So tu trong input.txt:", num_words)
exit()
