# ai-powered-analytics

A semantic-layer-first analytics platform that allows users to query
trusted business metrics using natural language.
The LLM does not generate SQL directly, it produces a constrained metric query plan that is validated and executed through the semantic layer.


I am starting from the most basic question： what is the revenue of completed sales in 2026 Jan?


tech stack includes:
- bigquery: storing and calculating data
- dbt: data modelling and testing
- metricflow: unifying the metric calculations
- LLM: translate natural languages to metrics to be searched

current capabilities:

- BigQuery warehouse with dbt staging, intermediate, and mart models.
- Semantic metrics: sales_revenue, completed_order_count, and average_order_value.
- Dynamic validation of metric names and common dimensions.
- POST /explain generates SQL through MetricFlow.

### Example Request

POST /explain

```json
{
  "metrics": ["sales_revenue"],
  "group_by": ["customer__country"]
}