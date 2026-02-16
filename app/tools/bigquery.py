from google.cloud import bigquery

client = bigquery.Client()

def query_spend_data(category: str):
    query = """
        SELECT
          vendor,
          SUM(amount) AS total_spend
        FROM `coupa-spend-ai.coupa_spend.transactions`
        WHERE LOWER(category) = @category
        GROUP BY vendor
        ORDER BY total_spend DESC
    """

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter(
                "category", "STRING", category.lower()
            )
        ]
    )

    results = client.query(query, job_config=job_config).result()

    return [dict(row) for row in results]
