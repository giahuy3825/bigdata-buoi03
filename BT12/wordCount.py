import sys
from operator import add
from pyspark.sql import SparkSession

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: wordcount <file>", file=sys.stderr)
        sys.exit(-1)

    spark = SparkSession.builder.appName("PythonWordCount").getOrCreate()

    # Doc tep, tach tu, dem so lan xuat hien
    lines = spark.read.text(sys.argv[1]).rdd.map(lambda r: r[0])
    counts = (
        lines.flatMap(lambda x: x.split(" "))
        .filter(lambda x: x != "")
        .map(lambda x: (x, 1))
        .reduceByKey(add)
    )

    for word, count in sorted(counts.collect(), key=lambda kv: (-kv[1], kv[0])):
        print("%s: %i" % (word, count))

    spark.stop()
