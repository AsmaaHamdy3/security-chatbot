from pyspark.sql import SparkSession

# 1. Start Spark Session
spark = SparkSession.builder.appName("CybersecurityDataPrep").getOrCreate()

# 2. Define S3 Paths (Using your specific NetID and new file name)
input_path = "s3://20596351-cloud-project/input/cybersecurity-qa-v1.csv"
output_path = "s3://20596351-cloud-project/output/cleaned_data/"

# 3. Read the CSV file from S3
df = spark.read.option("header", "true").option("inferSchema", "true").csv(input_path)

# 4. (Optional) You can add data cleaning steps here if needed, like dropping nulls
df_cleaned = df.dropna()

# 5. Write the processed data back to S3 in Parquet format
df_cleaned.write.mode("overwrite").parquet(output_path)

# 6. Stop Spark Session
spark.stop()