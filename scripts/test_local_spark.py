"""
Example local Spark job for testing
"""
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, when

# Create Spark session
spark = SparkSession.builder \
    .appName("Local-Test-Job") \
    .master("local[*]") \
    .getOrCreate()

# Create sample data
data = [
    (1, "Alice", 25, "USA"),
    (2, "Bob", 30, "UK"),
    (3, "Charlie", 35, "USA"),
    (4, "David", None, "UK"),
    (5, "Eve", 28, None)
]

columns = ["id", "name", "age", "country"]

df = spark.createDataFrame(data, schema=columns)

print("Original Data:")
df.show()

print("\nData Schema:")
df.printSchema()

print("\nBasic Statistics:")
df.describe().show()

print("\nNull Value Analysis:")
for col_name in df.columns:
    null_count = df.filter(col(col_name).isNull()).count()
    print(f"{col_name}: {null_count} nulls")

# Clean data
df_clean = df.dropna(how="all")

print("\nCleaned Data:")
df_clean.show()

spark.stop()
print("\nTest completed successfully!")
